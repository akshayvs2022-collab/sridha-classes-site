"""Human review workflow helpers. All mutations require reviewer/admin authorization."""
from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime, timezone
from pydantic import BaseModel, Field
from .security import require_staff, admin_client

router=APIRouter(prefix="/api/v1/admin/records",tags=["review"])

class ReviewDecision(BaseModel):
    decision: str = Field(pattern="^(in_review|verified|needs_correction|rejected)$")
    notes: str | None = Field(default=None,max_length=5000)

@router.get("/queue")
def review_queue(limit:int=50,staff=Depends(require_staff)):
    # Editors may view the queue in the shared dashboard; only reviewers/admins
    # can submit review decisions (enforced separately below).
    if limit<1 or limit>100:
        raise HTTPException(status_code=422,detail="Limit must be 1-100")
    rows=admin_client().table("knowledge_records").select("id,title,summary,domain_id,document_id,page_number,review_status,publication_status,created_at").in_("review_status",["unreviewed","in_review","needs_correction"]).order("created_at").limit(limit).execute().data
    return {"items":rows or []}

@router.post("/{record_id}/review")
def review_record(record_id:str,body:ReviewDecision,staff=Depends(require_staff)):
    if staff["role"] not in ("admin","reviewer"):
        raise HTTPException(status_code=403,detail="Reviewer role required")
    client=admin_client()
    record=client.table("knowledge_records").select("id,review_status,publication_status").eq("id",record_id).maybe_single().execute().data
    if not record:
        raise HTTPException(status_code=404,detail="Record not found")
    reviewed_at=datetime.now(timezone.utc).isoformat()
    patch={"review_status":body.decision,"reviewer_id":staff["id"],"reviewed_at":reviewed_at,"review_notes":body.notes}
    if body.decision!="verified":
        patch["publication_status"]="draft"
    client.table("knowledge_records").update(patch).eq("id",record_id).execute()
    client.table("record_reviews").insert({"record_id":record_id,"reviewer_id":staff["id"],"decision":body.decision,"notes":body.notes}).execute()
    return {"id":record_id,"review_status":body.decision,"publication_status":"draft" if body.decision!="verified" else record["publication_status"]}
