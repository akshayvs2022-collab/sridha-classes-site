#!/usr/bin/env python3
"""Single-fixed-point operator diagnostic for Supabase Preview readiness.

A scalar contraction maps the current readiness estimate toward the observed
evidence score. It has one unique fixed point equal to the evidence score.
This diagnoses readiness; it cannot enable Supabase Dashboard settings.
"""
from __future__ import annotations
import json
import os
import sys
import urllib.error
import urllib.request

CHECK_NAME = os.getenv("SUPABASE_PREVIEW_CHECK_NAME", "Supabase Preview")
TOLERANCE = 1e-10
MAX_ITERATIONS = 500
LAMBDA = 0.5  # contraction factor, |lambda| < 1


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
    request = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "sridha-single-fixed-point-operator",
    })
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            payload = json.load(response)
    except (urllib.error.URLError, urllib.error.HTTPError, json.JSONDecodeError) as exc:
        return fail(f"GitHub check-runs API request failed: {exc}")

    matches = [c for c in payload.get("check_runs", []) if c.get("name") == CHECK_NAME]
    check = matches[-1] if matches else None
    status = check.get("status") if check else "missing"
    conclusion = check.get("conclusion") if check else None

    # Four observable conditions contribute equally to the evidence score.
    evidence = [
        int(check is not None),
        int(check is not None and status == "completed"),
        int(check is not None and conclusion != "skipped"),
        int(check is not None and status == "completed" and conclusion == "success"),
    ]
    target = sum(evidence) / len(evidence)

    # T(x) = lambda*x + (1-lambda)*target is a Banach contraction
    # on [0,1], with exactly one fixed point x*=target.
    x = 0.0
    for iteration in range(1, MAX_ITERATIONS + 1):
        next_x = LAMBDA * x + (1.0 - LAMBDA) * target
        if abs(next_x - x) <= TOLERANCE:
            x = next_x
            break
        x = next_x

    residual = abs((LAMBDA * x + (1.0 - LAMBDA) * target) - x)
    print(f"PR head SHA: {sha}")
    print(f"Supabase Preview: status={status}; conclusion={conclusion}")
    print(f"Evidence vector: {evidence}")
    print(f"Observed readiness target: {target:.6f}")
    print(f"Contraction factor: {LAMBDA}")
    print(f"Unique fixed point estimate: {x:.10f}")
    print(f"Iterations: {iteration}; fixed-point residual: {residual:.3e}")

    if residual > TOLERANCE * 2:
        return fail("Fixed-point iteration did not reach the required tolerance.")
    if not check:
        return fail("No Supabase Preview check exists. Verify the Supabase GitHub App and preview branch configuration.")
    if conclusion == "skipped":
        return fail("Fixed-point convergence confirms the observed state is SKIPPED, not ready. Configure Supabase GitHub integration and preview branches in the Dashboard.")
    if status != "completed":
        return fail("Fixed-point convergence confirms the check is pending; wait for Supabase to publish its final result.")
    if conclusion != "success":
        return fail(f"Supabase Preview completed with conclusion {conclusion!r}; inspect deployment logs.")
    if target < 1.0:
        return fail("Readiness evidence is incomplete despite the successful check conclusion.")
    print("PASS: the unique fixed point is 1.0; all Supabase Preview evidence is successful.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
