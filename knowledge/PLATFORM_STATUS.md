# SRIDHA CLASSES — Platform implementation status

Last updated: 2026-12-20

## Connected foundations

- Private GitHub repository; no public visibility change.
- Supabase Auth client uses the browser-safe publishable key from `assets/admin-config.js`. The service-role key is not shipped to the browser.
- Shared learner account page: `account.html` (email/password sign-up, sign-in and sign-out via Supabase Auth).
- Division administration: `admin-divisions.html` (staff-gated course authoring/publishing, research review status, and community post moderation).
- Shared learner client and division workflows: `assets/platform.js`, `assets/divisions.js`.
- Digital Academy supports published course discovery, learner enrolment, lesson viewing and completion tracking. Staff can create/publish courses and lessons in `admin-divisions.html`.
- AI Learning stores private learner sessions and questions. It does not generate AI answers until a model provider and secure server-side inference endpoint are configured.
- Research Centre accepts private research submissions and supports reviewer status changes.
- Learning Community accepts pending posts and exposes published posts only. Admin/reviewer moderation is available.
- Knowledge Library public catalogue and published-record search are connected to Supabase.
- Migrations 001–017 plus production migrations 018–020 are applied to the connected Supabase project. Migration 018 consolidates overlapping permissive policies; migration 019 grants authenticated users SELECT on `user_roles` while its RLS policy exposes only their own role, and separates anonymous public reads from staff role checks; migration 020 restores intended public read grants for topics and published/verified knowledge records while keeping row-level filters.

## Not yet production complete

- FastAPI Knowledge API and document/InfoManager/mobilization workers are not deployed.
- No AI model provider credentials or inference service are configured.
- No published course records or lessons are seeded; an administrator must author and publish actual course material.
- CI now checks inline JavaScript syntax in account, admin and division pages; production browser end-to-end tests for registration, sign-in, enrolment, research submissions and moderation are still pending.
- No live domain, hosting deployment, CDN/cache configuration, backup/restore test, monitoring/alerting, or load test has been completed.
- Leaked-password protection remains disabled. The connected Supabase organization is on the Free plan; Supabase documents leaked-password protection as Pro-plan-and-above, so this cannot be enabled without an explicit paid-plan upgrade. Do not upgrade or incur charges without user approval.
- Six worker/pipeline tables have RLS but no client policies by design. Live privilege checks confirmed `anon` and `authenticated` have no direct table SELECT/INSERT privileges on these tables.
- Live RLS smoke tests were run as `anon`, an ordinary authenticated identity, and the existing admin identity. Anonymous public catalogue/community reads no longer evaluate staff-role checks; the authenticated role can read only its own `user_roles` row; worker tables remain inaccessible to client roles. These smoke tests use currently empty learner/course/community datasets and do not replace real-user browser E2E testing.
- Supabase Performance Advisor currently reports zero warnings after policy consolidation. Security Advisor still reports the Free-plan leaked-password warning and six intentional worker tables with RLS but no client policies.
- Browser end-to-end tests for registration, sign-in, enrolment, research submissions and moderation remain pending. Community reporting, abuse handling, user blocking, and privacy/retention workflows remain to be implemented before opening the community widely.

## Cost and privacy guardrails

- Do not enable paid hosting, paid background workers, usage-based AI, or billing without explicit user approval.
- Never expose the Supabase service-role key in browser code, GitHub, screenshots, or chat.
- Keep the repository private.
- Treat submitted research, AI session messages and learner profile data as private.
- All user-generated community content remains pending until human moderation.
