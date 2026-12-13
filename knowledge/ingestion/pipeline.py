from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
from pathlib import Path
import json,os,re
from .models import IngestionJob,sha256_file
from .extractors import extract

def recommended_workers(requested=None):
    n=requested if requested is not None else min(10,max(2,os.cpu_count() or 2))
    if n<1 or n>64: raise ValueError("workers must be between 1 and 64")
    return n

def clean(text):
    text=text.replace("\x00"," ")
    text=re.sub(r"[ \t]+"," ",text)
    text=re.sub(r"\n{3,}","\n\n",text)
    return text.strip()

def ingest_file(source,output_dir,workers=None,ocr=False):
    path=Path(source).expanduser().resolve(); out=Path(output_dir).expanduser().resolve()
    if not path.is_file(): raise FileNotFoundError(path)
    out.mkdir(parents=True,exist_ok=True)
    job=IngestionJob(source_file=path.name,source_sha256=sha256_file(path),status="processing")
    try:
        raw=extract(path,ocr); job.units_total=len(raw); count=recommended_workers(workers)
        def convert(item):
            number,text,method,warnings=item
            return {"unit_type":"page" if path.suffix.lower()==".pdf" else "document_unit","unit_number":number,"content":clean(text),"extraction_method":method,"warnings":warnings}
        with ThreadPoolExecutor(max_workers=count,thread_name_prefix="sridha-ingest") as pool:
            units=list(pool.map(convert,raw))
        records=[]
        for u in units:
            if not u["content"]: continue
            records.append({"id":f"draft-{job.job_id[:8]}-{u['unit_type']}-{u['unit_number']}","title":f"{path.stem} — {u['unit_type']} {u['unit_number']}","summary":"","domain_id":"unclassified","topic_ids":[],"content_type":"document_extract","language":"und","authors":[],"source":{"type":"user_submitted","title":path.name,"sha256":job.source_sha256,"unit_type":u["unit_type"],"unit_number":u["unit_number"],"extraction_method":u["extraction_method"]},"rights":{"status":"unknown","licence":None},"review_status":"unreviewed","content":u["content"],"warnings":u["warnings"],"created_at":datetime.now(timezone.utc).isoformat(),"record_version":1})
        job.units_extracted=len(records); job.status="completed_with_warnings" if any(u["warnings"] for u in units) else "completed"
        target=out/(job.job_id+".draft.json"); job.output_file=str(target)
        payload={"schema_version":"1.0","job":job.to_dict(),"records":records,"quality":{"units_detected":len(units),"units_with_text":len(records),"empty_units":len(units)-len(records),"coverage_ratio":round(len(units)/job.units_total,4) if job.units_total else 0}}
        target.write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding="utf-8")
        return payload
    except Exception as e:
        job.status="failed"; job.errors.append({"type":type(e).__name__,"message":str(e)})
        (out/(job.job_id+".failed.json")).write_text(json.dumps(job.to_dict(),indent=2),encoding="utf-8")
        raise
