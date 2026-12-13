begin;
insert into storage.buckets(id,name,public,file_size_limit,allowed_mime_types)
values ('knowledge-source-files','knowledge-source-files',false,52428800,array['application/pdf','application/vnd.openxmlformats-officedocument.wordprocessingml.document','text/plain','text/markdown'])
on conflict (id) do update set public=false,file_size_limit=52428800,allowed_mime_types=excluded.allowed_mime_types;
drop policy if exists "Staff can read source files" on storage.objects;
create policy "Staff can read source files" on storage.objects for select to authenticated using (bucket_id='knowledge-source-files' and public.has_platform_role(array['admin','editor','reviewer']));
drop policy if exists "Editors can upload source files" on storage.objects;
create policy "Editors can upload source files" on storage.objects for insert to authenticated with check (bucket_id='knowledge-source-files' and public.has_platform_role(array['admin','editor']));
drop policy if exists "Editors can update source files" on storage.objects;
create policy "Editors can update source files" on storage.objects for update to authenticated using (bucket_id='knowledge-source-files' and public.has_platform_role(array['admin','editor'])) with check (bucket_id='knowledge-source-files' and public.has_platform_role(array['admin','editor']));
create or replace function public.search_published_knowledge(search_text text,result_limit integer default 20,result_offset integer default 0)
returns table(id text,title text,summary text,domain_id text,content_type text,language text,page_or_section text,created_at timestamptz,rank real)
language sql stable security invoker set search_path = '' as $$
 select k.id,k.title,k.summary,k.domain_id,k.content_type,k.language,k.page_or_section,k.created_at,
 ts_rank(k.search_vector,websearch_to_tsquery('simple',coalesce(search_text,''))) as rank
 from public.knowledge_records k
 where k.publication_status='published' and k.review_status='verified' and coalesce(search_text,'')<>'' and k.search_vector @@ websearch_to_tsquery('simple',search_text)
 order by rank desc,k.created_at desc limit least(greatest(coalesce(result_limit,20),1),50) offset greatest(coalesce(result_offset,0),0);
$$;
revoke all on function public.search_published_knowledge(text,integer,integer) from public;
grant execute on function public.search_published_knowledge(text,integer,integer) to anon,authenticated;
commit;
