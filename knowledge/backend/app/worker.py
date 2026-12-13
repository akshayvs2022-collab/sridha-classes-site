"""Queue worker. Run as a trusted service with service-role credentials only."""
import argparse,json,tempfile,time
from datetime import datetime,timezone
from pathlib import Path
from .security import admin_client
from .config import settings
from knowledge.ingestion.extractors import extract
from knowledge.ingestion.pipeline import clean

def process_one(client,ocr=False):
    claimed=client.rpc("claim_next_ingestion_job",{}).execute().data or []
    if not claimed: return False
    job=claimed[0]
    job_id=str(job["job_id"]); document_id=str(job["document_id"])
    try:
        if not job.get("storage_key"): raise RuntimeError("Document has no private storage key")
        raw=client.storage.from_(settings.knowledge_storage_bucket).download(job["storage_key"])
        suffix=Path(job.get("original_filename") or "source.txt").suffix.lower()
        with tempfile.TemporaryDirectory(prefix="sridha-worker-") as tmp:
            source=Path(tmp)/("source"+suffix); source.write_bytes(raw)
            units=extract(source,ocr=ocr)
        records=[]
        for number,text,method,warnings in units:
            body=clean(text)
            if not body: continue
            rid="doc-"+document_id.replace("-","")+"-"+("p" if suffix==".pdf" else "u")+str(number)
            records.append({"id":rid,"title":f"{Path(job.get('original_filename') or 'Document').stem} — {'Page' if suffix=='.pdf' else 'Unit'} {number}","summary":"","domain_id":"unclassified","content_type":"document_extract","language":"und","content":body,"source_id":job.get("source_id"),"document_id":document_id,"page_or_section":f"Page {number}" if suffix==".pdf" else f"Document unit {number}","page_number":number if suffix==".pdf" else None,"review_status":"unreviewed","publication_status":"draft","tags":[],"record_version":1})
        if records:
            for start in range(0,len(records),100):
                client.table("knowledge_records").upsert(records[start:start+100],on_conflict="id").execute()
        warning_units=[{"unit":i+1,"warnings":w} for i,(_,_,_,w) in enumerate(units) if w]
        report={"units_detected":len(units),"records_created":len(records),"empty_units":len(units)-len(records),"coverage_ratio":round(len(records)/len(units),4) if units else 0,"warnings":warning_units}
        status="completed_with_warnings" if warning_units else "completed"
        client.table("ingestion_jobs").update({"status":status,"units_total":len(units),"units_extracted":len(records),"quality_report":report,"completed_at":datetime.now(timezone.utc).isoformat()}).eq("id",job_id).execute()
        client.table("documents").update({"processing_status":status}).eq("id",document_id).execute()
    except Exception as exc:
        detail=[{"type":type(exc).__name__,"message":str(exc)[:1000]}]
        client.table("ingestion_jobs").update({"status":"failed","error_detail":detail,"completed_at":datetime.now(timezone.utc).isoformat()}).eq("id",job_id).execute()
        client.table("documents").update({"processing_status":"failed"}).eq("id",document_id).execute()
    return True

def main():
    parser=argparse.ArgumentParser(description="SRIDHA CLASSES ingestion queue worker")
    parser.add_argument("--poll-seconds",type=float,default=5)
    parser.add_argument("--once",action="store_true")
    parser.add_argument("--ocr",action="store_true")
    args=parser.parse_args(); client=admin_client()
    while True:
        worked=process_one(client,args.ocr)
        if args.once: break
        if not worked: time.sleep(max(1,args.poll_seconds))

if __name__=="__main__": main()
