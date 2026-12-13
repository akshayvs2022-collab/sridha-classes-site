# SRIDHA CLASSES — Document Intelligence Engine v0.1

Local-first ingestion foundation for PDF, DOCX, TXT and Markdown. It creates reviewable draft records and never publishes content.

## Run

From repository root, install adapters:

    py -m pip install -r knowledge/ingestion/requirements.txt
    py -m knowledge.ingestion.cli "C:\\path\\to\\book.pdf" --output knowledge-output --workers 10

For scanned PDFs, install the Tesseract OCR application separately, ensure its executable is on PATH, then add --ocr. OCR is best-effort; unreadable pages remain visible in quality metadata.

TXT/MD use Python standard library. PDF uses PyMuPDF. DOCX uses python-docx. DOCX physical page numbers are not dependable, so its provenance is document-unit based; PDF provenance is page-based.

## Parallel processing

The bounded worker pool accepts 1–64 workers. Automatic default uses CPU count, capped at 10. Work is queued per extracted page/unit, so a 500-page PDF does not require 500 workers. Extraction opens the document once and parallelizes normalization; this release does not claim linear speedup.

## Trust and output

Each run writes one job-id draft JSON containing source SHA-256, job state, extracted units, warnings and coverage counts. Every record starts unreviewed, rights unknown and domain unclassified. No automatic verification, copyright clearance or publication occurs. Human review is mandatory.

## Limitations

No hosted API, database, login, admin panel, cloud queue or remote worker fleet yet. OCR requires Tesseract plus optional Python adapters. Language detection, semantic deduplication, table/figure extraction, footnotes and reference parsing are future work. This is a local engine foundation, not a production deployment.

## Tests

Run from repository root: py -m unittest discover -s knowledge/ingestion/tests -v
