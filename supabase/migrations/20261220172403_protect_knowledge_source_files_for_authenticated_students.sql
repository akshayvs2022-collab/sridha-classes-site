-- Restore the production migration file for the already-applied
-- authenticated read policy on the private knowledge-source storage bucket.
-- This migration is recorded as applied in production; do not replay it there.

CREATE POLICY "Authenticated students can read knowledge source files"
ON storage.objects
FOR SELECT
TO authenticated
USING (bucket_id = 'knowledge-source-files');
