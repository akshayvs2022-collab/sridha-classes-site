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

Admin upload requires a valid Supabase access token and admin/editor/reviewer role in user_roles. No unauthenticated upload route exists.

## Implementation boundary
The API creates a queued ingestion job but does not yet run a background worker or persist extracted page records. The local parser remains a separate CLI. A future worker service must safely claim queued jobs, parse documents, persist page-level draft records, and update job state. GitHub commits do not deploy this service; configure secrets and deploy to a trusted host before connecting the public website.
