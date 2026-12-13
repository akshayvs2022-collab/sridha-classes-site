"""Publishing requires admin approval and a verified human review."""
from fastapi import APIRouter,Depends,HTTPException
from .security import require_staff,admin_client
router=APIRouter(prefix="/api/v1/admin/records",tags=["publishing"])

@router.post("/{record_id}/publish")
def publish_record(record_id:str,staff=Depends(require_staff)):
    if staff["role"]!="admin": raise HTTPException(status_code=403,detail="Admin role required to publish")
    client=admin_client()
    row=client.table("knowledge_records").select("id,review_status,reviewer_id,reviewed_at,publication_status").eq("id",record_id).maybe_single().execute().data
    if not row: raise HTTPException(status_code=404,detail="Record not found")
    if row["review_status"]!="verified" or not row["reviewer_id"] or not row["reviewed_at"]:
        raise HTTPException(status_code=409,detail="A human reviewer must verify this record before publication")
    client.table("knowledge_records").update({"publication_status":"published"}).eq("id",record_id).execute()
    return {"id":record_id,"publication_status":"published"}
