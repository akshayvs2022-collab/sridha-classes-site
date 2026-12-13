# SRIDHA CLASSES — Live database setup

Version-controlled Supabase/PostgreSQL migrations are in migrations/. A GitHub commit does not execute SQL in Supabase.

## Apply in order
Open Supabase Dashboard → SQL Editor. For each migration below, open the file in this private repository, copy its complete contents into a new SQL query, and run it in order:
1. migrations/001_initial_knowledge_platform.sql — core tables, indexes, RLS, base domains.
2. migrations/002_seed_topics.sql — subject topics.
3. migrations/003_private_storage_and_search.sql — private source-document bucket and published-content search RPC.
4. migrations/004_worker_queue.sql — unclassified holding domain and atomic worker job claiming.
5. migrations/005_ingestion_retries.sql — bounded retry scheduling for document ingestion.
6. migrations/006_mobilization_and_infomanager.sql — approved-source registry, mobilization queue and six InfoManager task queues.
7. migrations/007_admin_intelligence_and_worker_security.sql — administrator audit feed and activity triggers.
8. migrations/008_worker_heartbeats.sql — private worker heartbeat registry and retention function.
9. migrations/009_worker_failure_recovery.sql — stale processing-job recovery, bounded retries and lease-expiry handling.
10. migrations/010_worker_reliability_v2.sql — bounded InfoManager task retries and source scheduling updates limited to newly terminal recovery failures.
11. migrations/011_lock_down_infomanager_trigger_rpc.sql — prevents direct RPC invocation of the trigger-only queue function.
12. migrations/012_replace_security_definer_role_helper.sql — removes the exposed SECURITY DEFINER role-check RPC and uses RLS-aware predicates.
13. migrations/013_optimize_public_and_staff_read_policies.sql — removes overlapping public/staff SELECT policies.
14. migrations/014_public_domain_catalogue_grant.sql — grants anonymous/authenticated SELECT on the public subject taxonomy; the existing RLS policy still controls row visibility.
15. migrations/015_shared_learning_research_community.sql — shared profiles, courses, lessons, enrolments, progress, AI learning session storage, research submissions and moderated community tables with ownership-based RLS.
16. migrations/016_harden_learner_workflow_permissions.sql — prevents learner-created assistant messages, self-awarded course completion, and forged research reviewer metadata; adds updated-at triggers.
17. migrations/017_index_learning_platform_foreign_keys.sql — adds indexes to learner ownership and enrolment foreign keys.
Live application: migrations 001–014 have been applied and verified in the connected Supabase project. The private Storage bucket named knowledge-source-files exists.

## Bootstrap the first administrator
1. In Supabase Dashboard, open Authentication → Users and create/invite your own account.
2. Copy that Auth user's UUID.
3. In SQL Editor, replace the placeholder and run:

    insert into public.user_roles(user_id, role)
    values ('YOUR-AUTH-USER-UUID', 'admin')
    on conflict (user_id) do update set role='admin';

Do not paste the UUID, database password, or secret keys into public source files or chat. The service-role key bypasses RLS and must stay only in the backend's private environment.

## Security model
- RLS is enabled on application tables.
- Anonymous readers see only published and human-verified knowledge records, plus public taxonomy.
- Drafts and source files are not public.
- Admin/editor/reviewer roles are assigned explicitly by an administrator.
- Publishing requires verified review plus reviewer identity and timestamp.
- Original documents are stored in a private bucket.

## Backend deployment
The API and worker are in knowledge/backend. See backend/README.md and backend/WORKER.md. Configure secrets in the hosting provider's environment settings, never in GitHub. Deploy the API as a web service and the queue worker as a separate background worker. Configure CORS with the actual site origin. The worker must be running to process queued documents.

## Mobilization and InfoManager architecture
- Mobilization workers are intended to collect metadata or content only from registered, enabled sources and permitted access methods. The source registry is disabled by default; each source must be reviewed and enabled deliberately.
- Every harvested item automatically creates an InfoManager job and tasks for deduplication, classification, metadata, rights/provenance, quality review, and database structuring.
- This migration creates the queues and assignment trigger; it does not yet provide a live global crawler or complete InfoManager processing runtime. Those require source-specific connectors, network safety controls, and the specialist processing service.
- Copyrighted content without permission must remain metadata-only or be rejected according to source policy. Unknown rights are never treated as permission. Human review remains mandatory before publication.

## Current status
Database migrations and storage are live and verified in Supabase. The FastAPI service and background workers are not deployed; admin dashboard operations and document processing remain unavailable until a backend execution environment is configured and health-checked. The new division tables are live, but browser workflows and AI provider integration still require completion and end-to-end testing.

