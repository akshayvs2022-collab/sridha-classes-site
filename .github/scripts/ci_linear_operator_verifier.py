#!/usr/bin/env python3
"""Linear-operator verifier for completed SRIDHA Site CI runs.

Runs after the source workflow completes (workflow_run event), avoiding the
logical deadlock of a workflow attempting to verify its own completion.
"""
from __future__ import annotations
import json
import os
import sys
import urllib.error
import urllib.request


def fail(message: str) -> int:
    print(f"::error::{message}")
    print(message, file=sys.stderr)
    return 1


def api(url: str, token: str):
    request = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "sridha-ci-linear-operator-verifier",
    })
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response)


def main() -> int:
    event_path = os.getenv("GITHUB_EVENT_PATH", "")
    repo = os.getenv("GITHUB_REPOSITORY", "")
    token = os.getenv("GITHUB_TOKEN", "")
    if not all((event_path, repo, token)):
        return fail("Missing workflow event payload, repository, or token.")
    try:
        with open(event_path, encoding="utf-8") as stream:
            event = json.load(stream)
        run = event["workflow_run"]
    except (OSError, ValueError, KeyError) as exc:
        return fail(f"Cannot read workflow_run payload: {exc}")

    if run.get("name") != "SRIDHA Site CI Pipeline":
        return fail(f"Unexpected source workflow: {run.get('name')!r}")
    source_repo = (run.get("head_repository") or {}).get("full_name")
    if source_repo != repo:
        return fail(f"Source repository mismatch: {source_repo!r}")
    run_id = run.get("id")
    if not run_id:
        return fail("Source workflow run ID is missing.")

    try:
        result = api(f"https://api.github.com/repos/{repo}/actions/runs/{run_id}/jobs?per_page=100", token)
    except (urllib.error.URLError, urllib.error.HTTPError, json.JSONDecodeError) as exc:
        return fail(f"Cannot retrieve source workflow jobs: {exc}")

    jobs = result.get("jobs", [])
    completed = run.get("status") == "completed"
    run_success = completed and run.get("conclusion") == "success"
    jobs_completed = bool(jobs) and all(job.get("status") == "completed" for job in jobs)
    jobs_success = bool(jobs) and all(job.get("conclusion") == "success" for job in jobs)

    # Four stage projections on R^4: source completion, run success,
    # job completion, and job success. Their composition is diagonal.
    evidence = [int(completed), int(run_success), int(jobs_completed), int(jobs_success)]
    operator = [[evidence[i] if i == j else 0 for j in range(4)] for i in range(4)]
    rank = sum(operator[i][i] != 0 for i in range(4))
    print(f"Source run ID: {run_id}; head SHA: {run.get('head_sha')}")
    print(f"Evidence vector: {evidence}")
    print(f"Composed verification operator: {operator}")
    print(f"rank(T)={rank}; nullity(T)={4-rank}; required rank=4")
    for job in jobs:
        print(f"Job: {job.get('name')} | {job.get('status')} | {job.get('conclusion')}")

    if not completed:
        return fail("Source CI run is not completed.")
    if not run_success or not jobs_completed or not jobs_success:
        return fail("Linear-operator verification failed: source CI or at least one job did not succeed.")
    print("PASS: completed source CI run and all jobs succeeded.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
