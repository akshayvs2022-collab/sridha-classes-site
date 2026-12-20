-- Restore public read access to the intended knowledge catalogue with row-level filtering.
begin;

grant select on public.topics to anon, authenticated;
grant select on public.knowledge_records to anon, authenticated;
grant select on public.record_topics to anon, authenticated;

drop policy if exists "Read published or staff knowledge records" on public.knowledge_records;
create policy "Public read published verified knowledge" on public.knowledge_records
for select to anon using (publication_status='published' and review_status='verified');
create policy "Authenticated read published verified or staff knowledge" on public.knowledge_records
for select to authenticated
using ((publication_status='published' and review_status='verified')
or exists (select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','editor','reviewer')));

drop policy if exists "Staff manage record_topics" on public.record_topics;
create policy "Public read topics of published verified records" on public.record_topics
for select to anon using (exists (select 1 from public.knowledge_records k where k.id=record_id and k.publication_status='published' and k.review_status='verified'));
create policy "Authenticated read topics or staff access" on public.record_topics
for select to authenticated using (
  exists (select 1 from public.knowledge_records k where k.id=record_id and k.publication_status='published' and k.review_status='verified')
  or exists (select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','editor','reviewer'))
);
create policy "Staff insert record topics" on public.record_topics for insert to authenticated
with check (exists (select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','editor','reviewer')));
create policy "Staff update record topics" on public.record_topics for update to authenticated
using (exists (select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','editor','reviewer')))
with check (exists (select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','editor','reviewer')));
create policy "Staff delete record topics" on public.record_topics for delete to authenticated
using (exists (select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','editor','reviewer')));

commit;