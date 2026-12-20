-- Consolidate overlapping permissive policies without changing intended access.
-- Public reads remain public; owners retain their scoped actions; staff retain moderation.
begin;

drop policy if exists "Public read published courses" on public.courses;
drop policy if exists "Staff manage courses" on public.courses;
create policy "Read published courses or staff access" on public.courses for select to anon,authenticated
using (status='published' or exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','editor')));
create policy "Staff insert courses" on public.courses for insert to authenticated
with check (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','editor')));
create policy "Staff update courses" on public.courses for update to authenticated
using (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','editor')))
with check (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','editor')));
create policy "Staff delete courses" on public.courses for delete to authenticated
using (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','editor')));

drop policy if exists "Public read published lessons" on public.course_lessons;
drop policy if exists "Staff manage lessons" on public.course_lessons;
create policy "Read published lessons or staff access" on public.course_lessons for select to anon,authenticated
using ((status='published' and exists(select 1 from public.courses c where c.id=course_id and c.status='published'))
or exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','editor')));
create policy "Staff insert lessons" on public.course_lessons for insert to authenticated
with check (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','editor')));
create policy "Staff update lessons" on public.course_lessons for update to authenticated
using (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','editor')))
with check (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','editor')));
create policy "Staff delete lessons" on public.course_lessons for delete to authenticated
using (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','editor')));

drop policy if exists "Public read published community posts" on public.community_posts;
drop policy if exists "Authors read own community posts" on public.community_posts;
drop policy if exists "Users create pending community posts" on public.community_posts;
drop policy if exists "Authors update own pending posts" on public.community_posts;
drop policy if exists "Moderators manage community posts" on public.community_posts;
create policy "Read published own or moderated community posts" on public.community_posts for select to anon,authenticated
using (status='published' or user_id=(select auth.uid()) or exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','reviewer')));
create policy "Create pending posts or moderator posts" on public.community_posts for insert to authenticated
with check ((user_id=(select auth.uid()) and status='pending') or exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','reviewer')));
create policy "Update own pending or moderated posts" on public.community_posts for update to authenticated
using ((user_id=(select auth.uid()) and status='pending') or exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','reviewer')))
with check ((user_id=(select auth.uid()) and status='pending') or exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','reviewer')));
create policy "Moderators delete community posts" on public.community_posts for delete to authenticated
using (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','reviewer')));

drop policy if exists "Public read published comments" on public.community_comments;
drop policy if exists "Authors read own comments" on public.community_comments;
drop policy if exists "Users create pending comments" on public.community_comments;
drop policy if exists "Moderators manage comments" on public.community_comments;
create policy "Read published own or moderated comments" on public.community_comments for select to anon,authenticated
using ((status='published' and exists(select 1 from public.community_posts p where p.id=post_id and p.status='published'))
or user_id=(select auth.uid()) or exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','reviewer')));
create policy "Create pending comments or moderator comments" on public.community_comments for insert to authenticated
with check ((user_id=(select auth.uid()) and status='pending' and exists(select 1 from public.community_posts p where p.id=post_id and p.status='published'))
or exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','reviewer')));
create policy "Moderators update comments" on public.community_comments for update to authenticated
using (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','reviewer')))
with check (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','reviewer')));
create policy "Moderators delete comments" on public.community_comments for delete to authenticated
using (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','reviewer')));

drop policy if exists "Public read reactions" on public.community_reactions;
drop policy if exists "Users manage own reactions" on public.community_reactions;
create policy "Read reactions on published posts" on public.community_reactions for select to anon,authenticated
using (exists(select 1 from public.community_posts p where p.id=post_id and p.status='published'));
create policy "Users add own reactions" on public.community_reactions for insert to authenticated
with check (user_id=(select auth.uid()) and exists(select 1 from public.community_posts p where p.id=post_id and p.status='published'));
create policy "Users update own reactions" on public.community_reactions for update to authenticated
using (user_id=(select auth.uid()) and exists(select 1 from public.community_posts p where p.id=post_id and p.status='published'))
with check (user_id=(select auth.uid()) and exists(select 1 from public.community_posts p where p.id=post_id and p.status='published'));
create policy "Users delete own reactions" on public.community_reactions for delete to authenticated
using (user_id=(select auth.uid()) and exists(select 1 from public.community_posts p where p.id=post_id and p.status='published'));

drop policy if exists "Users update own draft research" on public.research_submissions;
drop policy if exists "Reviewers update research status" on public.research_submissions;
create policy "Owners or reviewers update research" on public.research_submissions for update to authenticated
using ((user_id=(select auth.uid()) and status in ('draft','needs_revision') and reviewer_id is null)
or exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','reviewer')))
with check ((user_id=(select auth.uid()) and status in ('draft','submitted','needs_revision') and reviewer_id is null and reviewer_notes is null)
or exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','reviewer')));

commit;