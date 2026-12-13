-- SRIDHA CLASSES Knowledge House: initial PostgreSQL schema
-- Apply in Supabase SQL Editor. All content remains private until reviewed and published.
begin;

create extension if not exists pgcrypto;

create table if not exists public.domains (
  id text primary key,
  name text not null,
  group_name text not null,
  description text,
  created_at timestamptz not null default now()
);

create table if not exists public.topics (
  id text primary key,
  domain_id text not null references public.domains(id) on delete restrict,
  name text not null,
  parent_topic_id text references public.topics(id) on delete set null,
  created_at timestamptz not null default now(),
  unique(domain_id, name)
);

create table if not exists public.user_roles (
  user_id uuid primary key references auth.users(id) on delete cascade,
  role text not null check (role in ('admin','editor','reviewer')),
  created_at timestamptz not null default now()
);

create or replace function public.has_platform_role(allowed_roles text[])
returns boolean
language sql
stable
security definer
set search_path = ''
as $$
  select exists (
    select 1 from public.user_roles r
    where r.user_id = (select auth.uid()) and r.role = any(allowed_roles)
  );
$$;

revoke all on function public.has_platform_role(text[]) from public;
grant execute on function public.has_platform_role(text[]) to authenticated;

create table if not exists public.sources (
  id uuid primary key default gen_random_uuid(),
  source_type text not null check (source_type in ('official','academic','publisher','institutional','primary','community','user_submitted','other')),
  title text not null,
  publisher text,
  author_names text[] not null default '{}',
  source_url text,
  citation text,
  accessed_at date,
  rights_status text not null default 'unknown' check (rights_status in ('public_domain','open_license','permission_granted','all_rights_reserved','unknown')),
  license text,
  attribution text,
  permission_note text,
  sha256 text,
  created_by uuid references auth.users(id) on delete set null,
  created_at timestamptz not null default now(),
  constraint sources_sha256_format check (sha256 is null or sha256 ~ '^[a-f0-9]{64}$')
);

create table if not exists public.documents (
  id uuid primary key default gen_random_uuid(),
  source_id uuid references public.sources(id) on delete set null,
  original_filename text not null,
  storage_key text,
  mime_type text,
  file_size_bytes bigint check (file_size_bytes is null or file_size_bytes >= 0),
  sha256 text not null check (sha256 ~ '^[a-f0-9]{64}$'),
  page_count integer check (page_count is null or page_count >= 0),
  processing_status text not null default 'queued' check (processing_status in ('queued','processing','completed','completed_with_warnings','failed')),
  created_by uuid references auth.users(id) on delete set null,
  created_at timestamptz not null default now(),
  unique(sha256)
);

create table if not exists public.ingestion_jobs (
  id uuid primary key default gen_random_uuid(),
  document_id uuid references public.documents(id) on delete cascade,
  status text not null default 'queued' check (status in ('queued','processing','completed','completed_with_warnings','failed','cancelled')),
  worker_count integer not null default 1 check (worker_count between 1 and 64),
  units_total integer not null default 0 check (units_total >= 0),
  units_extracted integer not null default 0 check (units_extracted >= 0),
  error_detail jsonb not null default '[]'::jsonb,
  quality_report jsonb not null default '{}'::jsonb,
  started_at timestamptz,
  completed_at timestamptz,
  created_by uuid references auth.users(id) on delete set null,
  created_at timestamptz not null default now()
);

create table if not exists public.knowledge_records (
  id text primary key check (id ~ '^[a-z0-9][a-z0-9._-]{2,119}$'),
  title text not null check (char_length(title) between 3 and 300),
  summary text not null default '',
  domain_id text not null references public.domains(id) on delete restrict,
  content_type text not null check (content_type in ('article','book','chapter','research_paper','lecture','video','dataset','primary_source','question_set','course','document_extract','other')),
  language text not null default 'und',
  content text not null default '',
  source_id uuid references public.sources(id) on delete restrict,
  document_id uuid references public.documents(id) on delete set null,
  page_or_section text,
  page_number integer check (page_number is null or page_number > 0),
  review_status text not null default 'unreviewed' check (review_status in ('unreviewed','in_review','verified','needs_correction','rejected')),
  publication_status text not null default 'draft' check (publication_status in ('draft','published','archived')),
  reviewer_id uuid references auth.users(id) on delete set null,
  reviewed_at timestamptz,
  review_notes text,
  tags text[] not null default '{}',
  related_record_ids text[] not null default '{}',
  record_version integer not null default 1 check (record_version >= 1),
  search_vector tsvector generated always as (
    setweight(to_tsvector('simple', coalesce(title,'')), 'A') ||
    setweight(to_tsvector('simple', coalesce(summary,'')), 'B') ||
    setweight(to_tsvector('simple', coalesce(content,'')), 'C')
  ) stored,
  created_by uuid references auth.users(id) on delete set null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint verified_requires_reviewer check (review_status <> 'verified' or (reviewer_id is not null and reviewed_at is not null)),
  constraint published_requires_verification check (publication_status <> 'published' or review_status = 'verified')
);

