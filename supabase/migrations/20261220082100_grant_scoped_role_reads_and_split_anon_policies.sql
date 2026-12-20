-- Fix role-table visibility for RLS predicates and separate anonymous public reads.
-- The user_roles RLS policy still exposes only the signed-in user's own role row.
begin;

grant select on public.user_roles to authenticated;

drop policy if exists "Read published courses or staff access" on public.courses;
create policy "Public read published courses" on public.courses for select to anon using (status='published');
create policy "Authenticated read published courses or staff access" on public.courses for select to authenticated
using (status='published' or exists (select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','editor')));

drop policy if exists "Read published lessons or staff access" on public.course_lessons;
create policy "Public read published lessons" on public.course_lessons for select to anon
using (status='published' and exists (select 1 from public.courses c where c.id=course_id and c.status='published'));
create policy "Authenticated read published lessons or staff access" on public.course_lessons for select to authenticated
using ((status='published' and exists (select 1 from public.courses c where c.id=course_id and c.status='published'))
or exists (select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','editor')));

drop policy if exists "Read published own or moderated community posts" on public.community_posts;
create policy "Public read published community posts" on public.community_posts for select to anon using (status='published');
create policy "Authenticated read published own or moderated community posts" on public.community_posts for select to authenticated
using (status='published' or user_id=(select auth.uid()) or exists (select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','reviewer')));

drop policy if exists "Read published own or moderated comments" on public.community_comments;
create policy "Public read published comments" on public.community_comments for select to anon
using (status='published' and exists (select 1 from public.community_posts p where p.id=post_id and p.status='published'));
create policy "Authenticated read published own or moderated comments" on public.community_comments for select to authenticated
using ((status='published' and exists (select 1 from public.community_posts p where p.id=post_id and p.status='published'))
or user_id=(select auth.uid()) or exists (select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','reviewer')));

commit;