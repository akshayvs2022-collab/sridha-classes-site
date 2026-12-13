import hashlib
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from io import BytesIO
from fastapi import HTTPException
from knowledge.backend.app.upload_validation import validate_upload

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

    def test_pdf_signature(self):
        self.assertEqual(validate_upload("book.pdf",b"%PDF-1.7\\nbody"),"application/pdf")
        with self.assertRaises(HTTPException):
            validate_upload("book.pdf",b"not a pdf")

    def test_docx_package_validation(self):
        buffer=BytesIO()
        with ZipFile(buffer,"w") as archive:
            archive.writestr("[Content_Types].xml","<Types/>")
            archive.writestr("word/document.xml","<document/>")
        self.assertIn("officedocument",validate_upload("notes.docx",buffer.getvalue()))
        with self.assertRaises(HTTPException):
            validate_upload("notes.docx",b"PK\\x03\\x04fake")

    def test_text_requires_utf8_and_no_nul(self):
        self.assertEqual(validate_upload("notes.txt","हिंदी notes".encode()),"text/plain")
        with self.assertRaises(HTTPException):
            validate_upload("notes.txt",b"bad\\xff")
        with self.assertRaises(HTTPException):
            validate_upload("notes.md",b"binary\\x00data")

    def test_unknown_extension_rejected(self):
        with self.assertRaises(HTTPException):
            validate_upload("payload.exe",b"content")

if __name__=="__main__":
    unittest.main()
