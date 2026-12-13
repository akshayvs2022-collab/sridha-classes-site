-- SRIDHA CLASSES Admin Intelligence and immutable activity trail.
begin;

create table if not exists public.admin_activity_events (
  id bigint generated always as identity primary key,
  event_type text not null,
  entity_table text not null,
  entity_id text,
  actor_id uuid references auth.users(id) on delete set null,
  actor_kind text not null default 'system' check (actor_kind in ('admin','staff','worker','system')),
  summary text not null,
  details jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now()
);

create index if not exists admin_activity_created_idx
  on public.admin_activity_events(created_at desc);
create index if not exists admin_activity_entity_idx
  on public.admin_activity_events(entity_table,entity_id,created_at desc);

alter table public.admin_activity_events enable row level security;
drop policy if exists "Admins can read activity events" on public.admin_activity_events;
create policy "Admins can read activity events" on public.admin_activity_events
  for select to authenticated using (public.has_platform_role(array['admin']));

revoke all on public.admin_activity_events from anon,authenticated;
grant select on public.admin_activity_events to authenticated;
grant select,insert on public.admin_activity_events to service_role;
grant usage,select on sequence public.admin_activity_events_id_seq to service_role;

create or replace function public.log_admin_activity()
returns trigger
language plpgsql
security definer
set search_path = ''
as $func$
declare
  row_new jsonb;
  row_old jsonb;
  entity_key text;
  entity_title text;
  state_new text;
  state_old text;
  details_json jsonb;
  event_name text;
  actor uuid;
  actor_type text;
begin
  if TG_OP <> 'DELETE' then row_new := to_jsonb(NEW); end if;
  if TG_OP <> 'INSERT' then row_old := to_jsonb(OLD); end if;

  entity_key := coalesce(row_new->>'id',row_old->>'id',row_new->>'record_id',row_old->>'record_id');
  if TG_TABLE_NAME='knowledge_records' then entity_key:=coalesce(row_new->>'id',row_old->>'id'); end if;
  entity_title := left(coalesce(row_new->>'title',row_old->>'title',row_new->>'name',row_old->>'name',row_new->>'original_filename',row_old->>'original_filename',entity_key,'record'),240);
  state_new := coalesce(row_new->>'status',row_new->>'processing_status',row_new->>'review_status',row_new->>'publication_status');
  state_old := coalesce(row_old->>'status',row_old->>'processing_status',row_old->>'review_status',row_old->>'publication_status');

  event_name := lower(TG_OP);
  if TG_OP='UPDATE' and state_new is distinct from state_old then
    event_name := 'status_changed';
  end if;

  actor := auth.uid();
  actor_type := case
    when actor is not null and public.has_platform_role(array['admin']) then 'admin'
    when actor is not null then 'staff'
    else 'system'
  end;

  -- Deliberately allow-list operational metadata only. Never copy document bodies,
  -- access tokens, storage keys, raw headers, or arbitrary source metadata to the audit log.
  details_json := jsonb_strip_nulls(jsonb_build_object(
    'old_status',state_old,
    'new_status',state_new,
    'domain_id',coalesce(row_new->>'domain_id',row_old->>'domain_id'),
    'source_id',coalesce(row_new->>'source_id',row_old->>'source_id'),
    'document_id',coalesce(row_new->>'document_id',row_old->>'document_id'),
    'info_job_id',coalesce(row_new->>'info_job_id',row_old->>'info_job_id'),
    'team_name',coalesce(row_new->>'team_name',row_old->>'team_name'),
    'review_status',coalesce(row_new->>'review_status',row_old->>'review_status'),
    'decision',coalesce(row_new->>'decision',row_old->>'decision'),
    'publication_status',coalesce(row_new->>'publication_status',row_old->>'publication_status'),
    'rights_status',coalesce(row_new->>'rights_status',row_old->>'rights_status'),
    'source_type',coalesce(row_new->>'source_type',row_old->>'source_type'),
    'source_kind',coalesce(row_new->>'source_kind',row_old->>'source_kind'),
    'collection_method',coalesce(row_new->>'collection_method',row_old->>'collection_method'),
    'collection_mode',coalesce(row_new->>'collection_mode',row_old->>'collection_mode'),
    'original_filename',coalesce(row_new->>'original_filename',row_old->>'original_filename'),
    'title',entity_title
  ));

  insert into public.admin_activity_events(
    event_type,entity_table,entity_id,actor_id,actor_kind,summary,details
  ) values (
    TG_TABLE_NAME||'.'||event_name,
    TG_TABLE_NAME,
    entity_key,
    actor,
    actor_type,
    left(TG_TABLE_NAME||' '||event_name||': '||entity_title,500),
    details_json
  );

  if TG_OP='DELETE' then return OLD; end if;
  return NEW;
end;
$func$;

revoke all on function public.log_admin_activity() from public,anon,authenticated;
grant execute on function public.log_admin_activity() to service_role;

do $trigger$
declare t text;
begin
  foreach t in array array[
    'domains','topics','sources','source_catalog','documents','ingestion_jobs','knowledge_records',
    'record_topics','record_reviews','harvested_items','info_jobs','info_tasks','mobilization_jobs'
  ] loop
    execute format('drop trigger if exists admin_activity_audit on public.%I',t);
    execute format(
      'create trigger admin_activity_audit after insert or update or delete on public.%I for each row execute function public.log_admin_activity()',t
    );
  end loop;
end
$trigger$;

commit;
