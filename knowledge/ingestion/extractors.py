from pathlib import Path
class ExtractionError(RuntimeError): pass

def extract_pdf(path:Path,ocr=False):
    try: import fitz
    except ImportError as e: raise ExtractionError("PDF support missing. Install knowledge/ingestion/requirements.txt") from e
    out=[]
    with fitz.open(path) as doc:
        for i,page in enumerate(doc,1):
            text=page.get_text("text").strip(); method="pymupdf"; warnings=[]
            if not text and ocr:
                try:
                    import io,pytesseract
                    from PIL import Image
                    pix=page.get_pixmap(matrix=fitz.Matrix(2,2),alpha=False)
                    text=pytesseract.image_to_string(Image.open(io.BytesIO(pix.tobytes("png")))).strip(); method="tesseract_ocr"
                except ImportError: warnings.append("OCR adapters missing; page left empty")
                except Exception as e: warnings.append("OCR failed: "+str(e))
            if not text: warnings.append("No text extracted; page may be scanned or blank")
            out.append((i,text,method,warnings))
    return out

def extract_docx(path:Path):
    try: from docx import Document
    except ImportError as e: raise ExtractionError("DOCX support missing. Install knowledge/ingestion/requirements.txt") from e
    text="\n\n".join(p.text.strip() for p in Document(path).paragraphs if p.text.strip())
    return [(1,text,"python_docx_paragraphs",["DOCX physical page mapping is unreliable; this is a document unit."])]

def extract_txt(path:Path):
    raw=path.read_bytes()
    for enc in ("utf-8-sig","utf-8","cp1252"):
        try: return [(1,raw.decode(enc).strip(),"text_"+enc,[])]
        except UnicodeDecodeError: pass
    raise ExtractionError("Could not identify text encoding")

def extract(path:Path,ocr=False):
    s=path.suffix.lower()
    if s==".pdf": return extract_pdf(path,ocr)
    if s==".docx": return extract_docx(path)
    if s in (".txt",".md"): return extract_txt(path)
    raise ExtractionError("Unsupported format: "+s+" (PDF, DOCX, TXT, MD supported)")
