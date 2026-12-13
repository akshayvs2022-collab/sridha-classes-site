# SRIDHA CLASSES — Live database setup

Version-controlled Supabase/PostgreSQL migrations are in migrations/. A GitHub commit does not execute SQL in Supabase.

## Apply in order
Open Supabase Dashboard → SQL Editor. For each migration below, open the file in this private repository, copy its complete contents into a new SQL query, and run it in order:
1. migrations/001_initial_knowledge_platform.sql — core tables, indexes, RLS, base domains.
2. migrations/002_seed_topics.sql — subject topics.
3. migrations/003_private_storage_and_search.sql — private source-document bucket and published-content search RPC.
4. migrations/004_worker_queue.sql — unclassified holding domain and atomic worker job claiming.

Afterward verify tables in Table Editor and confirm the private Storage bucket named knowledge-source-files exists.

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

## Current status
Migrations and application code are committed, but SQL must still be executed manually in Supabase and backend/worker services must be deployed. No live database, storage bucket, API, or worker deployment is claimed until those steps are confirmed.
