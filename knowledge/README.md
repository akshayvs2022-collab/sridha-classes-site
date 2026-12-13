# SRIDHA CLASSES — Knowledge data foundation

This folder defines the first portable data contract and local ingestion foundation for the Knowledge House.

## Files
- data/domains.json: initial subject taxonomy and topic labels.
- data/knowledge.schema.json: JSON Schema for a source-traceable knowledge record.
- ingestion/: local document extraction engine for PDF, DOCX, TXT and Markdown. See ingestion/README.md.

## Record lifecycle
1. Ingest a source only when its origin and permitted use can be identified.
2. Extract text and metadata while retaining page/section provenance where the format supports it.
3. Normalize into draft records; assign a stable unique ID.
4. Review factual accuracy, attribution, rights and source quality.
5. Publish only after policy checks; keep unreviewed records visibly labelled.
6. Revise by creating an auditable version, not silently overwriting provenance.

## Trust rules
- A URL is not proof of accuracy. Record source type, publisher, author and accessed date.
- Unknown rights remain unknown; do not assume online material is free to republish.
- verified means a human review was recorded. It must never be assigned automatically by ingestion or an AI model.
- Preserve original language and distinguish quotations, summaries and generated explanations.
- Medical, legal, financial and safety-sensitive topics require domain-specific review before publication.
- Never store passwords, API keys, student private data or other secrets in these content records.

## Current limitation
The ingestion engine is a local first release, not a hosted production service. There is no running database, search index, login, admin panel, cloud queue or remote worker fleet yet. A production backend, access controls, storage, migrations, backups, monitoring and end-to-end validation are still required.
