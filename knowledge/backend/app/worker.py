"""Queue worker with bounded retries. Run only as a trusted service."""
import argparse,json,tempfile,time
from datetime import datetime,timezone,timedelta
from pathlib import Path
from .security import admin_client
from .worker_telemetry import new_worker_id, heartbeat, mark_stopped, recover_if_due
from .config import settings
from knowledge.ingestion.extractors import extract
from knowledge.ingestion.pipeline import clean

def process_one(client,ocr=False,worker_id=None):
    worker_id=worker_id or new_worker_id("document")
    claimed=client.rpc("claim_next_ingestion_job",{}).execute().data or []
    if not claimed:
        heartbeat(client,worker_id,"document_ingestion","idle")
        return False
    job=claimed[0]
    job_id=str(job["job_id"]); document_id=str(job["document_id"])
    heartbeat(client,worker_id,"document_ingestion","busy",task_id=document_id,job_id=job_id)
    attempt=int(job.get("attempt_count") or 1)
    max_attempts=int(job.get("max_attempts") or 3)
    try:
        if not job.get("storage_key"): raise RuntimeError("Document has no private storage key")
        raw=client.storage.from_(settings.knowledge_storage_bucket).download(job["storage_key"])
        suffix=Path(job.get("original_filename") or "source.txt").suffix.lower()
        with tempfile.TemporaryDirectory(prefix="sridha-worker-") as tmp:
            source=Path(tmp)/("source"+suffix); source.write_bytes(raw)
            units=extract(source,ocr=ocr)
        records=[]
        for number,text,method,warnings in units:
            body=clean(text)
            if not body: continue
            rid="doc-"+document_id.replace("-","")+"-"+("p" if suffix==".pdf" else "u")+str(number)
            records.append({"id":rid,"title":f"{Path(job.get('original_filename') or 'Document').stem} — {'Page' if suffix=='.pdf' else 'Unit'} {number}","summary":"","domain_id":"unclassified","content_type":"document_extract","language":"und","content":body,"source_id":job.get("source_id"),"document_id":document_id,"page_or_section":f"Page {number}" if suffix==".pdf" else f"Document unit {number}","page_number":number if suffix==".pdf" else None,"review_status":"unreviewed","publication_status":"draft","tags":[],"record_version":1})
        for start in range(0,len(records),100):
            client.table("knowledge_records").upsert(records[start:start+100],on_conflict="id").execute()
        warning_units=[{"unit":i+1,"warnings":w} for i,(_,_,_,w) in enumerate(units) if w]
        report={"units_detected":len(units),"records_created":len(records),"empty_units":len(units)-len(records),"coverage_ratio":round(len(records)/len(units),4) if units else 0,"warnings":warning_units,"attempt":attempt}
        status="completed_with_warnings" if warning_units else "completed"
        client.table("ingestion_jobs").update({"status":status,"units_total":len(units),"units_extracted":len(records),"quality_report":report,"completed_at":datetime.now(timezone.utc).isoformat(),"next_attempt_at":None}).eq("id",job_id).execute()
        client.table("documents").update({"processing_status":status}).eq("id",document_id).execute()
    except Exception as exc:
        now=datetime.now(timezone.utc)
        retry=attempt < max_attempts
        delay=min(300,15*(2**(attempt-1)))
        detail=[{"type":type(exc).__name__,"message":str(exc)[:1000],"attempt":attempt,"retry_in_seconds":delay if retry else None}]
        client.table("ingestion_jobs").update({"status":"queued" if retry else "failed","error_detail":detail,"completed_at":None if retry else now.isoformat(),"next_attempt_at":(now+timedelta(seconds=delay)).isoformat() if retry else None}).eq("id",job_id).execute()
        client.table("documents").update({"processing_status":"queued" if retry else "failed"}).eq("id",document_id).execute()
    heartbeat(client,worker_id,"document_ingestion","idle")
    return True

def main():
    parser=argparse.ArgumentParser(description="SRIDHA CLASSES ingestion queue worker")
    parser.add_argument("--poll-seconds",type=float,default=5)
    parser.add_argument("--once",action="store_true")
    parser.add_argument("--ocr",action="store_true")
    args=parser.parse_args(); client=admin_client()
    worker_id=new_worker_id("document")
    heartbeat(client,worker_id,"document_ingestion","starting")
    try:
        while True:
            recover_if_due(client)
            worked=process_one(client,args.ocr,worker_id)
            if args.once: break
            if not worked: time.sleep(max(1,args.poll_seconds))
    finally:
        mark_stopped(client,worker_id,"document_ingestion")

if __name__=="__main__": main()
