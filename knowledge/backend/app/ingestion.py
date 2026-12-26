"""Background document-ingestion worker for the SRIDHA Knowledge API."""
from __future__ import annotations

import asyncio
import hashlib
import logging
import re
from io import BytesIO
from time import sleep
from typing import Iterable

import fitz
from docx import Document as DocxDocument

from .config import settings
from .security import admin_client

logger = logging.getLogger(__name__)
POLL_SECONDS = 8
MAX_CHUNK_CHARS = 9000


def _chunks(text: str, limit: int = MAX_CHUNK_CHARS) -> list[str]:
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    if not text:
        return []
    result = []
    while len(text) > limit:
        cut = text.rfind("\n", 0, limit)
        if cut < limit // 2:
            cut = text.rfind(" ", 0, limit)
        if cut < limit // 2:
            cut = limit
        result.append(text[:cut].strip())
        text = text[cut:].strip()
    if text:
        result.append(text)
    return result


def extract_units(filename: str, raw: bytes) -> list[tuple[int, str]]:
    """Return ordered (page/section number, text) units for supported formats."""
    suffix = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if suffix == "pdf":
        with fitz.open(stream=raw, filetype="pdf") as pdf:
            return [(index + 1, page.get_text("text")) for index, page in enumerate(pdf)]
    if suffix == "docx":
        doc = DocxDocument(BytesIO(raw))
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        for table in doc.tables:
            for row in table.rows:
                paragraphs.append(" | ".join(cell.text.strip() for cell in row.cells))
        return [(1, "\n".join(paragraphs))]
    if suffix in {"txt", "md"}:
        text = raw.decode("utf-8-sig")
        sections = text.split("\f")
        return [(index + 1, section) for index, section in enumerate(sections)]
    raise ValueError("Unsupported document type")


def _record_id(document_id: str, page_number: int, chunk_index: int, content: str) -> str:
    digest = hashlib.sha256(f"{document_id}:{page_number}:{chunk_index}:{content}".encode()).hexdigest()[:20]
    return f"doc-{document_id.replace('-', '')[:32]}-p{page_number:05d}-c{chunk_index:03d}-{digest}"[:120]


def process_one() -> bool:
    client = admin_client()
    claimed = client.rpc("claim_next_ingestion_job", {}).execute().data or []
    if not claimed:
        return False
    job = claimed[0]
    job_id, document_id = job["job_id"], job["document_id"]
    try:
        storage_key = job.get("storage_key")
        if not storage_key:
            raise ValueError("Document has no storage key")
        raw = client.storage.from_(settings.knowledge_storage_bucket).download(storage_key)
        units = extract_units(job.get("original_filename") or "document.txt", raw)
        page_count = len(units)
        records = []
        for page_number, text in units:
            for chunk_index, chunk in enumerate(_chunks(text), start=1):
                records.append({
                    "id": _record_id(str(document_id), page_number, chunk_index, chunk),
                    "title": f"{job.get('original_filename') or 'Document'} — page {page_number}",
                    "summary": chunk[:500],
                    "domain_id": "unclassified",
                    "content_type": "document_extract",
                    "language": "und",
                    "content": chunk,
                    "source_id": job.get("source_id"),
                    "document_id": document_id,
                    "page_or_section": f"Page {page_number}",
                    "page_number": page_number,
                    "review_status": "unreviewed",
                    "publication_status": "draft",
                    "tags": ["ingested-document"],
                })
        if records:
            # Deterministic IDs make retries safe and prevent duplicate chunks.
            client.table("knowledge_records").upsert(records, on_conflict="id").execute()
        client.table("documents").update({
            "page_count": page_count,
            "processing_status": "completed" if records else "completed_with_warnings",
        }).eq("id", document_id).execute()
        client.table("ingestion_jobs").update({
            "status": "completed" if records else "completed_with_warnings",
            "units_total": page_count,
            "units_extracted": len({r["page_number"] for r in records}),
            "quality_report": {
                "pages_detected": page_count,
                "chunks_created": len(records),
                "empty_pages": max(0, page_count - len({r["page_number"] for r in records})),
                "review_required": True,
            },
            "error_detail": [] if records else [{"code": "NO_TEXT_EXTRACTED", "message": "No extractable text found"}],
            "completed_at": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),
        }).eq("id", job_id).execute()
        return True
    except Exception as exc:
        # Do not log document contents, storage keys, or credentials.
        logger.error("Document ingestion failed; exception_type=%s", type(exc).__name__)
        attempt = int(job.get("attempt_count") or 1)
        max_attempts = int(job.get("max_attempts") or 3)
        final = attempt >= max_attempts
        delay_seconds = min(3600, 30 * (2 ** max(0, attempt - 1)))
        from datetime import datetime, timedelta, timezone
        next_attempt = None if final else (datetime.now(timezone.utc) + timedelta(seconds=delay_seconds)).isoformat()
        try:
            client.table("ingestion_jobs").update({
                "status": "failed" if final else "queued",
                "next_attempt_at": next_attempt,
                "error_detail": [{"code": "INGESTION_FAILED", "exception_type": type(exc).__name__}],
                "completed_at": datetime.now(timezone.utc).isoformat() if final else None,
            }).eq("id", job_id).execute()
            if final:
                client.table("documents").update({"processing_status": "failed"}).eq("id", document_id).execute()
        except Exception:
            logger.exception("Could not persist ingestion failure state")
        return True


async def run_ingestion_worker() -> None:
    """Poll the database queue without blocking FastAPI's event loop."""
    while True:
        try:
            worked = await asyncio.to_thread(process_one)
            if not worked:
                await asyncio.sleep(POLL_SECONDS)
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            logger.error("Ingestion worker loop failed; exception_type=%s", type(exc).__name__)
            await asyncio.sleep(POLL_SECONDS)
