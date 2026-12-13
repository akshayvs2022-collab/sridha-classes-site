begin;

alter table public.ingestion_jobs
  add column if not exists attempt_count integer not null default 0 check (attempt_count >= 0),
  add column if not exists max_attempts integer not null default 3 check (max_attempts between 1 and 10),
  add column if not exists next_attempt_at timestamptz;

create index if not exists ingestion_jobs_retry_idx
  on public.ingestion_jobs(status, next_attempt_at, created_at);

drop function if exists public.claim_next_ingestion_job();

create function public.claim_next_ingestion_job()
returns table(
  job_id uuid,
  document_id uuid,
  storage_key text,
  original_filename text,
  source_id uuid,
  sha256 text,
  attempt_count integer,
  max_attempts integer
)
language plpgsql
security definer
set search_path = ''
as $$
declare picked public.ingestion_jobs%rowtype;
begin
  select * into picked
  from public.ingestion_jobs
  where status='queued'
    and (next_attempt_at is null or next_attempt_at <= now())
    and attempt_count < max_attempts
  order by created_at
  for update skip locked
  limit 1;

  if not found then return; end if;

  update public.ingestion_jobs
    set status='processing',
        started_at=now(),
        attempt_count=attempt_count+1,
        next_attempt_at=null
    where id=picked.id;

  update public.documents
    set processing_status='processing'
    where id=picked.document_id;

  return query
  select picked.id,d.id,d.storage_key,d.original_filename,s.id,s.sha256,
         picked.attempt_count+1,picked.max_attempts
  from public.documents d
  left join public.sources s on s.id=d.source_id
  where d.id=picked.document_id;
end;
$$;

revoke all on function public.claim_next_ingestion_job() from public,anon,authenticated;
grant execute on function public.claim_next_ingestion_job() to service_role;

commit;
