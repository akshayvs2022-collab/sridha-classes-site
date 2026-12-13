"""Best-effort worker heartbeats. IDs are random per process and contain no host/user identity."""
from datetime import datetime, timezone
import time
from .worker_security import ephemeral_worker_id, redact_text

def new_worker_id(prefix: str) -> str:
    return ephemeral_worker_id(prefix)

_last_recovery_check = 0.0

def recover_if_due(client, interval_seconds: int = 60) -> None:
    """Best-effort lease recovery while at least one trusted worker is alive."""
    global _last_recovery_check
    now = time.monotonic()
    if now - _last_recovery_check < max(30, interval_seconds):
        return
    _last_recovery_check = now
    try:
        client.rpc("recover_stale_worker_jobs", {"stale_after": "15 minutes"}).execute()
    except Exception:
        # Recovery is also exposed to admins; never let it interrupt processing.
        pass

def heartbeat(client, worker_id: str, worker_type: str, status: str,
              team_name: str | None = None, task_id: str | None = None,
              job_id: str | None = None, started_at: str | None = None,
              detail: str | None = None) -> None:
    row = {
        "worker_id": worker_id,
        "worker_type": worker_type,
        "team_name": team_name,
        "status": status,
        "current_task_id": str(task_id) if task_id else None,
        "current_job_id": str(job_id) if job_id else None,
        "last_seen_at": datetime.now(timezone.utc).isoformat(),
        "details": {"note": redact_text(detail, 240)} if detail else {},
    }
    if started_at:
        row["process_started_at"] = started_at
    try:
        client.table("worker_heartbeats").upsert(row, on_conflict="worker_id").execute()
    except Exception:
        # Telemetry must never prevent the actual queue worker from doing its job.
        pass

def mark_stopped(client, worker_id: str, worker_type: str,
                 team_name: str | None = None, started_at: str | None = None) -> None:
    heartbeat(client, worker_id, worker_type, "stopped", team_name=team_name, started_at=started_at)