create table if not exists public.record_topics (
  record_id text not null references public.knowledge_records(id) on delete cascade,
  topic_id text not null references public.topics(id) on delete restrict,
  primary key(record_id, topic_id)
);

create table if not exists public.record_reviews (
  id uuid primary key default gen_random_uuid(),
  record_id text not null references public.knowledge_records(id) on delete cascade,
  reviewer_id uuid not null references auth.users(id) on delete restrict,
  decision text not null check (decision in ('verified','needs_correction','rejected','in_review')),
  notes text,
  created_at timestamptz not null default now()
);

create index if not exists knowledge_records_search_idx on public.knowledge_records using gin(search_vector);
create index if not exists knowledge_records_domain_status_idx on public.knowledge_records(domain_id, review_status, publication_status);
create index if not exists knowledge_records_document_page_idx on public.knowledge_records(document_id, page_number);
create index if not exists sources_type_idx on public.sources(source_type);
create index if not exists ingestion_jobs_status_idx on public.ingestion_jobs(status, created_at desc);

create or replace function public.set_updated_at()
returns trigger language plpgsql set search_path = '' as $$
begin new.updated_at = now(); return new; end;
$$;
drop trigger if exists knowledge_records_set_updated_at on public.knowledge_records;
create trigger knowledge_records_set_updated_at before update on public.knowledge_records
for each row execute function public.set_updated_at();

-- Seed the initial 12 knowledge domains. Topics are seeded separately in migration 002.
insert into public.domains(id,name,group_name) values
('mathematics','Mathematics','science-technology'),
('natural-sciences','Natural Sciences','science-technology'),
('technology-computing','Technology & Computing','science-technology'),
('history-civilizations','History & Civilizations','humanities'),
('philosophy-ethics','Philosophy & Ethics','humanities'),
('languages-literature','Languages & Literature','humanities'),
('geography-environment','Geography & Environment','society-world'),
('economics-society','Economics & Society','society-world'),
('arts-culture','Arts & Culture','society-world'),
('health-life-sciences','Health & Life Sciences','science-technology'),
('research-discovery','Research & Discovery','learning-research'),
('learning-education','Learning & Education','learning-research')
on conflict (id) do update set name=excluded.name, group_name=excluded.group_name;

-- Enable RLS on every application table.
alter table public.domains enable row level security;
alter table public.topics enable row level security;
alter table public.user_roles enable row level security;
alter table public.sources enable row level security;
alter table public.documents enable row level security;
alter table public.ingestion_jobs enable row level security;
alter table public.knowledge_records enable row level security;
alter table public.record_topics enable row level security;
alter table public.record_reviews enable row level security;

-- Published, human-verified knowledge is readable without login.
drop policy if exists "Public can read published verified records" on public.knowledge_records;
create policy "Public can read published verified records" on public.knowledge_records
for select using (publication_status='published' and review_status='verified');

-- Taxonomy is public read-only; all changes are restricted to staff.
drop policy if exists "Public can read domains" on public.domains;
create policy "Public can read domains" on public.domains for select using (true);
drop policy if exists "Public can read topics" on public.topics;
create policy "Public can read topics" on public.topics for select using (true);

-- Staff access. The first admin is bootstrapped manually after creating an Auth user.
do $$
declare t text;
begin
  foreach t in array array['domains','topics','sources','documents','ingestion_jobs','knowledge_records','record_topics','record_reviews'] loop
    execute format('drop policy if exists %I on public.%I', 'Staff manage '||t, t);
    execute format('create policy %I on public.%I for all to authenticated using (public.has_platform_role(array[''admin'',''editor'',''reviewer''])) with check (public.has_platform_role(array[''admin'',''editor'',''reviewer'']))', 'Staff manage '||t, t);
  end loop;
end $$;

drop policy if exists "Users can read own role" on public.user_roles;
create policy "Users can read own role" on public.user_roles for select to authenticated using (user_id=(select auth.uid()) or public.has_platform_role(array['admin']));

commit;
