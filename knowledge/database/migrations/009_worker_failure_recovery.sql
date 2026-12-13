begin;

alter table public.info_tasks
  add column if not exists attempt_count integer not null default 0 check (attempt_count >= 0),
  add column if not exists max_attempts integer not null default 3 check (max_attempts between 1 and 10);

create index if not exists ingestion_jobs_processing_started_idx
  on public.ingestion_jobs(status,started_at);
create index if not exists mobilization_jobs_processing_started_idx
  on public.mobilization_jobs(status,started_at);
create index if not exists info_tasks_processing_started_idx
  on public.info_tasks(status,started_at);

create or replace function public.recover_stale_worker_jobs(stale_after interval default interval '15 minutes')
returns jsonb
language plpgsql
security definer
set search_path = ''
as $func$
declare
  docs_requeued integer := 0;
  docs_failed integer := 0;
  mobilization_requeued integer := 0;
  mobilization_failed integer := 0;
  info_requeued integer := 0;
  info_failed integer := 0;
  stale_cutoff timestamptz;
begin
  stale_cutoff := now() - greatest(stale_after, interval '2 minutes');

  with changed as (
    update public.ingestion_jobs
    set status=case when attempt_count < max_attempts then 'queued' else 'failed' end,
        next_attempt_at=case when attempt_count < max_attempts then now() else null end,
        completed_at=case when attempt_count < max_attempts then null else now() end,
        error_detail=coalesce(error_detail,'[]'::jsonb) || jsonb_build_array(jsonb_build_object(
          'type','worker_lease_expired','message','Worker stopped before completing this job; recovery handler reclaimed it.',
          'recovered_at',now())),
        started_at=null
    where status='processing' and started_at < stale_cutoff
    returning document_id,status
  )
  select count(*) filter(where status='queued'),count(*) filter(where status='failed')
  into docs_requeued,docs_failed from changed;

  update public.documents d
  set processing_status=j.status
  from public.ingestion_jobs j
  where j.document_id=d.id and j.status in ('queued','failed')
    and j.started_at is null and j.completed_at is not null
    and j.error_detail @> '[{"type":"worker_lease_expired"}]'::jsonb;

  with changed as (
    update public.mobilization_jobs
    set status=case when attempt_count < max_attempts then 'queued' else 'failed' end,
        next_attempt_at=case when attempt_count < max_attempts then now() else null end,
        completed_at=case when attempt_count < max_attempts then null else now() end,
        assigned_worker=null,
        error_detail=coalesce(error_detail,'[]'::jsonb) || jsonb_build_array(jsonb_build_object(
          'type','worker_lease_expired','message','Mobilization worker stopped before completing this job.',
          'recovered_at',now())),
        started_at=null
    where status='processing' and started_at < stale_cutoff
    returning source_id,status
  )
  select count(*) filter(where status='queued'),count(*) filter(where status='failed')
  into mobilization_requeued,mobilization_failed from changed;

  update public.source_catalog s
  set next_run_at=now()+make_interval(mins=>s.collection_interval_minutes)
  where exists (
    select 1 from public.mobilization_jobs j
    where j.source_id=s.id and j.status='failed'
      and j.error_detail @> '[{"type":"worker_lease_expired"}]'::jsonb
  );

  with changed as (
    update public.info_tasks
    set status=case when attempt_count < max_attempts then 'queued' else 'failed' end,
        attempt_count=attempt_count+1,
        completed_at=case when attempt_count < max_attempts then null else now() end,
        notes=coalesce(notes || E'\n','') || 'Worker lease expired; recovery handler reclaimed this task.',
        started_at=null
    where status='processing' and started_at < stale_cutoff
    returning info_job_id,status
  )
  select count(*) filter(where status='queued'),count(*) filter(where status='failed')
  into info_requeued,info_failed from changed;

  update public.info_jobs j
  set status=case
      when exists(select 1 from public.info_tasks t where t.info_job_id=j.id and t.status='queued') then 'queued'
      when exists(select 1 from public.info_tasks t where t.info_job_id=j.id and t.status='failed') then 'needs_human_review'
      else j.status end,
      completed_at=case
      when exists(select 1 from public.info_tasks t where t.info_job_id=j.id and t.status in ('queued','processing')) then null
      else now() end
  where j.status='processing'
    and exists(select 1 from public.info_tasks t where t.info_job_id=j.id and t.notes like '%Worker lease expired%');

  update public.worker_heartbeats
  set status='error',
      details=coalesce(details,'{}'::jsonb) || jsonb_build_object('health_note','Heartbeat expired; process may have crashed.'),
      current_task_id=null,current_job_id=null
  where status in ('starting','idle','busy')
    and last_seen_at < stale_cutoff;

  return jsonb_build_object(
    'stale_after_seconds',extract(epoch from greatest(stale_after,interval '2 minutes')),
    'documents',jsonb_build_object('requeued',docs_requeued,'failed',docs_failed),
    'mobilization',jsonb_build_object('requeued',mobilization_requeued,'failed',mobilization_failed),
    'infomanager',jsonb_build_object('requeued',info_requeued,'failed',info_failed),
    'recovered_at',now()
  );
end;
$func$;

revoke all on function public.recover_stale_worker_jobs(interval) from public,anon,authenticated;
grant execute on function public.recover_stale_worker_jobs(interval) to service_role;

commit;
