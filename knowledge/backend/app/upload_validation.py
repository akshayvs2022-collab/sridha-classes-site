"""Strict content validation for supported knowledge-source uploads."""
from io import BytesIO
from pathlib import Path
from zipfile import BadZipFile, ZipFile
from fastapi import HTTPException

ALLOWED_TYPES={
    "pdf":"application/pdf",
    "docx":"application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "txt":"text/plain",
    "md":"text/markdown",
}

def validate_upload(filename:str,raw:bytes)->str:
    suffix=Path(filename or "").suffix.lower().lstrip(".")
    if suffix not in ALLOWED_TYPES:
        raise HTTPException(status_code=415,detail="Only PDF, DOCX, TXT and MD are accepted")
    if not raw:
        raise HTTPException(status_code=400,detail="Empty file")
    if suffix=="pdf":
        if b"%PDF-" not in raw[:1024]:
            raise HTTPException(status_code=415,detail="File content is not a valid PDF")
    elif suffix=="docx":
        try:
            with ZipFile(BytesIO(raw)) as archive:
                names=set(archive.namelist())
                if "[Content_Types].xml" not in names or "word/document.xml" not in names:
                    raise ValueError("Missing DOCX package parts")
        except (BadZipFile,ValueError):
            raise HTTPException(status_code=415,detail="File content is not a valid DOCX")
    else:
        if b"\x00" in raw:
            raise HTTPException(status_code=415,detail="Text files must not contain binary data")
        try:
            raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            raise HTTPException(status_code=415,detail="Text files must use UTF-8 encoding")
    return ALLOWED_TYPES[suffix]
