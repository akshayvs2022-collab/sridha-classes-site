"""Best-effort worker heartbeats. IDs are random per process and contain no host/user identity."""
from datetime import datetime, timezone
from .worker_security import ephemeral_worker_id, redact_text

def new_worker_id(prefix: str) -> str:
    return ephemeral_worker_id(prefix)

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
