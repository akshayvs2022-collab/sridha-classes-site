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
- GET /ready: database connectivity readiness.
- GET /api/v1/domains: subject taxonomy.
- GET /api/v1/search?q=...: published and verified full-text search only.
- POST /api/v1/admin/documents: staff-only upload to private Supabase Storage and create a queued ingestion job.

Admin upload requires a valid Supabase access token and admin/editor/reviewer role in user_roles. No unauthenticated upload route exists. File extensions are allow-listed and upload size is bounded. SHA-256 duplicates are detected before upload; the database unique constraint protects stored document identity.

## Render deployment
The repository contains separate Render blueprints:
- `knowledge/backend/render.yaml`: API web service.
- `knowledge/backend/worker-render.yaml`: document-ingestion worker and six-team InfoManager supervisor.
- `knowledge/backend/mobilization-render.yaml`: source mobilization worker.

Create services from the relevant blueprint in the Render dashboard after connecting the private GitHub repository. The API service uses the free web plan in its blueprint and may sleep when idle. Background workers use the paid Starter plan; deploying them can incur recurring charges. Do not deploy paid workers without reviewing the current Render pricing and approving the cost.

For every service, set SUPABASE_URL and SUPABASE_ANON_KEY to the project's URL and publishable key. Set SUPABASE_SERVICE_ROLE_KEY only in each trusted backend/worker secret environment. Never expose it in the browser or commit it to GitHub. Set the API's CORS_ORIGINS to the exact hosted website origin(s), comma-separated, with no trailing slash. Once the API is deployed, set API_BASE_URL in assets/admin-config.js to its HTTPS service URL and commit that browser-safe configuration.

Deploy the API first and verify /health and /ready. Then deploy workers after checking their plan and environment variables. The document worker claims ingestion jobs; InfoManager runs six specialist teams and only creates draft/unreviewed records; mobilization collects source metadata under the configured rights policy.

## Tests
    py -m unittest discover -s knowledge/backend/tests -v

GitHub commits do not deploy services. No service is considered live until its host reports a successful deployment and its health endpoints pass.
