from fastapi import Header,HTTPException
from supabase import create_client
from .config import settings

_admin=create_client(settings.supabase_url,settings.supabase_service_role_key)
_auth=create_client(settings.supabase_url,settings.supabase_anon_key)

def public_client():
    """Least-privilege client for endpoints that must obey public RLS policies."""
    return _auth

def require_staff(authorization:str|None=Header(default=None),roles:tuple=("admin","editor","reviewer")):
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401,detail="Bearer token required")
    token=authorization.split(" ",1)[1].strip()
    if not token:
        raise HTTPException(status_code=401,detail="Bearer token required")
    try:
        user=_auth.auth.get_user(token).user
        if not user:
            raise ValueError("No authenticated user")
        row=_admin.table("user_roles").select("role").eq("user_id",user.id).maybe_single().execute().data
        if not row or row.get("role") not in roles:
            raise HTTPException(status_code=403,detail="Insufficient platform role")
        return {"id":user.id,"role":row["role"]}
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=401,detail="Invalid or expired access token")

def admin_client():
    """Privileged client. Use only after explicit staff/admin authorization or in trusted workers."""
    return _admin
