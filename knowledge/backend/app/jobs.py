"""Staff-only ingestion job status endpoint."""
from fastapi import APIRouter,Depends,HTTPException
from .security import require_staff,admin_client
router=APIRouter(prefix="/api/v1/admin/jobs",tags=["ingestion"])

@router.get("/{job_id}")
def get_job(job_id:str,staff=Depends(require_staff)):
    row=admin_client().table("ingestion_jobs").select("id,document_id,status,units_total,units_extracted,error_detail,quality_report,started_at,completed_at,created_at").eq("id",job_id).maybe_single().execute().data
    if not row: raise HTTPException(status_code=404,detail="Job not found")
    return row
