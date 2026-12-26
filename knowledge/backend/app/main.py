from contextlib import asynccontextmanager\nimport asyncio\nfrom fastapi import FastAPI,Depends,HTTPException,UploadFile,File,Query
from fastapi.middleware.cors import CORSMiddleware
from uuid import uuid4
from pathlib import Path
import hashlib
from .config import settings
from .security import require_staff,admin_client,public_client
from .review import router as review_router
from .publish import router as publish_router
from .jobs import router as jobs_router
from .health import router as health_router
from .observability import router as observability_router
from .grafana_admin import router as grafana_admin_router\nfrom .ingestion import run_ingestion_worker

@asynccontextmanager\nasync def lifespan(app: FastAPI):\n    worker_task = asyncio.create_task(run_ingestion_worker())\n    try:\n        yield\n    finally:\n        worker_task.cancel()\n        try:\n            await worker_task\n        except asyncio.CancelledError:\n            pass\n\napp=FastAPI(title="SRIDHA CLASSES Knowledge API",version="0.1.2",lifespan=lifespan)
origins=[x.strip() for x in settings.cors_origins.split(",") if x.strip()]
app.add_middleware(CORSMiddleware,allow_origins=origins,allow_credentials=True,allow_methods=["GET","POST"],allow_headers=["Authorization","Content-Type"])

from .upload_validation import validate_upload

@app.get("/api/v1/admin/me")
def admin_identity(staff=Depends(require_staff)):
    return {"user_id":staff["id"],"role":staff["role"]}

@app.get("/health")
def health():
    return {"status":"ok","service":"sridha-knowledge-api","version":"0.1.2"}

@app.get("/api/v1/domains")
def domains():
    try:
        return {"items":public_client().table("domains").select("id,name,group_name").order("name").execute().data}
    except Exception:
        raise HTTPException(status_code=503,detail="Database unavailable or migrations not applied")

@app.get("/api/v1/search")
def search(q:str=Query(min_length=1,max_length=200),limit:int=20,offset:int=0):
    if limit<1 or limit>50 or offset<0:
        raise HTTPException(status_code=422,detail="Invalid pagination")
    try:
        items=public_client().rpc("search_published_knowledge",{"search_text":q,"result_limit":limit,"result_offset":offset}).execute().data or []
        return {"query":q,"items":items,"limit":limit,"offset":offset}
    except Exception:
        raise HTTPException(status_code=503,detail="Search unavailable; apply migrations first")

@app.post("/api/v1/admin/documents",status_code=201)
async def upload_document(file:UploadFile=File(...),staff=Depends(require_staff)):
    raw=await file.read(settings.max_upload_mb*1024*1024+1)
    if len(raw)>settings.max_upload_mb*1024*1024:
        raise HTTPException(status_code=413,detail="File exceeds upload limit")
    mime_type=validate_upload(file.filename or "",raw)
    suffix=Path(file.filename or "").suffix.lower().lstrip(".")
    digest=hashlib.sha256(raw).hexdigest()
    client=admin_client()
    existing=client.table("documents").select("id,processing_status").eq("sha256",digest).maybe_single().execute().data
    if existing:
        return {"document_id":existing["id"],"duplicate":True,"status":existing["processing_status"]}

    key=f"{staff['id']}/{uuid4()}.{suffix}"
    source_id=doc_id=job_id=None
    storage_uploaded=False
    try:
        client.storage.from_(settings.knowledge_storage_bucket).upload(
            key,raw,file_options={"content-type":mime_type,"upsert":"false"}
        )
        storage_uploaded=True
        source=client.table("sources").insert({
            "source_type":"user_submitted","title":file.filename or key,
            "rights_status":"unknown","sha256":digest,"created_by":staff["id"]
        }).execute().data[0]
        source_id=source["id"]
        doc=client.table("documents").insert({
            "source_id":source_id,"original_filename":file.filename or key,
            "storage_key":key,"mime_type":mime_type,"file_size_bytes":len(raw),
            "sha256":digest,"processing_status":"queued","created_by":staff["id"]
        }).execute().data[0]
        doc_id=doc["id"]
        job=client.table("ingestion_jobs").insert({
            "document_id":doc_id,"status":"queued","created_by":staff["id"]
        }).execute().data[0]
        job_id=job["id"]
        return {"document_id":doc_id,"job_id":job_id,"duplicate":False,"status":"queued"}
    except Exception:
        for table,row_id in (("ingestion_jobs",job_id),("documents",doc_id),("sources",source_id)):
            if row_id:
                try:
                    client.table(table).delete().eq("id",row_id).execute()
                except Exception:
                    pass
        if storage_uploaded:
            try:
                client.storage.from_(settings.knowledge_storage_bucket).remove([key])
            except Exception:
                pass
        raise HTTPException(status_code=503,detail="Upload registration failed. Check migrations and private bucket.")

app.include_router(review_router)
app.include_router(publish_router)
app.include_router(jobs_router)
app.include_router(health_router)
app.include_router(observability_router)
app.include_router(grafana_admin_router)
