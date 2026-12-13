-- Cover high-traffic learner ownership foreign keys.
begin;
create index if not exists courses_created_by_idx on public.courses(created_by);
create index if not exists ai_learning_messages_user_id_idx on public.ai_learning_messages(user_id);
create index if not exists community_posts_user_id_idx on public.community_posts(user_id);
create index if not exists community_comments_user_id_idx on public.community_comments(user_id);
create index if not exists community_reactions_user_id_idx on public.community_reactions(user_id);
create index if not exists research_submissions_reviewer_id_idx on public.research_submissions(reviewer_id);
create index if not exists course_enrollments_course_id_idx on public.course_enrollments(course_id);
create index if not exists lesson_progress_lesson_id_idx on public.lesson_progress(lesson_id);
commit;
