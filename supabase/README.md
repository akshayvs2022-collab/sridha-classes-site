# Supabase deployment automation — SRIDHA CLASSES

## Production source of truth
- Supabase GitHub integration watches this repository's `main` branch.
- The integration reads database migrations only from `supabase/migrations/`.
- The 20 files in this directory correspond to the live `supabase_migrations.schema_migrations` history. Migrations 001–017 are the original applied baseline; migrations 018–020 were applied to the connected production project through the Supabase database tool and then recorded here with exact matching 14-digit versions and names.
- These applied files are for version control and drift prevention. They must NOT be edited or replayed manually.
- New schema changes must be added as new timestamped SQL files in `supabase/migrations/`; never modify an already-applied migration.
- Keep the legacy copies under `knowledge/database/migrations/` for historical documentation. Do not add new migrations there.

## Deployment flow
1. Develop a change on a feature branch.
2. Add a new migration in `supabase/migrations/`.
3. Open a pull request and wait for repository CI plus the Supabase integration's preview/migration check (if preview branching is enabled).
4. Review the SQL and deployment result.
5. Merge to `main`; Supabase GitHub integration applies pending migrations when **Deploy to production** is enabled in Supabase Dashboard → Project Settings → Integrations → GitHub.
6. Verify the deployment in Supabase Dashboard → Integrations → GitHub / Branches deployment logs and confirm the live migration history.

## Safety
- Do not run any already-applied SQL files manually; their versions are already present in production history.
- Do not configure a second GitHub Actions `db push` deployment alongside the native Supabase GitHub integration. Avoid two independent deployers racing on the same database.
- No service-role key, database password, or access token belongs in the repository.
- Production deploy is migration-only unless the Supabase integration is explicitly configured for additional resources.
- GitHub Actions validates migration naming/order; Supabase's own integration performs deployment.
- Preview database branching may require a paid Supabase plan. Do not enable paid branching or hosting without explicit approval.

## Current project
- Project ref: `hqeihrfdcaxwctdnlpev`
- Production branch: `main`
- Supabase CLI project configuration is intentionally not included yet; no Auth/API/storage configuration is being silently pushed from this repository.
