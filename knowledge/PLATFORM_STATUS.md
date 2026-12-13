# SRIDHA CLASSES — Platform implementation status

Last updated: 2026-12-13

## Connected foundations

- Private GitHub repository; no public visibility change.
- Supabase Auth client uses the browser-safe publishable key from `assets/admin-config.js`. The service-role key is not shipped to the browser.
- Shared learner account page: `account.html`.
- Shared learner client and division workflows: `assets/platform.js`, `assets/divisions.js`.
- Digital Academy supports published course discovery and learner enrolment. Staff can create and publish courses in `admin-divisions.html`; lesson creation is available, but lesson publication and full lesson player/progress UX are not yet complete.
- AI Learning stores private learner sessions and questions. It does not generate AI answers until a model provider and secure server-side inference endpoint are configured.
- Research Centre accepts private research submissions and supports reviewer status changes.
- Learning Community accepts pending posts and exposes published posts only. Admin/reviewer moderation is available.
- Knowledge Library public catalogue and published-record search are connected to Supabase.
- Migrations 001–016 are applied to the connected Supabase project. New division tables have RLS enabled and ownership/moderation policies.

## Not yet production complete

- FastAPI Knowledge API and document/InfoManager/mobilization workers are not deployed.
- No AI model provider credentials or inference service are configured.
- No published course records or lessons are seeded; an administrator must author and publish actual course material.
- No production browser end-to-end test has been run for registration, sign-in, enrolment, research submissions or moderation.
- No live domain, hosting deployment, CDN/cache configuration, backup/restore test, monitoring/alerting, or load test has been completed.
- Leaked-password protection remains disabled in Supabase Auth and must be enabled in Dashboard → Authentication → Settings → Password Security.
- The Supabase security advisor reports six worker/pipeline tables with RLS but no client policies. They are intended for trusted service-role worker/admin access only; verify they remain inaccessible to anon/authenticated clients.
- Community reporting, abuse handling, user blocking, and privacy/retention workflows remain to be implemented before opening the community widely.

## Cost and privacy guardrails

- Do not enable paid hosting, paid background workers, usage-based AI, or billing without explicit user approval.
- Never expose the Supabase service-role key in browser code, GitHub, screenshots, or chat.
- Keep the repository private.
- Treat submitted research, AI session messages and learner profile data as private.
- All user-generated community content remains pending until human moderation.
