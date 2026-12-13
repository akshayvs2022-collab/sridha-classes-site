# Ingestion worker manager and pool

The production container starts `knowledge.backend.app.manager`, not a single worker. The manager supervises a bounded pool of independent worker processes. Each worker claims jobs atomically through the service-role-only `claim_next_ingestion_job()` RPC, downloads from the private Storage bucket, extracts page/unit text, and inserts draft records with document and source provenance. Records remain `review_status=unreviewed` and `publication_status=draft`.

## Manager controls

- `WORKER_POOL_SIZE`: worker processes, default 4, maximum 64.
- `WORKER_POLL_SECONDS`: idle queue poll interval, default 5 seconds.
- `WORKER_MAX_RESTARTS`: maximum restarts per worker slot within the restart window, default 10.
- `WORKER_RESTART_WINDOW_SECONDS`: restart counting window, default 300 seconds.
- Exited processes are restarted with capped exponential delay (1 to 60 seconds).
- A repeatedly crashing slot is disabled; if every slot is disabled, the manager exits so the hosting platform can alert/restart the service.
- SIGTERM/SIGINT triggers graceful worker shutdown.

The queue claim uses PostgreSQL `FOR UPDATE SKIP LOCKED`, so parallel workers should claim different jobs. Set pool size according to available CPU, memory and Supabase limits; more workers are not automatically faster.

## Retry policy

Apply migrations 001 through 005 in order before starting the manager. Migration 005 adds bounded job retries: up to three attempts by default, with exponential delays (15, 30, then 60 seconds; capped at five minutes). After the final failure the job is marked failed for administrator inspection. The latest error and attempt number are retained in `error_detail`. A failed job is not automatically retried after the maximum; an administrator must explicitly requeue it.

## Run locally

From repository root:

    py -m knowledge.backend.app.manager
    py -m knowledge.backend.app.manager --workers 4
    py -m knowledge.backend.app.worker --once

The manager and each worker require the private environment variables used by the API. Never expose the Supabase service-role key to a browser or commit it to GitHub. OCR additionally requires Tesseract installed in the worker image and OCR Python packages.

## Recovery limitation

The manager restarts crashed worker processes, but a process crash after claiming a job can still leave that job in `processing`. Database lease/heartbeat recovery is a separate next step; do not manually reset active jobs while a worker may still be processing them.
