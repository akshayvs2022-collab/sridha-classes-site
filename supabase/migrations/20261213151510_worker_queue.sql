begin;
insert into public.domains(id,name,group_name,description)
values ('unclassified','Unclassified','system','Temporary classification for newly ingested records pending editorial review.')
on conflict (id) do nothing;

create or replace function public.claim_next_ingestion_job()
returns table(job_id uuid,document_id uuid,storage_key text,original_filename text,source_id uuid,sha256 text)
language plpgsql
security definer
set search_path = ''
as $$
declare picked public.ingestion_jobs%rowtype;
begin
 select * into picked from public.ingestion_jobs
 where status='queued'
 order by created_at
 for update skip locked
 limit 1;
 if not found then return; end if;
 update public.ingestion_jobs set status='processing',started_at=now()
 where id=picked.id;
 update public.documents set processing_status='processing'
 where id=picked.document_id;
 return query
 select picked.id,d.id,d.storage_key,d.original_filename,s.id,s.sha256
 from public.documents d
 left join public.sources s on s.id=d.source_id
 where d.id=picked.document_id;
end;
$$;
revoke all on function public.claim_next_ingestion_job() from public,anon,authenticated;
grant execute on function public.claim_next_ingestion_job() to service_role;
commit;
