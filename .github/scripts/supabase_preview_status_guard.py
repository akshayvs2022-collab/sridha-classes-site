#!/usr/bin/env python3
"""Linear-algebra diagnosis of Supabase Preview check availability.

Evidence vector:
  e0 = PR head SHA is available
  e1 = Supabase Preview check exists on that SHA
  e2 = check completed
  e3 = check conclusion is success

A diagonal evidence matrix is reduced by Gaussian elimination. Its rank/nullity
shows how many independent preview conditions are satisfied/missing. A skipped
check is classified as "integration did not schedule a preview"; the program
does not pretend it can enable dashboard settings.
"""
from __future__ import annotations
import json
import os
import sys
import urllib.error
import urllib.request

CHECK_NAME = os.getenv("SUPABASE_PREVIEW_CHECK_NAME", "Supabase Preview")

def matrix_rank(matrix):
    a = [[float(v) for v in row] for row in matrix]
    rows = len(a)
    cols = len(a[0]) if rows else 0
    rank = 0
    for col in range(cols):
        pivot = next((r for r in range(rank, rows) if abs(a[r][col]) > 1e-12), None)
        if pivot is None:
            continue
        a[rank], a[pivot] = a[pivot], a[rank]
        scale = a[rank][col]
        a[rank] = [v / scale for v in a[rank]]
        for r in range(rows):
            if r != rank:
                factor = a[r][col]
                a[r] = [x - factor * y for x, y in zip(a[r], a[rank])]
        rank += 1
        if rank == rows:
            break
    return rank

def fail(message):
    print(f"::error::{message}")
    print(message, file=sys.stderr)
    return 1

def main():
    repo = os.getenv("GITHUB_REPOSITORY", "")
    sha = os.getenv("SUPABASE_PREVIEW_SHA") or os.getenv("GITHUB_SHA", "")
    token = os.getenv("GITHUB_TOKEN", "")
    if not all((repo, sha, token)):
        return fail("Missing repository, PR head SHA, or GitHub token.")

    url = f"https://api.github.com/repos/{repo}/commits/{sha}/check-runs?per_page=100"
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "sridha-supabase-preview-linear-diagnostic",
    })
    try:
        with urllib.request.urlopen(req, timeout=20) as response:
            payload = json.load(response)
    except (urllib.error.URLError, urllib.error.HTTPError, json.JSONDecodeError) as exc:
        return fail(f"GitHub check-runs API request failed: {exc}")

    checks = [c for c in payload.get("check_runs", []) if c.get("name") == CHECK_NAME]
    check = checks[-1] if checks else None
    exists = check is not None
    completed = exists and check.get("status") == "completed"
    conclusion = check.get("conclusion") if exists else None
    success = completed and conclusion == "success"

    evidence = [1, int(exists), int(completed), int(success)]
    matrix = [[evidence[i] if i == j else 0 for j in range(4)] for i in range(4)]
    rank = matrix_rank(matrix)
    nullity = 4 - rank
    print(f"Supabase Preview evidence vector: {evidence}")
    print(f"Evidence matrix: {matrix}")
    print(f"Rank={rank}; Nullity={nullity}; Required rank=4")
    print(f"Check status={check.get('status') if exists else 'MISSING'}; conclusion={conclusion}")

    if not exists:
        return fail("Root cause: Supabase Preview check was not created for this PR head. Check Supabase GitHub integration connection and preview-branch configuration.")
    if conclusion == "skipped":
        return fail("Root cause: Supabase integration skipped preview creation for this PR. Enable/configure the repository integration and preview branches in Supabase Dashboard > Project Settings > Integrations, then rerun the PR.")
    if not completed:
        return fail("Supabase Preview exists but has not completed; inspect the integration job and retry after it finishes.")
    if not success:
        return fail(f"Supabase Preview completed with non-success conclusion: {conclusion!r}. Inspect Supabase branch/deployment logs.")
    print("PASS: Supabase Preview check completed successfully.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
