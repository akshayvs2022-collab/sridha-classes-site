-- Replace the exposed SECURITY DEFINER role helper with direct RLS-aware predicates.
begin;

drop policy if exists "Staff manage domains" on public.domains;
create policy "Staff manage domains" on public.domains for all to authenticated
using (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role=any(array['admin','editor','reviewer'])))
with check (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role=any(array['admin','editor','reviewer'])));

drop policy if exists "Staff manage topics" on public.topics;
create policy "Staff manage topics" on public.topics for all to authenticated
using (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role=any(array['admin','editor','reviewer'])))
with check (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role=any(array['admin','editor','reviewer'])));

drop policy if exists "Staff manage sources" on public.sources;
create policy "Staff manage sources" on public.sources for all to authenticated
using (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role=any(array['admin','editor','reviewer'])))
with check (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role=any(array['admin','editor','reviewer'])));

drop policy if exists "Staff manage documents" on public.documents;
create policy "Staff manage documents" on public.documents for all to authenticated
using (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role=any(array['admin','editor','reviewer'])))
with check (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role=any(array['admin','editor','reviewer'])));

drop policy if exists "Staff manage ingestion_jobs" on public.ingestion_jobs;
create policy "Staff manage ingestion_jobs" on public.ingestion_jobs for all to authenticated
using (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role=any(array['admin','editor','reviewer'])))
with check (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role=any(array['admin','editor','reviewer'])));

drop policy if exists "Staff manage knowledge_records" on public.knowledge_records;
create policy "Staff manage knowledge_records" on public.knowledge_records for all to authenticated
using (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role=any(array['admin','editor','reviewer'])))
with check (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role=any(array['admin','editor','reviewer'])));

drop policy if exists "Staff manage record_topics" on public.record_topics;
create policy "Staff manage record_topics" on public.record_topics for all to authenticated
using (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role=any(array['admin','editor','reviewer'])))
with check (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role=any(array['admin','editor','reviewer'])));

drop policy if exists "Staff manage record_reviews" on public.record_reviews;
create policy "Staff manage record_reviews" on public.record_reviews for all to authenticated
using (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role=any(array['admin','editor','reviewer'])))
with check (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role=any(array['admin','editor','reviewer'])));

drop policy if exists "Users can read own role" on public.user_roles;
create policy "Users can read own role" on public.user_roles for select to authenticated
using (user_id=(select auth.uid()));

drop policy if exists "Admins can read activity events" on public.admin_activity_events;
create policy "Admins can read activity events" on public.admin_activity_events for select to authenticated
using (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role='admin'));

drop policy if exists "Staff can read source files" on storage.objects;
create policy "Staff can read source files" on storage.objects for select to authenticated
using (bucket_id='knowledge-source-files' and exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role=any(array['admin','editor','reviewer'])));

drop policy if exists "Editors can upload source files" on storage.objects;
create policy "Editors can upload source files" on storage.objects for insert to authenticated
with check (bucket_id='knowledge-source-files' and exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role=any(array['admin','editor'])));

drop policy if exists "Editors can update source files" on storage.objects;
create policy "Editors can update source files" on storage.objects for update to authenticated
using (bucket_id='knowledge-source-files' and exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role=any(array['admin','editor'])))
with check (bucket_id='knowledge-source-files' and exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role=any(array['admin','editor'])));

revoke all on function public.has_platform_role(text[]) from public,anon,authenticated;
drop function public.has_platform_role(text[]);
commit;
