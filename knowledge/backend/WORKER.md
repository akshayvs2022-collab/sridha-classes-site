# Ingestion queue worker

This worker claims jobs atomically through the service-role-only `claim_next_ingestion_job()` RPC, downloads from the private Storage bucket, extracts page/unit text, and inserts draft records with document and source provenance. Records remain `review_status=unreviewed` and `publication_status=draft`.

Apply migrations 001 through 005 in order before starting the worker. Migration 005 adds bounded retries: a job gets up to three attempts by default, with exponential delays (15, 30, then 60 seconds; capped at five minutes). After the final failure it is marked failed for administrator inspection. The job's `error_detail` retains the latest error and attempt number. A failed job is not automatically retried after the maximum; an administrator must explicitly requeue it.

Configure the same private environment variables as the API. Run from repository root:

    py -m knowledge.backend.app.worker
    py -m knowledge.backend.app.worker --once

The worker is a separate long-running process. Do not run it with a browser-exposed key. OCR additionally requires Tesseract installed in the worker image and OCR Python packages.

Operational note: a worker process crash after claiming a job can leave it in `processing`. Lease/heartbeat recovery is a separate follow-up; do not manually reset active jobs while a worker may still be processing them.
