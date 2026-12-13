# Knowledge mobilization department

The mobilization department is a separate service from the document-ingestion worker manager and the InfoManager department.

## Current connector scope

The first worker supports metadata discovery from explicitly registered, enabled HTTPS sources using:
- RSS and Atom feeds
- XML sitemaps
- JSON APIs with an items, results, or data array

It does not crawl the whole internet, bypass logins/paywalls/robots controls, or download arbitrary full-text pages. Full text remains out of scope unless a source connector is specifically authorized and implemented.

## Source registration

A source must be inserted into public.source_catalog by an administrator and deliberately enabled. Example (replace values with a real source you are authorized to use):

    insert into public.source_catalog
      (name,source_kind,base_url,allowed_host,collection_method,rights_policy,enabled,collection_interval_minutes)
    values
      ('Approved public feed','rss_feed','https://example.org/feed.xml','example.org','rss','metadata_only',true,1440);

The source URL must be HTTPS and its hostname must exactly match allowed_host. The worker rejects private/non-public DNS results, cross-host URLs and redirects. Each discovered item URL is also constrained to the approved host. Sources should be configured only after checking their terms, robots policy, license and rate limits.

## Processing flow

1. The mobilization manager starts a bounded pool of mobilization workers.
2. Workers enqueue due enabled sources and atomically claim distinct jobs.
3. Workers parse source metadata and write harvested_items.
4. A database trigger creates one InfoManager job and six specialist tasks for every new harvested item.
5. No item is published by the mobilization service. Rights remain unknown unless a trusted source connector explicitly supplies reliable rights metadata; the current generic connector deliberately does not infer permission.

## Configuration

- MOBILIZATION_POOL_SIZE: default 4, maximum 64.
- MOBILIZATION_POLL_SECONDS: default 10.
- Each source has rate_limit_seconds and collection_interval_minutes.

Deploy the separate background service using mobilization-render.yaml. Apply database migrations 001 through 006 first and configure Supabase secrets only in the hosting provider.

## Limitations

- This is a controlled source connector framework, not universal web crawling.
- JSON API schemas vary; the generic adapter supports only the documented common envelope.
- Nested sitemap indexes are surfaced as metadata entries; recursive sitemap traversal is not yet implemented.
- The InfoManager queue and team assignments exist in the database, but the six processing teams still need their own runtime.
- GitHub CI tests parsers and basic URL policy. It does not validate live DNS, real provider behavior, Supabase SQL execution, or end-to-end database insertion.
