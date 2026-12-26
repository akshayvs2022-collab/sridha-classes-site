begin;
grant select, insert, delete on table public.sources to service_role;
grant select, insert, update, delete on table public.documents to service_role;
grant select, insert, update, delete on table public.ingestion_jobs to service_role;
grant select, insert, update on table public.knowledge_records to service_role;
grant select on table public.domains to service_role;
commit;
