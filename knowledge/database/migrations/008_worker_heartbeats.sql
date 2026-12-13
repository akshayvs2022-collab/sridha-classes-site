begin;

create table if not exists public.worker_heartbeats (
  worker_id text primary key check (char_length(worker_id) between 12 and 100),
  worker_type text not null check (worker_type in ('document_ingestion','mobilization','infomanager')),
  team_name text,
  status text not null check (status in ('starting','idle','busy','stopping','stopped','error')),
  current_task_id text,
  current_job_id text,
  process_started_at timestamptz not null default now(),
  last_seen_at timestamptz not null default now(),
  details jsonb not null default '{}'::jsonb,
  check (team_name is null or team_name in ('deduplication','classification','metadata','rights_provenance','quality_review','database_structuring'))
);
create index if not exists worker_heartbeats_seen_idx on public.worker_heartbeats(last_seen_at desc);
create index if not exists worker_heartbeats_type_status_idx on public.worker_heartbeats(worker_type,status,last_seen_at desc);
alter table public.worker_heartbeats enable row level security;
revoke all on public.worker_heartbeats from public,anon,authenticated;
grant select,insert,update on public.worker_heartbeats to service_role;

create or replace function public.prune_worker_heartbeats(retention interval default interval '30 days')
returns integer language plpgsql security definer set search_path = ''
as $func$
declare removed integer;
begin
  delete from public.worker_heartbeats
  where last_seen_at < now() - greatest(retention, interval '1 day');
  get diagnostics removed = row_count;
  return removed;
end;
$func$;
revoke all on function public.prune_worker_heartbeats(interval) from public,anon,authenticated;
grant execute on function public.prune_worker_heartbeats(interval) to service_role;

commit;
