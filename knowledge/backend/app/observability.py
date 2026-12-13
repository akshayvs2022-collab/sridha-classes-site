"""Admin-only operational intelligence: audit trail and current pipeline status."""
from fastapi import APIRouter, Depends, HTTPException, Query
from .security import require_staff, admin_client
from .worker_security import redact_url

router=APIRouter(prefix="/api/v1/admin/observability",tags=["admin-observability"])

def _admin(staff):
    if staff.get("role")!="admin":
        raise HTTPException(status_code=403,detail="Administrator role required")
    return staff

@router.get("/activity")
def activity(limit:int=Query(default=50,ge=1,le=200),before_id:int|None=None,staff=Depends(require_staff)):
    _admin(staff)
    query=admin_client().table("admin_activity_events").select(
        "id,event_type,entity_table,entity_id,actor_id,actor_kind,summary,details,created_at"
    ).order("id",desc=True).limit(limit)
    if before_id is not None:
        query=query.lt("id",before_id)
    rows=query.execute().data or []
    return {"items":rows,"next_before_id":rows[-1]["id"] if len(rows)==limit else None}

@router.get("/overview")
def overview(staff=Depends(require_staff)):
    _admin(staff)
    client=admin_client()
    def count(table,field,value):
        result=client.table(table).select("id",count="exact").eq(field,value).limit(1).execute()
        return int(result.count or 0)
    try:
        return {
            "documents":{"queued":count("documents","processing_status","queued"),"processing":count("documents","processing_status","processing"),"failed":count("documents","processing_status","failed")},
            "mobilization":{"queued":count("mobilization_jobs","status","queued"),"processing":count("mobilization_jobs","status","processing"),"failed":count("mobilization_jobs","status","failed")},
            "infomanager":{"queued":count("info_jobs","status","queued"),"processing":count("info_jobs","status","processing"),"needs_human_review":count("info_jobs","status","needs_human_review"),"failed":count("info_jobs","status","failed")},
            "records":{"draft":count("knowledge_records","publication_status","draft"),"published":count("knowledge_records","publication_status","published")},
            "latest_activity":(client.table("admin_activity_events").select("id,event_type,summary,created_at").order("id",desc=True).limit(10).execute().data or [])
        }
    except Exception:
        raise HTTPException(status_code=503,detail="Admin activity tables or pipeline migrations are not available yet")

@router.post("/recover-stale")
def recover_stale(staff=Depends(require_staff)):
    _admin(staff)
    try:
        result=admin_client().rpc("recover_stale_worker_jobs",{"stale_after":"15 minutes"}).execute().data
        return {"recovery":result}
    except Exception:
        raise HTTPException(status_code=503,detail="Recovery unavailable; apply migration 009 and check worker queue schema")

@router.get("/workers")
def workers(staff=Depends(require_staff)):
    _admin(staff)
    try:
        rows=admin_client().table("worker_heartbeats").select("worker_id,worker_type,team_name,status,current_task_id,current_job_id,process_started_at,last_seen_at,details").order("last_seen_at",desc=True).limit(200).execute().data or []
        from datetime import datetime,timezone,timedelta
        now=datetime.now(timezone.utc)
        for item in rows:
            try: seen=datetime.fromisoformat(item["last_seen_at"].replace("Z","+00:00"))
            except Exception: seen=now-timedelta(days=1)
            item["stale"]=(now-seen)>timedelta(seconds=90) and item.get("status") not in ("stopped",)
        return {"items":rows}
    except Exception:
        raise HTTPException(status_code=503,detail="Worker registry unavailable; apply migration 008 and restart workers")

@router.get("/records")
def records(limit:int=Query(default=50,ge=1,le=200),staff=Depends(require_staff)):
    _admin(staff)
    client=admin_client()
    try:
        knowledge=client.table("knowledge_records").select(
            "id,title,summary,domain_id,content_type,language,source_id,document_id,review_status,publication_status,created_at,updated_at"
        ).order("created_at",desc=True).limit(limit).execute().data or []
        collected=client.table("harvested_items").select(
            "id,title,description,canonical_url,source_id,rights_status,license,collection_mode,status,created_at"
        ).order("created_at",desc=True).limit(limit).execute().data or []
        sources=client.table("source_catalog").select(
            "id,name,source_kind,base_url,domain_id,collection_method,rights_policy,enabled,last_checked_at,next_run_at"
        ).order("created_at",desc=True).limit(limit).execute().data or []
        for item in collected:
            if item.get("canonical_url"): item["canonical_url"]=redact_url(item["canonical_url"])
        for source in sources:
            if source.get("base_url"): source["base_url"]=redact_url(source["base_url"])
        return {"knowledge_records":knowledge,"collected_items":collected,"registered_sources":sources}
    except Exception:
        raise HTTPException(status_code=503,detail="Admin records are unavailable; apply the latest database migrations")
