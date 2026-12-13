-- Separate knowledge collection from information curation.
-- Only approved/publicly accessible sources may be registered for automated collection.
begin;

create table if not exists public.source_catalog (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  source_kind text not null check (source_kind in ('official_portal','open_access_repository','academic_index','rss_feed','sitemap','open_api','public_archive','manual')),
  base_url text not null,
  allowed_host text not null,
  domain_id text references public.domains(id) on delete set null,
  collection_method text not null check (collection_method in ('rss','sitemap','api','manual','open_access_metadata')),
  rights_policy text not null default 'review_required' check (rights_policy in ('metadata_only','open_license_only','public_domain_only','review_required')),
  license_hint text,
  enabled boolean not null default false,
  rate_limit_seconds integer not null default 5 check (rate_limit_seconds between 1 and 3600),
  last_checked_at timestamptz,
  next_run_at timestamptz,
  collection_interval_minutes integer not null default 1440 check (collection_interval_minutes between 5 and 525600),
  created_by uuid references auth.users(id) on delete set null,
  created_at timestamptz not null default now(),
  unique(allowed_host,base_url)
);

create table if not exists public.mobilization_jobs (
  id uuid primary key default gen_random_uuid(),
  source_id uuid not null references public.source_catalog(id) on delete cascade,
  status text not null default 'queued' check (status in ('queued','processing','completed','completed_with_warnings','failed','cancelled')),
  assigned_worker text,
  items_discovered integer not null default 0 check (items_discovered >= 0),
  items_submitted integer not null default 0 check (items_submitted >= 0),
  attempt_count integer not null default 0 check (attempt_count >= 0),
  max_attempts integer not null default 3 check (max_attempts between 1 and 10),
  next_attempt_at timestamptz,
  error_detail jsonb not null default '[]'::jsonb,
  started_at timestamptz,
  completed_at timestamptz,
  created_at timestamptz not null default now()
);

create table if not exists public.harvested_items (
  id uuid primary key default gen_random_uuid(),
  source_id uuid not null references public.source_catalog(id) on delete restrict,
  mobilization_job_id uuid references public.mobilization_jobs(id) on delete set null,
  canonical_url text,
  external_id text,
  title text not null,
  description text,
  content_text text,
  metadata jsonb not null default '{}'::jsonb,
  content_sha256 text,
  detected_language text,
  rights_status text not null default 'unknown' check (rights_status in ('public_domain','open_license','permission_granted','all_rights_reserved','unknown')),
  license text,
  collection_mode text not null default 'metadata_only' check (collection_mode in ('metadata_only','full_text_authorized','user_provided')),
  status text not null default 'awaiting_info_manager' check (status in ('awaiting_info_manager','processing','accepted','needs_review','rejected','duplicate','failed')),
  created_at timestamptz not null default now(),
  unique(source_id,external_id)
);

create unique index if not exists harvested_items_source_hash_idx
  on public.harvested_items(source_id,content_sha256)
  where content_sha256 is not null;

create table if not exists public.info_jobs (
  id uuid primary key default gen_random_uuid(),
  harvested_item_id uuid not null references public.harvested_items(id) on delete cascade,
  status text not null default 'queued' check (status in ('queued','processing','completed','needs_human_review','rejected','failed')),
  assigned_team text,
  priority integer not null default 100,
  attempt_count integer not null default 0,
  error_detail jsonb not null default '[]'::jsonb,
  result_report jsonb not null default '{}'::jsonb,
  started_at timestamptz,
  completed_at timestamptz,
  created_at timestamptz not null default now(),
  unique(harvested_item_id)
);

create table if not exists public.info_tasks (
  id uuid primary key default gen_random_uuid(),
  info_job_id uuid not null references public.info_jobs(id) on delete cascade,
  team_name text not null check (team_name in ('deduplication','classification','metadata','rights_provenance','quality_review','database_structuring')),
  status text not null default 'queued' check (status in ('queued','processing','completed','needs_human_review','failed','skipped')),
  output jsonb not null default '{}'::jsonb,
  notes text,
  started_at timestamptz,
  completed_at timestamptz,
  created_at timestamptz not null default now(),
  unique(info_job_id,team_name)
);

create index if not exists mobilization_queue_idx on public.mobilization_jobs(status,next_attempt_at,created_at);
create index if not exists harvested_items_status_idx on public.harvested_items(status,created_at);
create index if not exists info_jobs_queue_idx on public.info_jobs(status,priority,created_at);
create index if not exists info_tasks_queue_idx on public.info_tasks(team_name,status,created_at);

create or replace function public.enqueue_infomanager_teams()
returns trigger language plpgsql security definer set search_path = ''
as $func$
declare new_job uuid;
begin
 insert into public.info_jobs(harvested_item_id,status)
 values (new.id,'queued')
 on conflict (harvested_item_id) do update set harvested_item_id=excluded.harvested_item_id
 returning id into new_job;

 insert into public.info_tasks(info_job_id,team_name) values
 (new_job,'deduplication'),
 (new_job,'classification'),
 (new_job,'metadata'),
 (new_job,'rights_provenance'),
 (new_job,'quality_review'),
 (new_job,'database_structuring')
 on conflict (info_job_id,team_name) do nothing;
 return new;
