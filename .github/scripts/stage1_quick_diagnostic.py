#!/usr/bin/env python3
"""Stage 1 checkpoint: verify the independently registered AI workflow.

Checks the current manual-dispatch runtime and queries GitHub's workflow API
for the AI Developer workflow. Never prints token values or dispatches jobs.
"""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request

TARGET_WORKFLOW_ID = "467353343"
EXPECTED_PATH = ".github/workflows/sridha-ai-developer.yml"


def fail(message: str) -> None:
    print(f"FAIL: {message}")


def main() -> int:
    failures = []
    event = os.getenv("GITHUB_EVENT_NAME", "")
    repo = os.getenv("GITHUB_REPOSITORY", "")
    event_path = os.getenv("GITHUB_EVENT_PATH", "")
    token = os.getenv("GITHUB_TOKEN", "")

    checks = [
        ("Manual workflow event", event == "workflow_dispatch", event or "missing"),
        ("Repository context", bool(repo), repo or "missing"),
        ("Event payload path", bool(event_path) and os.path.isfile(event_path), "present" if event_path and os.path.isfile(event_path) else "missing"),
        ("GitHub API token available", bool(token), "present" if token else "missing"),
    ]
    payload = {}
    if event_path and os.path.isfile(event_path):
        try:
            with open(event_path, encoding="utf-8") as handle:
                payload = json.load(handle)
        except (OSError, json.JSONDecodeError) as exc:
            checks.append(("Event payload JSON", False, str(exc)))

    inputs = payload.get("inputs") or {}
    checks.append(("Diagnostic input acknowledged", inputs.get("check_target") == "true", str(inputs.get("check_target", "missing"))))

    for label, ok, detail in checks:
        print(f"{'PASS' if ok else 'FAIL'}: {label} ({detail})")
        if not ok:
            failures.append(label)

    if token and repo:
        url = f"https://api.github.com/repos/{repo}/actions/workflows/{TARGET_WORKFLOW_ID}"
        request = urllib.request.Request(
            url,
            headers={
                "Accept": "application/vnd.github+json",
                "Authorization": f"Bearer {token}",
                "X-GitHub-Api-Version": "2022-11-28",
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=15) as response:
                workflow = json.loads(response.read().decode("utf-8"))
            path_ok = workflow.get("path") == EXPECTED_PATH
            state_ok = workflow.get("state") == "active"
            print(f"{'PASS' if path_ok else 'FAIL'}: Target workflow path ({workflow.get('path', 'missing')})")
            print(f"{'PASS' if state_ok else 'FAIL'}: Target workflow active ({workflow.get('state', 'missing')})")
            if not path_ok:
                failures.append("Target workflow path")
            if not state_ok:
                failures.append("Target workflow active")
        except (urllib.error.HTTPError, urllib.error.URLError, json.JSONDecodeError, TimeoutError) as exc:
            status = getattr(exc, "code", "network")
            print(f"FAIL: GitHub workflow metadata API check (status {status})")
            failures.append("GitHub workflow metadata API check")

    if failures:
        print("RESULT: FAIL — " + "; ".join(failures))
        return 1
    print("RESULT: PASS — manual diagnostic runner and target workflow registration verified.")
    print("LIMIT: this does not test the Supabase Edge Function secret or dispatch from the website.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
