# SRIDHA CLASSES Knowledge API

FastAPI service connecting the platform to Supabase. Run only in a trusted server environment.

## Zero-paid-cost operating rule
This project is being configured for a $0 hosting budget. Do not create or upgrade any paid service, add a payment method, enable paid workers, or allow usage-based billing without explicit approval.

## Local setup
From repository root:
    py -m venv .venv
    .venv\\Scripts\\Activate.ps1
    py -m pip install -r knowledge/backend/requirements.txt
    Copy-Item knowledge/backend/.env.example knowledge/backend/.env

Fill .env locally with project URL, publishable/anon key and service-role secret. The service-role key bypasses RLS and must exist only in this trusted local backend environment. Never put it in browser code, screenshots or chat.

Run the API locally:
    py -m uvicorn knowledge.backend.app.main:app --host 127.0.0.1 --port 8080
Docs: http://127.0.0.1:8080/docs

Run background processing locally when the laptop is available:
    py -m knowledge.backend.app.manager --workers 4
    py -m knowledge.backend.app.infomanager_manager
    py -m knowledge.backend.app.mobilization_manager

These are separate processes. Keep the laptop awake and the trusted .env file private. Stop a worker with Ctrl+C. Local workers are not continuously available when the laptop is off.

## Endpoints
- GET /health: process health.
- GET /ready: database connectivity readiness.
- GET /api/v1/domains: subject taxonomy.
- GET /api/v1/search?q=...: published and verified full-text search only.
- POST /api/v1/admin/documents: staff-only upload to private Supabase Storage and create a queued ingestion job.

Admin upload requires a valid Supabase access token and admin/editor/reviewer role in user_roles. No unauthenticated upload route exists. File extensions are allow-listed and upload size is bounded. SHA-256 duplicates are detected before upload; the database unique constraint protects stored document identity.

## Free cloud options
- `knowledge/backend/render.yaml` contains only the optional Render Free web API. Free services can sleep after 15 minutes without inbound traffic and may take about a minute to wake. Their local filesystem is ephemeral; durable data belongs in Supabase.
- Do not create Render Background Worker or paid Cron Job services. No paid worker blueprint is part of the free architecture.
- `.github/workflows/knowledge-batch.yml` provides a manual run and a six-hour scheduled batch. It processes at most one document, one mobilization job, and one task per InfoManager team per run. It uses GitHub Actions included minutes for private repositories, which are quota-limited; it is not an always-on worker and scheduled runs can be delayed or skipped when quota/availability limits apply.
- Before enabling the workflow, add repository Actions secrets named `SUPABASE_URL`, `SUPABASE_ANON_KEY`, and `SUPABASE_SERVICE_ROLE_KEY`. The service-role key is a trusted server secret; never put it in source code, a browser config, screenshots or chat. Do not add billing or upgrade Actions to make this workflow run.
- Supabase Edge Functions can support short, bounded serverless tasks, but Free plan limits apply (including 150 seconds wall-clock and 2 seconds CPU per request). They are not a drop-in replacement for long-running PDF/OCR pipelines.
- For large PDF/OCR jobs or when GitHub Actions quota is exhausted, use the local worker processes above until a genuinely free and tested execution option is available.

A $0 deployment necessarily has availability and throughput limits; do not describe it as always-on production infrastructure.

## Render Free API setup
If you choose to use the optional Free API, create only the web service from `knowledge/backend/render.yaml` and explicitly select the Free plan. Do not create any Background Worker or paid Cron Job service. Configure SUPABASE_URL, SUPABASE_ANON_KEY, SUPABASE_SERVICE_ROLE_KEY and CORS_ORIGINS in the service's secret environment. The service-role key must never be exposed in browser code or committed to GitHub. Set API_BASE_URL in assets/admin-config.js only after a successful HTTPS deployment.

## Tests
    py -m unittest discover -s knowledge/backend/tests -v

GitHub commits do not deploy services. No service is considered live until its host reports a successful deployment and its health endpoints pass.
