-- Reliability v2: bound InfoManager attempts and update source schedules
-- only for mobilization jobs that become terminal during this recovery call.
begin;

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
   and t.attempt_count<t.max_attempts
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
 update public.info_tasks
 set status='processing',started_at=now(),attempt_count=attempt_count+1
 where id=picked.id;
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

revoke all on function public.claim_next_info_task(text) from public,anon,authenticated;
grant execute on function public.claim_next_info_task(text) to service_role;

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
    and j.started_at is null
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

  -- Only terminal failures created in this invocation affect source scheduling.
  with terminal_sources as (
    select distinct source_id
    from public.mobilization_jobs
    where status='failed'
      and completed_at >= now() - interval '1 second'
      and error_detail @> '[{"type":"worker_lease_expired"}]'::jsonb
  )
  update public.source_catalog s
  set next_run_at=now()+make_interval(mins=>s.collection_interval_minutes)
  where s.id in (select source_id from terminal_sources);

  with changed as (
    update public.info_tasks
    set status=case when attempt_count < max_attempts then 'queued' else 'failed' end,
        attempt_count=attempt_count+1,
        completed_at=case when attempt_count < max_attempts then null else now() end,
        notes=coalesce(notes || E'\\n','') || 'Worker lease expired; recovery handler reclaimed this task.',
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
