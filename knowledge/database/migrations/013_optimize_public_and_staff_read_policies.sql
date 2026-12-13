-- Avoid overlapping SELECT policies while preserving public read and staff write access.
begin;

drop policy if exists "Staff manage domains" on public.domains;
create policy "Staff insert domains" on public.domains for insert to authenticated
with check (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role=any(array['admin','editor','reviewer'])));
create policy "Staff update domains" on public.domains for update to authenticated
using (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role=any(array['admin','editor','reviewer'])))
with check (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role=any(array['admin','editor','reviewer'])));
create policy "Staff delete domains" on public.domains for delete to authenticated
using (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role=any(array['admin','editor','reviewer'])));

drop policy if exists "Staff manage topics" on public.topics;
create policy "Staff insert topics" on public.topics for insert to authenticated
with check (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role=any(array['admin','editor','reviewer'])));
create policy "Staff update topics" on public.topics for update to authenticated
using (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role=any(array['admin','editor','reviewer'])))
with check (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role=any(array['admin','editor','reviewer'])));
create policy "Staff delete topics" on public.topics for delete to authenticated
using (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role=any(array['admin','editor','reviewer'])));

drop policy if exists "Staff manage knowledge_records" on public.knowledge_records;
drop policy if exists "Public can read published verified records" on public.knowledge_records;
create policy "Read published or staff knowledge records" on public.knowledge_records for select
using (
  (publication_status='published' and review_status='verified')
  or exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role=any(array['admin','editor','reviewer']))
);
create policy "Staff insert knowledge records" on public.knowledge_records for insert to authenticated
with check (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role=any(array['admin','editor','reviewer'])));
create policy "Staff update knowledge records" on public.knowledge_records for update to authenticated
using (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role=any(array['admin','editor','reviewer'])))
with check (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role=any(array['admin','editor','reviewer'])));
create policy "Staff delete knowledge records" on public.knowledge_records for delete to authenticated
using (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role=any(array['admin','editor','reviewer'])));

commit;
