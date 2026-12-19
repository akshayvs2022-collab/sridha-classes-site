"""Ensure the monitoring workflow grants no unnecessary GitHub API token scopes."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[3]
WORKFLOW = ROOT / ".github" / "workflows" / "grafana-github-monitoring.yml"


class GrafanaWorkflowPermissionTests(unittest.TestCase):
    def test_github_token_permissions_are_disabled(self):
        content = WORKFLOW.read_text(encoding="utf-8")
        self.assertRegex(content, r"(?m)^permissions:\s*\{\}\s*$")

    def test_workflow_does_not_consume_a_github_token(self):
        content = WORKFLOW.read_text(encoding="utf-8")
        self.assertNotRegex(content, r"(?i)\b(?:GITHUB_TOKEN|GH_TOKEN)\b")
        self.assertNotIn("github.token", content)

    def test_worker_telemetry_uses_minimal_allowlisted_columns(self):
        content = WORKFLOW.read_text(encoding="utf-8")
        projection = "select=worker_type,team_name,status,last_seen_at"
        projections = re.findall(r"select=([A-Za-z0-9_,]+)", content)
        self.assertEqual(projections, [projection.split("=", 1)[1]] * 2)

    def test_event_payload_and_external_integrations_remain_configured(self):
        content = WORKFLOW.read_text(encoding="utf-8")
        self.assertIn("workflow_run:", content)
        self.assertIn("types: [completed]", content)
        self.assertIn("secrets.GRAFANA_LOKI_TOKEN", content)
        self.assertIn("secrets.SUPABASE_SERVICE_ROLE_KEY", content)
        self.assertIn("worker_heartbeats", content)

    def test_empty_snapshot_payload_is_validly_escaped_for_jq(self):
        content = WORKFLOW.read_text(encoding="utf-8")
        expected = r'''values:[[$ts,"{\\"event\\":\\"worker_heartbeat_snapshot\\",\\"workers\\":0}"]]'''
        self.assertIn(expected, content)
        self.assertNotIn(r'''values:[[$ts,"{\\\\"event''', content)

    def test_stale_worker_filter_is_applied_server_side(self):
        content = WORKFLOW.read_text(encoding="utf-8")
        self.assertIn("date -u -d '15 minutes ago'", content)
        self.assertIn('--data-urlencode "last_seen_at=lt.$cutoff"', content)
        self.assertIn('--data-urlencode "status=eq.busy"', content)
        self.assertNotIn("fromdateiso8601", content)

    def test_empty_stale_worker_result_emits_no_alert(self):
        content = WORKFLOW.read_text(encoding="utf-8")
        self.assertIn("if ($rows | length) == 0 then empty", content)

    def test_duration_defaults_safely_when_run_has_no_start_timestamp(self):
        content = WORKFLOW.read_text(encoding="utf-8")
        self.assertIn('duration_seconds="0"', content)
        self.assertIn('if [[ -n "${RUN_STARTED_AT:-}" ]]; then', content)
        self.assertIn("if (( updated_epoch >= started_epoch )); then", content)


if __name__ == "__main__":
    unittest.main()
