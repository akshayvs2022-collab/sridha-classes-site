# InfoManager department

InfoManager is a separate service from the mobilization manager and document-ingestion manager. It owns six specialist teams and processes each harvested item through an ordered quality pipeline.

## Specialist teams

1. **Deduplication** — compare canonical URLs and content hashes against existing harvested items.
2. **Classification** — propose one of the existing 12 knowledge domains using transparent keyword rules. Low-confidence results default to human review.
3. **Metadata** — normalize title, create a short description-based summary and detect a basic language hint.
4. **Rights & provenance** — preserve source URL, supplied rights and license. Unknown rights never become permission.
5. **Quality review** — check title, source URL, rights status and duplicate status. Issues route the item to human review.
6. **Database structuring** — create a draft knowledge record only after prerequisites finish. It does not verify or publish records.

The database claim function enforces dependencies: the first four teams may work independently; quality review waits for those four; database structuring waits for quality review. Workers claim tasks with PostgreSQL row locking so concurrent processes do not take the same task.

## Runtime

The InfoManager manager supervises one worker per team by default (six processes total). Configure:
- INFOMANAGER_WORKERS_PER_TEAM: default 1, maximum 8.
- INFOMANAGER_POLL_SECONDS: default 5.
- Restart policy: capped exponential delay, up to 10 restarts in 5 minutes per worker slot.

Deploy with `infomanager-render.yaml` after applying database migrations 001 through 006 and configuring Supabase secrets in the hosting dashboard. The InfoManager service uses the Supabase service-role key and must never be exposed to browsers.

## Important limits

- Classification is deterministic keyword-based, not an AI fact-checker.
- Summary generation uses the supplied title/description; it does not add outside facts.
- Rights status is preserved, not inferred. Unknown or restricted rights are not treated as permission to store full text.
- The database structuring team creates only `unreviewed` / `draft` records.
- Human reviewers remain responsible for verification and publication.
- These processors and tests are repository code; no live database execution or deployment has been performed yet.

## Classification upgrade (v2)

The classifier now has English and Hindi subject terms across the 12 published taxonomy domains. It returns per-domain evidence scores, confidence, top alternatives and a human-review flag. It only assigns a domain when one category has a clear evidence lead; ambiguous or unsupported text is routed to the `unclassified` holding domain and human review.

This is a transparent bilingual keyword-evidence classifier, **not** an embedding model, multilingual language model, or factual verification system. It is intentionally conservative. Semantic embeddings and multilingual model support remain a later, separately validated upgrade.
