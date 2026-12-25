#!/usr/bin/env python3
"""Finite-dimensional linear-operator diagnostic for Supabase Preview.

The pipeline is modelled as a composition of stage operators on an evidence
space: integration -> branch selection -> deployment -> status publication.
Each operator is a diagonal projection whose entries are 1 only when the
corresponding stage has observable success evidence. This is a diagnostic
model, not a mechanism for changing Supabase Dashboard configuration.
"""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request

CHECK_NAME = os.getenv("SUPABASE_PREVIEW_CHECK_NAME", "Supabase Preview")


def fail(message: str) -> int:
    print(f"::error::{message}")
    print(message, file=sys.stderr)
    return 1


def main() -> int:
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
        "User-Agent": "sridha-supabase-preview-operator-diagnostic",
    })
    try:
        with urllib.request.urlopen(req, timeout=20) as response:
            payload = json.load(response)
    except (urllib.error.URLError, urllib.error.HTTPError, json.JSONDecodeError) as exc:
        return fail(f"GitHub check-runs API request failed: {exc}")

    matches = [item for item in payload.get("check_runs", [])
               if item.get("name") == CHECK_NAME]
    check = matches[-1] if matches else None
    status = check.get("status") if check else "missing"
    conclusion = check.get("conclusion") if check else None

    # Observable stage evidence. A skipped preview proves the check publisher
    # exists, but does not prove branch selection or deployment succeeded.
    integration_observed = int(check is not None)
    branch_stage_passed = int(check is not None and status == "completed"
                              and conclusion not in ("skipped", None))
    deployment_passed = int(check is not None and status == "completed"
                            and conclusion == "success")
    publication_passed = int(check is not None and status == "completed")

    stages = [
        ("integration/check registration", integration_observed),
        ("preview branch/deployment scheduling", branch_stage_passed),
        ("preview deployment", deployment_passed),
        ("status publication", publication_passed),
    ]

    # Each stage is a linear projection P_i on R^4. Their composition
    # T = P4 P3 P2 P1 is diagonal; its rank counts independently observable
    # successful stage dimensions, and its nullity counts missing dimensions.
    projections = []
    for index, (_, passed) in enumerate(stages):
        diagonal = [0, 0, 0, 0]
        diagonal[index] = passed
        projections.append([[diagonal[i] if i == j else 0
                             for j in range(4)] for i in range(4)])

    composed = [[int(i == j) for j in range(4)] for i in range(4)]
    for operator in projections:
        composed = [
            [sum(operator[i][k] * composed[k][j] for k in range(4))
             for j in range(4)]
            for i in range(4)
        ]

    rank = sum(composed[i][i] != 0 for i in range(4))
    nullity = 4 - rank
    print(f"PR head SHA: {sha}")
    print(f"Supabase check: status={status}; conclusion={conclusion}")
    print("Stage operator evidence:")
    for name, passed in stages:
        print(f"  {'PASS' if passed else 'BLOCKED/UNPROVEN'}: {name}")
    print(f"Composed operator T: {composed}")
    print(f"rank(T)={rank}; nullity(T)={nullity}; required rank=4")

    if not check:
        return fail("No Supabase Preview check was published. Verify the Supabase GitHub App/repository integration and preview branch configuration.")
    if conclusion == "skipped":
        return fail("Operator diagnosis: the Supabase Preview check was explicitly skipped. The repository CI cannot turn on Supabase preview creation; configure the linked repository and preview branches in Supabase Dashboard > Project Settings > Integrations.")
    if status != "completed":
        return fail("Operator diagnosis: Supabase Preview is still pending; rerun this diagnostic after the integration publishes a final result.")
    if conclusion != "success":
        return fail(f"Operator diagnosis: preview check completed with conclusion {conclusion!r}; inspect Supabase branch/deployment logs.")
    print("PASS: all observable Supabase Preview stages succeeded.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
