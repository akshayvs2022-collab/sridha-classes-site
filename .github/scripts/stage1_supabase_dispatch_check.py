#!/usr/bin/env python3
"""Verify that the website/Supabase-triggered AI workflow reached GitHub Actions.

Run the website AI Developer Agent first, then launch this workflow within the
configured lookback window. Uses the run-scoped token; never prints secrets.
"""
from __future__ import annotations
import json, os, sys
from datetime import datetime, timedelta, timezone
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

WORKFLOW_ID = "467353343"

def main() -> int:
    repo = os.getenv("GITHUB_REPOSITORY", "")
    token = os.getenv("GITHUB_TOKEN", "")
    event_path = os.getenv("GITHUB_EVENT_PATH", "")
    try:
        with open(event_path, encoding="utf-8") as f:
            inputs = (json.load(f).get("inputs") or {})
        lookback = int(inputs.get("lookback_minutes", "30"))
        if not 1 <= lookback <= 180:
            raise ValueError("lookback_minutes must be between 1 and 180")
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"FAIL: invalid diagnostic inputs ({exc})")
        return 1
    if not repo or not token:
        print("FAIL: repository or GitHub API token is unavailable")
        return 1

    url = f"https://api.github.com/repos/{repo}/actions/workflows/{WORKFLOW_ID}/runs?event=workflow_dispatch&per_page=20"
    req = Request(url, headers={"Accept":"application/vnd.github+json","Authorization":f"Bearer {token}","X-GitHub-Api-Version":"2022-11-28"})
    try:
        with urlopen(req, timeout=20) as response:
            data = json.loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as exc:
        print(f"FAIL: GitHub Actions runs API request failed ({getattr(exc, 'code', 'network')})")
        return 1

    cutoff = datetime.now(timezone.utc) - timedelta(minutes=lookback)
    candidates = []
    for run in data.get("workflow_runs", []):
        created = datetime.fromisoformat(run["created_at"].replace("Z","+00:00"))
        if created >= cutoff:
            candidates.append(run)
    if not candidates:
        print(f"FAIL: no workflow_dispatch run for workflow {WORKFLOW_ID} found in the last {lookback} minutes.")
        print("ACTION: submit a task through the website AI Developer Agent, then rerun this check.")
        return 1
    run = max(candidates, key=lambda item: item["created_at"])
    print("PASS: a recent workflow_dispatch run reached GitHub Actions.")
    print(f"Run ID: {run['id']}")
    print(f"Created: {run['created_at']}")
    print(f"Status: {run.get('status')}")
    print(f"Conclusion: {run.get('conclusion') or 'not completed yet'}")
    print(f"Run URL: {run['html_url']}")
    print("RESULT: PASS — GitHub received a manual workflow dispatch.")
    print("NOTE: job completion is verified by the separate end-to-end check.")
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
        out.write(f"run_id={run['id']}\n")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
