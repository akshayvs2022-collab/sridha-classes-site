-- SRIDHA CLASSES shared learning, research and community foundation
begin;

create table if not exists public.profiles (
  user_id uuid primary key references auth.users(id) on delete cascade,
  display_name text not null default '' check (char_length(display_name) <= 100),
  bio text not null default '' check (char_length(bio) <= 500),
  avatar_url text,
  locale text not null default 'en' check (char_length(locale) <= 16),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create table if not exists public.courses (
  id uuid primary key default gen_random_uuid(),
  slug text not null unique check (slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$'),
  title text not null check (char_length(title) between 3 and 200),
  description text not null default '', subject text not null default '',
  level text not null default 'all-levels', language text not null default 'en',
  status text not null default 'draft' check (status in ('draft','published','archived')),
  created_by uuid references auth.users(id) on delete set null,
  created_at timestamptz not null default now(), updated_at timestamptz not null default now()
);
create table if not exists public.course_lessons (
  id uuid primary key default gen_random_uuid(), course_id uuid not null references public.courses(id) on delete cascade,
  title text not null check (char_length(title) between 1 and 200), summary text not null default '',
  body text not null default '', position integer not null default 1 check (position > 0),
  status text not null default 'draft' check (status in ('draft','published')),
  created_at timestamptz not null default now(), updated_at timestamptz not null default now(),
  unique(course_id,position)
);
create table if not exists public.course_enrollments (
  id uuid primary key default gen_random_uuid(), course_id uuid not null references public.courses(id) on delete cascade,
  user_id uuid not null references auth.users(id) on delete cascade,
  status text not null default 'active' check (status in ('active','completed','cancelled')),
  enrolled_at timestamptz not null default now(), completed_at timestamptz, unique(course_id,user_id)
);
create table if not exists public.lesson_progress (
  id uuid primary key default gen_random_uuid(), lesson_id uuid not null references public.course_lessons(id) on delete cascade,
  user_id uuid not null references auth.users(id) on delete cascade,
  status text not null default 'in_progress' check (status in ('in_progress','completed')),
  last_position_seconds integer not null default 0 check (last_position_seconds >= 0),
  updated_at timestamptz not null default now(), unique(lesson_id,user_id)
);
create table if not exists public.ai_learning_sessions (
  id uuid primary key default gen_random_uuid(), user_id uuid not null references auth.users(id) on delete cascade,
  title text not null default 'Learning session' check (char_length(title) <= 200),
  subject text not null default '', status text not null default 'active' check (status in ('active','completed','archived')),
  created_at timestamptz not null default now(), updated_at timestamptz not null default now()
);
create table if not exists public.ai_learning_messages (
  id uuid primary key default gen_random_uuid(), session_id uuid not null references public.ai_learning_sessions(id) on delete cascade,
  user_id uuid not null references auth.users(id) on delete cascade,
  role text not null check (role in ('user','assistant')),
  content text not null check (char_length(content) between 1 and 20000), created_at timestamptz not null default now()
);
create table if not exists public.research_submissions (
  id uuid primary key default gen_random_uuid(), user_id uuid not null references auth.users(id) on delete cascade,
  title text not null check (char_length(title) between 5 and 250),
  abstract text not null check (char_length(abstract) between 20 and 10000),
  field text not null default '', methodology text not null default '',
  source_links text[] not null default '{}',
  status text not null default 'draft' check (status in ('draft','submitted','in_review','needs_revision','accepted','rejected')),
  reviewer_id uuid references auth.users(id) on delete set null, reviewer_notes text, submitted_at timestamptz,
  created_at timestamptz not null default now(), updated_at timestamptz not null default now()
);
create table if not exists public.community_posts (
  id uuid primary key default gen_random_uuid(), user_id uuid not null references auth.users(id) on delete cascade,
  title text not null check (char_length(title) between 3 and 200),
  body text not null check (char_length(body) between 1 and 10000), topic text not null default 'general',
  status text not null default 'pending' check (status in ('pending','published','hidden','removed')),
  created_at timestamptz not null default now(), updated_at timestamptz not null default now()
);
create table if not exists public.community_comments (
  id uuid primary key default gen_random_uuid(), post_id uuid not null references public.community_posts(id) on delete cascade,
  user_id uuid not null references auth.users(id) on delete cascade,
  body text not null check (char_length(body) between 1 and 5000),
  status text not null default 'pending' check (status in ('pending','published','hidden','removed')),
  created_at timestamptz not null default now(), updated_at timestamptz not null default now()
);
create table if not exists public.community_reactions (
  post_id uuid not null references public.community_posts(id) on delete cascade,
  user_id uuid not null references auth.users(id) on delete cascade,
  reaction text not null default 'like' check (reaction in ('like','insightful','helpful')),
  created_at timestamptz not null default now(), primary key(post_id,user_id,reaction)
);
create index if not exists course_lessons_course_position_idx on public.course_lessons(course_id,position);
create index if not exists enrollments_user_status_idx on public.course_enrollments(user_id,status);
create index if not exists lesson_progress_user_idx on public.lesson_progress(user_id,updated_at desc);
create index if not exists ai_sessions_user_idx on public.ai_learning_sessions(user_id,updated_at desc);
create index if not exists ai_messages_session_idx on public.ai_learning_messages(session_id,created_at);
create index if not exists research_submissions_owner_idx on public.research_submissions(user_id,updated_at desc);
create index if not exists community_posts_public_idx on public.community_posts(status,created_at desc);
create index if not exists community_comments_post_idx on public.community_comments(post_id,created_at);
alter table public.profiles enable row level security;
alter table public.courses enable row level security;
alter table public.course_lessons enable row level security;
alter table public.course_enrollments enable row level security;
alter table public.lesson_progress enable row level security;
alter table public.ai_learning_sessions enable row level security;
alter table public.ai_learning_messages enable row level security;
alter table public.research_submissions enable row level security;
alter table public.community_posts enable row level security;
alter table public.community_comments enable row level security;
alter table public.community_reactions enable row level security;

create policy "Profiles read own or staff" on public.profiles for select to authenticated using (user_id=(select auth.uid()) or exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role='admin'));
create policy "Profiles update own" on public.profiles for update to authenticated using (user_id=(select auth.uid())) with check (user_id=(select auth.uid()));
create policy "Profiles insert own" on public.profiles for insert to authenticated with check (user_id=(select auth.uid()));
create policy "Public read published courses" on public.courses for select to anon,authenticated using (status='published');
create policy "Staff manage courses" on public.courses for all to authenticated using (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','editor'))) with check (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','editor')));
create policy "Public read published lessons" on public.course_lessons for select to anon,authenticated using (status='published' and exists(select 1 from public.courses c where c.id=course_id and c.status='published'));
create policy "Staff manage lessons" on public.course_lessons for all to authenticated using (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','editor'))) with check (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','editor')));
create policy "Users read own enrollments" on public.course_enrollments for select to authenticated using (user_id=(select auth.uid()));
create policy "Users enroll themselves" on public.course_enrollments for insert to authenticated with check (user_id=(select auth.uid()) and exists(select 1 from public.courses c where c.id=course_id and c.status='published'));
create policy "Users update own enrollment" on public.course_enrollments for update to authenticated using (user_id=(select auth.uid())) with check (user_id=(select auth.uid()));
create policy "Users manage own lesson progress" on public.lesson_progress for all to authenticated using (user_id=(select auth.uid()) and exists(select 1 from public.course_enrollments e where e.user_id=(select auth.uid()) and e.course_id=(select l.course_id from public.course_lessons l where l.id=lesson_id) and e.status='active')) with check (user_id=(select auth.uid()) and exists(select 1 from public.course_enrollments e join public.course_lessons l on l.course_id=e.course_id where e.user_id=(select auth.uid()) and l.id=lesson_id and e.status='active'));
create policy "Users manage own AI sessions" on public.ai_learning_sessions for all to authenticated using (user_id=(select auth.uid())) with check (user_id=(select auth.uid()));
create policy "Users manage own AI messages" on public.ai_learning_messages for all to authenticated using (user_id=(select auth.uid()) and exists(select 1 from public.ai_learning_sessions s where s.id=session_id and s.user_id=(select auth.uid()))) with check (user_id=(select auth.uid()) and exists(select 1 from public.ai_learning_sessions s where s.id=session_id and s.user_id=(select auth.uid())));
create policy "Users read own research submissions" on public.research_submissions for select to authenticated using (user_id=(select auth.uid()) or exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','reviewer')));
create policy "Users create own research submissions" on public.research_submissions for insert to authenticated with check (user_id=(select auth.uid()) and status in ('draft','submitted'));
create policy "Users update own draft research" on public.research_submissions for update to authenticated using (user_id=(select auth.uid()) and status in ('draft','needs_revision')) with check (user_id=(select auth.uid()) and status in ('draft','submitted','needs_revision'));
create policy "Reviewers update research status" on public.research_submissions for update to authenticated using (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','reviewer'))) with check (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','reviewer')));
create policy "Public read published community posts" on public.community_posts for select to anon,authenticated using (status='published');
create policy "Authors read own community posts" on public.community_posts for select to authenticated using (user_id=(select auth.uid()));
create policy "Users create pending community posts" on public.community_posts for insert to authenticated with check (user_id=(select auth.uid()) and status='pending');
create policy "Authors update own pending posts" on public.community_posts for update to authenticated using (user_id=(select auth.uid()) and status='pending') with check (user_id=(select auth.uid()) and status='pending');
create policy "Moderators manage community posts" on public.community_posts for all to authenticated using (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','reviewer'))) with check (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','reviewer')));
create policy "Public read published comments" on public.community_comments for select to anon,authenticated using (status='published' and exists(select 1 from public.community_posts p where p.id=post_id and p.status='published'));
create policy "Authors read own comments" on public.community_comments for select to authenticated using (user_id=(select auth.uid()));
create policy "Users create pending comments" on public.community_comments for insert to authenticated with check (user_id=(select auth.uid()) and status='pending' and exists(select 1 from public.community_posts p where p.id=post_id and p.status='published'));
create policy "Moderators manage comments" on public.community_comments for all to authenticated using (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','reviewer'))) with check (exists(select 1 from public.user_roles r where r.user_id=(select auth.uid()) and r.role in ('admin','reviewer')));
create policy "Public read reactions" on public.community_reactions for select to anon,authenticated using (exists(select 1 from public.community_posts p where p.id=post_id and p.status='published'));
create policy "Users manage own reactions" on public.community_reactions for all to authenticated using (user_id=(select auth.uid()) and exists(select 1 from public.community_posts p where p.id=post_id and p.status='published')) with check (user_id=(select auth.uid()) and exists(select 1 from public.community_posts p where p.id=post_id and p.status='published'));

grant select on public.courses,public.course_lessons,public.community_posts,public.community_comments,public.community_reactions to anon,authenticated;
grant select,insert,update on public.profiles,public.course_enrollments,public.lesson_progress,public.ai_learning_sessions,public.ai_learning_messages,public.research_submissions,public.community_posts,public.community_comments,public.community_reactions to authenticated;
grant select,insert,update,delete on public.courses,public.course_lessons to authenticated;
commit;
