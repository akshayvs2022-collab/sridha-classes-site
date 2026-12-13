# SRIDHA CLASSES Knowledge API

FastAPI service connecting the platform to Supabase. Run only in a trusted server environment.

## Local setup
From repository root:
    py -m venv .venv
    .venv\\Scripts\\Activate.ps1
    py -m pip install -r knowledge/backend/requirements.txt
    Copy-Item knowledge/backend/.env.example knowledge/backend/.env

Fill .env locally with project URL, publishable/anon key and service-role secret. The service-role key bypasses RLS and must exist only in this backend environment. Never put it in browser code, GitHub, screenshots or chat.

Run:
    py -m uvicorn knowledge.backend.app.main:app --host 127.0.0.1 --port 8080
Docs: http://127.0.0.1:8080/docs

## Endpoints
- GET /health: process health.
- GET /api/v1/domains: subject taxonomy.
- GET /api/v1/search?q=...: published and verified full-text search only.
- POST /api/v1/admin/documents: staff-only upload to private Supabase Storage and create a queued ingestion job.

Admin upload requires a valid Supabase access token and admin/editor/reviewer role in user_roles. No unauthenticated upload route exists. File extensions are allow-listed and upload size is bounded. SHA-256 duplicates are detected before upload; the database unique constraint protects stored document identity.

## Tests
    py -m unittest discover -s knowledge/backend/tests -v

## Deployment boundary
Deploy this API as a trusted web service and the separate worker using worker.Dockerfile. Configure secrets only in the host's secret environment. The worker claims jobs through a service-role-only SQL function, extracts document units and persists draft records. OCR additionally requires Tesseract and pytesseract/Pillow in the worker image. Failed jobs are marked for administrator inspection; automated retry/backoff is not enabled. GitHub commits do not deploy services.
