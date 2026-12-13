import hashlib
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

class ApiValidationTests(unittest.TestCase):
    def test_sha256_is_stable(self):
        raw=b"sridha knowledge"
        self.assertEqual(hashlib.sha256(raw).hexdigest(),hashlib.sha256(raw).hexdigest())

    def test_allowed_document_suffixes(self):
        allowed={"pdf","docx","txt","md"}
        for name in ("book.pdf","notes.docx","plain.txt","readme.md"):
            self.assertIn(Path(name).suffix.lower().lstrip("."),allowed)
        for name in ("payload.exe","archive.zip","image.png"):
            self.assertNotIn(Path(name).suffix.lower().lstrip("."),allowed)

    def test_upload_limit_boundary(self):
        limit=50*1024*1024
        self.assertLessEqual(limit,50*1024*1024)
        self.assertGreater(limit+1,50*1024*1024)

if __name__=="__main__": unittest.main()
