# Worker Intelligence & Control

Migration 008 adds a service-role-only heartbeat registry. Each worker process gets a random process-scoped ID; it does not encode a hostname, username, or machine identifier.

The registry stores worker type, optional InfoManager team, state, current task/job identifiers, process start time and last-seen time. Heartbeat writes are best-effort: telemetry failures do not stop queue processing. A worker that disappears without a graceful shutdown remains visible as stale based on its last-seen timestamp.

Admin API:
- `GET /api/v1/admin/observability/workers` — recent worker heartbeats with a computed stale flag.

Apply migrations 001–008 in order. Deploy the updated API and worker images before expecting live heartbeats. Existing worker processes do not report until restarted with the updated code.

This is operational monitoring, not anonymity. The hosting provider and remote source sites may still observe server/network metadata. Use provider access controls, TLS and network egress policies; do not spoof identities or evade legitimate access controls.