## Worker Failure Recovery
- Migration 009 adds a service-role-only recovery function for jobs left in `processing` after a worker stops reporting.
- Any live trusted worker checks the recovery queue at most once per minute. The admin dashboard also exposes a manual recovery action.
- A stale lease defaults to 15 minutes; jobs are requeued while attempts remain, otherwise moved to a terminal failure or human-review state.
- Recovery is best-effort when at least one worker remains alive. If every worker process is down, an administrator must restart a worker or invoke recovery after the service returns.

## Worker Intelligence & Control
- Migration 008 adds a service-role-only worker heartbeat registry.
- Updated document, mobilization and InfoManager workers report random process-scoped IDs, status, team and active task/job.
- Admin API: `/api/v1/admin/observability/workers`; stale status is calculated after 90 seconds without a heartbeat.
- Deploy updated workers and apply migration 008 to see live heartbeats. Existing deployments will not report until restarted.

## Admin Intelligence & Worker Security
- Admin-only API endpoints: `/api/v1/admin/observability/overview` and `/api/v1/admin/observability/activity`.
- Migration 007 creates an audit event for inserts, updates and deletes across source registration, documents, ingestion, mobilization, InfoManager and knowledge-record tables.
- Audit payloads use an allow-list of operational metadata. Document bodies, storage keys, credentials and arbitrary source metadata are not copied into the audit feed.
- The activity feed is admin-only under RLS. The backend endpoint additionally checks the authenticated user's admin role.
- Workers use random process-scoped IDs where an ID is required, and exception details are redacted before being persisted.
- Network access remains limited to explicitly approved HTTPS source hosts. Workers do not spoof legitimate crawler identity or bypass source access controls.
- No software can guarantee that a server or its network traffic is impossible to track. Use private networking, firewall/egress restrictions, TLS, secret rotation and provider-level access controls for stronger protection.


## Worker Reliability v2
- Migration 010 replaces the InfoManager claim function so each task increments its attempt counter and cannot be claimed beyond its configured retry budget.
- InfoManager processing exceptions are requeued while attempts remain; exhausted tasks become failed and the InfoManager job is routed to human review.
- Stale mobilization recovery now advances a source schedule only when a job becomes terminal during that recovery call, not because of historical lease-expired failures.
- Apply migration 010 after migration 009. Migration 010 is included in the live applied migration history; updated workers still need deployment or local execution.


## Live Supabase verification (2026-12-13)
- Project `sridha-knowledge-house` is active and connected.
- Migrations 001–017 are recorded in Supabase migration history, including the public domain catalogue grant, shared learning/research/community schema, permission hardening and foreign-key indexes.
- Public schema has 27 tables; RLS is enabled on all 27.
- Seeded taxonomy: 13 domain rows (12 subject domains plus the unclassified holding domain) and 87 topics.
- Private Storage bucket `knowledge-source-files` exists with a 50 MiB limit and PDF/DOCX/TXT/Markdown MIME allow-list.
- One Supabase Auth user exists and has the admin role assigned in `public.user_roles`.
- Latest Supabase advisor audit reported one remaining warning: leaked-password protection is disabled. Enable it in Dashboard → Authentication → Settings → Password Security. Do not treat the audit as fully clean until this is enabled and rechecked.
- Backend API and worker services are not deployed. The admin browser can authenticate, but dashboard data, uploads and processing remain unavailable until the API is deployed and configured. A GitHub commit does not deploy services.


## GitHub deployment automation update (2026-12-13)

The repository now includes `supabase/migrations/` with timestamped baseline migrations 001–017. Each baseline file is byte-for-byte identical to its corresponding legacy SQL file under `knowledge/database/migrations/`, and its 14-digit version/name matches the live Supabase migration history. These are already-applied baseline migrations; do not execute or replay them manually.

Supabase GitHub integration uses `supabase/migrations/` as its migration source. With the integration enabled for this repository, working directory `.`, production branch `main`, and **Deploy to production** enabled, future new migration files merged to `main` are applied automatically. The GitHub Actions workflow `.github/workflows/supabase-migrations.yml` checks migration filename format, unique versions, ordering and non-empty SQL. The native Supabase integration is the sole production migration deployer; no duplicate `supabase db push` workflow is configured.

This repository update does not itself prove that a Supabase production deployment ran successfully. Verify the integration's deployment logs in Supabase Dashboard after the push. Keep existing project settings and secrets in the dashboard; no database password, access token or service-role key is stored in Git.
