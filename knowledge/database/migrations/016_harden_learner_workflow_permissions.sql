-- Tighten learner-controlled fields and make learning messages append-only.
begin;
drop policy if exists "Users manage own AI messages" on public.ai_learning_messages;
create policy "Users read own AI messages" on public.ai_learning_messages for select to authenticated using (user_id=(select auth.uid()) and exists(select 1 from public.ai_learning_sessions s where s.id=session_id and s.user_id=(select auth.uid())));
create policy "Learners can add their own questions" on public.ai_learning_messages for insert to authenticated with check (user_id=(select auth.uid()) and role='user' and exists(select 1 from public.ai_learning_sessions s where s.id=session_id and s.user_id=(select auth.uid())));
revoke update,delete on public.ai_learning_messages from authenticated;
drop policy if exists "Users enroll themselves" on public.course_enrollments;
create policy "Users enroll themselves" on public.course_enrollments for insert to authenticated with check (user_id=(select auth.uid()) and status='active' and completed_at is null and exists(select 1 from public.courses c where c.id=course_id and c.status='published'));
drop policy if exists "Users update own enrollment" on public.course_enrollments;
revoke update on public.course_enrollments from authenticated;
drop policy if exists "Users create own research submissions" on public.research_submissions;
create policy "Users create own research submissions" on public.research_submissions for insert to authenticated with check (user_id=(select auth.uid()) and status in ('draft','submitted') and reviewer_id is null and reviewer_notes is null);
drop policy if exists "Users update own draft research" on public.research_submissions;
create policy "Users update own draft research" on public.research_submissions for update to authenticated using (user_id=(select auth.uid()) and status in ('draft','needs_revision') and reviewer_id is null) with check (user_id=(select auth.uid()) and status in ('draft','submitted','needs_revision') and reviewer_id is null and reviewer_notes is null);
do $$
declare t text;
begin
 foreach t in array array['profiles','courses','course_lessons','lesson_progress','ai_learning_sessions','research_submissions','community_posts','community_comments'] loop
  execute format('drop trigger if exists %I on public.%I',t||'_touch_updated_at',t);
  execute format('create trigger %I before update on public.%I for each row execute function public.set_updated_at()',t||'_touch_updated_at',t);
 end loop;
end $$;
commit;