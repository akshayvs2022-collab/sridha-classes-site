# SRIDHA CLASSES — Knowledge data foundation

This folder contains the source-traceable knowledge data contract, document-ingestion tooling, and the Knowledge Platform application code. It is part of the private SRIDHA CLASSES repository.

## Architecture at a glance

The repository has several related but distinct components:

- `data/`: subject taxonomy and JSON Schema for source-traceable knowledge records.
- `ingestion/`: local document extraction for PDF, DOCX, TXT and Markdown. See [ingestion/README.md](ingestion/README.md).
- `backend/`: FastAPI API, worker processes, security controls, and administration services. See [backend/README.md](backend/README.md).
- `database/`: historical migration copies and database notes. The canonical migration files are under [../../supabase/migrations/](../../supabase/migrations/); see [../../supabase/README.md](../../supabase/README.md).
- Browser-facing learner, library, and administration workflows live in the repository-level `assets/` and HTML files and use Supabase Auth / the browser-safe publishable key.

## Current implementation status

The browser application, Supabase Auth integration, learner divisions, Knowledge Library catalogue/search, and database schema are connected to the configured Supabase project. The platform status document records migrations 001–017 as applied and describes the currently connected features.

The FastAPI Knowledge API and document/InfoManager/mobilization workers have code in this repository, but are **not deployed**. The local ingestion engine is not a hosted production ingestion service. The AI Learning interface does not provide model-generated answers until a model provider and secure server-side inference endpoint are configured.

No published course records or lessons are currently seeded; staff must author and publish actual course material. Browser end-to-end checks for registration, sign-in, enrolment, research submissions, and moderation remain outstanding. Hosting, live-domain/CDN setup, backup/restore verification, and load testing are also not complete.

For the authoritative, dated feature and deployment checklist, read [PLATFORM_STATUS.md](PLATFORM_STATUS.md). For API setup and the zero-paid-cost operating constraints, read [backend/README.md](backend/README.md). Do not infer that a component is live merely because its source code or workflow exists.

## Record lifecycle

1. Ingest a source only when its origin and permitted use can be identified.
2. Extract text and metadata while retaining page/section provenance where the format supports it.
3. Normalize into draft records and assign a stable unique ID.
4. Review factual accuracy, attribution, rights, and source quality.
5. Publish only after policy checks; keep unreviewed records visibly labelled.
6. Revise by creating an auditable version, not silently overwriting provenance.

## Trust rules

- A URL is not proof of accuracy. Record source type, publisher, author, and accessed date.
- Unknown rights remain unknown; do not assume online material is free to republish.
- `verified` means a human review was recorded. It must never be assigned automatically by ingestion or an AI model.
- Preserve original language and distinguish quotations, summaries, and generated explanations.
- Medical, legal, financial, and safety-sensitive topics require domain-specific review before publication.
- Never store passwords, API keys, student private data, or other secrets in these content records.
- Never expose the Supabase service-role key in browser code; it belongs only in a trusted server-side secret environment.

## Important operating boundaries

- Keep the GitHub repository private. Do not enable public hosting or change repository visibility as part of a content or documentation task.
- Do not edit or replay already-applied baseline SQL migrations. Add future schema changes only as new timestamped files under `supabase/migrations/`; follow [../../supabase/README.md](../../supabase/README.md).
- Do not create paid hosting, background workers, AI usage, or other billable services without explicit approval. The scheduled GitHub Actions batch is quota-limited and is not an always-on worker.
- User research submissions, AI session messages, and learner profile data are private. Community content remains pending until human moderation.
- Database connectivity and migration status do not prove that the API, workers, hosting, backups, or browser end-to-end workflows are production-ready.
