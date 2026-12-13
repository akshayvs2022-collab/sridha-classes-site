import json,tempfile,unittest
from pathlib import Path
from knowledge.ingestion.pipeline import ingest_file,recommended_workers
class PipelineTests(unittest.TestCase):
 def test_text_ingestion_is_unreviewed_and_rights_unknown(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp); src=root/"sample.txt"; src.write_text("First paragraph.\\n\\nSecond paragraph.",encoding="utf-8")
   result=ingest_file(src,root/"out",workers=2)
   self.assertEqual(result["job"]["status"],"completed"); self.assertEqual(result["records"][0]["review_status"],"unreviewed"); self.assertEqual(result["records"][0]["rights"]["status"],"unknown")
   saved=json.loads(Path(result["job"]["output_file"]).read_text(encoding="utf-8")); self.assertEqual(saved["records"][0]["source"]["sha256"],result["job"]["source_sha256"])
 def test_worker_bounds(self):
  self.assertEqual(recommended_workers(8),8)
  with self.assertRaises(ValueError): recommended_workers(0)
  with self.assertRaises(ValueError): recommended_workers(65)
if __name__=="__main__": unittest.main()
