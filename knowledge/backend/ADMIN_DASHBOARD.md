# SRIDHA CLASSES Admin Dashboard

The first browser dashboard is available at `/admin.html`. It is intentionally not linked from the public navigation and includes `noindex,nofollow`; these are not access controls. Actual protection is Supabase Auth plus the backend's admin-role check.

## Browser configuration

Edit `assets/admin-config.js` and set:

- `SUPABASE_URL`: Supabase project URL.
- `SUPABASE_ANON_KEY`: public anon/publishable key only.
- `API_BASE_URL`: deployed Knowledge API base URL, without a trailing slash.

Never put `SUPABASE_SERVICE_ROLE_KEY`, database passwords, JWT signing secrets, or hosting secrets in browser files. The service-role key belongs only in the backend hosting provider's secret environment.

## Required backend configuration

Set backend environment variables in the hosting provider:

- `SUPABASE_URL`
- `SUPABASE_ANON_KEY`
- `SUPABASE_SERVICE_ROLE_KEY`
- `CORS_ORIGINS`: exact origin serving the admin page (for example, the deployed website origin).

Deploy the Knowledge API and apply database migrations 001–007 in order before expecting dashboard data.

## Admin account

1. Create the first user in Supabase Auth.
2. Assign that user's UUID the `admin` role in `public.user_roles` using the secure Supabase SQL editor.
3. Sign in at `/admin.html` with that Auth account.

Do not expose the SQL editor or service-role credentials to the browser.

## Current scope and limitations

The dashboard reads the existing endpoints:

- `GET /api/v1/admin/observability/overview`
- `GET /api/v1/admin/observability/records`
- `GET /api/v1/admin/observability/activity`

It is read-only. It does not yet register/approve sources, retry or cancel jobs, review records, publish content, or expose per-worker live heartbeats. Those controls need dedicated backend endpoints, authorization tests, and audit events before they are added to the UI.

The dashboard has been committed to the private repository but is not deployed or connected to a live Supabase project. No live authentication, database, or end-to-end test has been performed yet.