end;
$func$;

drop trigger if exists harvested_item_enqueue_infomanager on public.harvested_items;
create trigger harvested_item_enqueue_infomanager
after insert on public.harvested_items
for each row execute function public.enqueue_infomanager_teams();

alter table public.source_catalog enable row level security;
alter table public.mobilization_jobs enable row level security;
alter table public.harvested_items enable row level security;
alter table public.info_jobs enable row level security;
alter table public.info_tasks enable row level security;

-- These queues are backend-only. No anon/authenticated policies are granted.
create or replace function public.enqueue_due_mobilization_jobs()
returns integer language plpgsql security definer set search_path = ''
as $func$
declare inserted_count integer;
begin
 insert into public.mobilization_jobs(source_id,status)
 select s.id,'queued' from public.source_catalog s
 where s.enabled and (s.next_run_at is null or s.next_run_at<=now())
 and not exists (
   select 1 from public.mobilization_jobs j
   where j.source_id=s.id and j.status in ('queued','processing')
 );
 get diagnostics inserted_count = row_count;
 return inserted_count;
end;
$func$;

revoke all on function public.enqueue_due_mobilization_jobs() from public,anon,authenticated;
grant execute on function public.enqueue_due_mobilization_jobs() to service_role;

create or replace function public.claim_next_mobilization_job(worker_name text)
returns table(job_id uuid,source_id uuid,source_name text,base_url text,allowed_host text,collection_method text,rights_policy text,rate_limit_seconds integer,attempt_count integer,max_attempts integer)
language plpgsql security definer set search_path = ''
as $func$
declare picked public.mobilization_jobs%rowtype;
begin
 select j.* into picked from public.mobilization_jobs j
 join public.source_catalog s on s.id=j.source_id
 where j.status='queued' and s.enabled
   and (j.next_attempt_at is null or j.next_attempt_at<=now())
   and j.attempt_count<j.max_attempts
 order by j.created_at
 for update of j skip locked limit 1;
 if not found then return; end if;
 update public.mobilization_jobs set status='processing',assigned_worker=worker_name,
   attempt_count=attempt_count+1,started_at=now(),next_attempt_at=null where id=picked.id;
 return query
 select picked.id,s.id,s.name,s.base_url,s.allowed_host,s.collection_method,s.rights_policy,
        s.rate_limit_seconds,picked.attempt_count+1,picked.max_attempts
 from public.source_catalog s where s.id=picked.source_id;
end;
$func$;

create or replace function public.claim_next_info_task(p_team_name text)
returns table(task_id uuid,info_job_id uuid,harvested_item_id uuid,task_team text,title text,description text,content_text text,metadata jsonb,canonical_url text,rights_status text,license text,collection_mode text,content_sha256 text)
language plpgsql security definer set search_path = ''
as $func$
declare picked public.info_tasks%rowtype;
begin
 select t.* into picked
 from public.info_tasks t
 join public.info_jobs j on j.id=t.info_job_id
 where t.status='queued' and t.team_name=p_team_name
   and j.status not in ('rejected','failed','completed')
   and (
     (p_team_name in ('deduplication','classification','metadata','rights_provenance'))
     or (p_team_name='quality_review' and 4=(select count(*) from public.info_tasks pre
          where pre.info_job_id=t.info_job_id
            and pre.team_name in ('deduplication','classification','metadata','rights_provenance')
            and pre.status in ('completed','needs_human_review','failed','skipped')))
     or (p_team_name='database_structuring' and exists (
          select 1 from public.info_tasks q
          where q.info_job_id=t.info_job_id and q.team_name='quality_review'
            and q.status in ('completed','needs_human_review')))
   )
 order by j.priority,t.created_at
 for update of t skip locked limit 1;
 if not found then return; end if;
 update public.info_tasks set status='processing',started_at=now() where id=picked.id;
 update public.info_jobs set status='processing',assigned_team=p_team_name,
   attempt_count=attempt_count+1,started_at=coalesce(started_at,now()) where id=picked.info_job_id;
 return query
 select picked.id,j.id,h.id,picked.team_name,h.title,h.description,h.content_text,h.metadata,
        h.canonical_url,h.rights_status,h.license,h.collection_mode,h.content_sha256
 from public.info_jobs j
 join public.harvested_items h on h.id=j.harvested_item_id
 where j.id=picked.info_job_id;
end;
$func$;

revoke all on function public.claim_next_mobilization_job(text) from public,anon,authenticated;
revoke all on function public.claim_next_info_task(text) from public,anon,authenticated;
grant execute on function public.claim_next_mobilization_job(text) to service_role;
grant execute on function public.claim_next_info_task(text) to service_role;

commit;
