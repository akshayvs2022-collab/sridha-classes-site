# Ingestion queue worker

This worker claims jobs atomically through the service-role-only claim_next_ingestion_job() RPC, downloads from the private Storage bucket, extracts page/unit text, and inserts draft records with document and source provenance. Records remain review_status=unreviewed and publication_status=draft.

Apply migrations 001 through 004 before starting the worker. Configure the same private environment variables as the API. Run from repository root:

    py -m knowledge.backend.app.worker
    py -m knowledge.backend.app.worker --once

The worker is a separate long-running process. Do not run it with a browser-exposed key. OCR additionally requires Tesseract installed in the worker image and OCR Python packages. The current worker has no automatic retry/backoff policy for failed jobs; failures are marked failed for administrator inspection.
