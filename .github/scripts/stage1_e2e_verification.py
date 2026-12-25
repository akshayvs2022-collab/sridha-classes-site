#!/usr/bin/env python3
"""Verify completion of a specific AI Developer workflow run."""
from __future__ import annotations
import json, os, sys
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

WORKFLOW_ID = 467353343

def api(url: str, token: str):
    req = Request(url, headers={"Accept":"application/vnd.github+json","Authorization":f"Bearer {token}","X-GitHub-Api-Version":"2022-11-28"})
    with urlopen(req, timeout=20) as response:
        return json.loads(response.read().decode("utf-8"))

def main() -> int:
    repo = os.getenv("GITHUB_REPOSITORY", "")
    token = os.getenv("GITHUB_TOKEN", "")
    try:
        with open(os.getenv("GITHUB_EVENT_PATH", ""), encoding="utf-8") as f:
            run_id = int((json.load(f).get("inputs") or {}).get("run_id", "0"))
    except (OSError, ValueError, json.JSONDecodeError):
        run_id = 0
    if not repo or not token or run_id <= 0:
        print("FAIL: repository, token, or valid run_id input is missing")
        return 1
    base = f"https://api.github.com/repos/{repo}/actions"
    try:
        run = api(f"{base}/runs/{run_id}", token)
        jobs = api(f"{base}/runs/{run_id}/jobs?per_page=100", token).get("jobs", [])
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as exc:
        print(f"FAIL: GitHub Actions API request failed ({getattr(exc, 'code', 'network')})")
        return 1
    checks = [
        ("Run belongs to expected AI workflow", run.get("workflow_id") == WORKFLOW_ID, str(run.get("workflow_id"))),
        ("Run was triggered by workflow_dispatch", run.get("event") == "workflow_dispatch", str(run.get("event"))),
        ("Run completed", run.get("status") == "completed", str(run.get("status"))),
        ("Run conclusion is success", run.get("conclusion") == "success", str(run.get("conclusion"))),
        ("At least one job exists", bool(jobs), str(len(jobs))),
        ("Every job completed successfully", bool(jobs) and all(j.get("status") == "completed" and j.get("conclusion") == "success" for j in jobs), ", ".join(f"{j.get('name')}={j.get('conclusion') or j.get('status')}" for j in jobs) or "no jobs"),
    ]
    failed = []
    print(f"Run ID: {run_id}")
    print(f"Run URL: {run.get('html_url', 'unavailable')}")
    for label, ok, detail in checks:
        print(f"{'PASS' if ok else 'FAIL'}: {label} ({detail})")
        if not ok: failed.append(label)
    if failed:
        print("RESULT: FAIL/NOT READY — " + "; ".join(failed))
        return 1
    print("RESULT: PASS — website-to-GitHub workflow execution completed successfully.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
