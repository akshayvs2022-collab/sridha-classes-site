# SRIDHA CLASSES — Live database setup

This directory contains version-controlled PostgreSQL migrations for the Knowledge House. The database is not deployed merely by committing these files.

## Before applying
1. Create the Supabase project in the SRIDHA CLASSES organization.
2. Keep the database password in a password manager. Never commit it.
3. In Supabase Dashboard, open **SQL Editor** and create a new query.
4. Copy the full contents of migrations/001_initial_knowledge_platform.sql, run it, and confirm it completes successfully.
5. Verify the tables under **Table Editor**: domains, topics, user_roles, sources, documents, ingestion_jobs, knowledge_records, record_topics, record_reviews.

## Bootstrap the first administrator
1. In Supabase Dashboard, open **Authentication → Users** and create/invite your own account.
2. Copy that account's UUID from the Auth users table.
3. In SQL Editor, run the following after replacing the placeholder with your own Auth user UUID:

    insert into public.user_roles(user_id, role)
    values ('YOUR-AUTH-USER-UUID', 'admin')
    on conflict (user_id) do update set role='admin';

Do not expose the service-role key or database password in browser code, GitHub, screenshots, or chat. The anon/publishable key is not a secret, but it must still be used with RLS policies.

## Security model
- RLS is enabled on every application table.
- Anonymous users can read only published and human-verified knowledge records, plus public domain/topic taxonomy.
- Authenticated users without a staff role cannot read drafts or write content.
- Staff roles are admin, editor and reviewer. Role assignment is a trusted admin operation.
- A record cannot be published unless its review status is verified and a reviewer identity and timestamp are recorded.
- Document storage should use a private bucket; do not make original uploaded books publicly downloadable by default.

## Search
The migration adds a PostgreSQL full-text search vector and GIN index. Later API work will expose a restricted search function with pagination and safe query handling.

## Current status
Migration 001 is authored in GitHub but must still be run manually in the Supabase SQL Editor. No Supabase credentials have been accessed by this repository integration, and no live database changes are claimed until you execute it successfully.
