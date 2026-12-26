#!/usr/bin/env python3
"""Root-cause diagnostic for a skipped or missing Supabase Preview check.

Uses GitHub's check-runs API plus repository layout evidence. It never claims
that CI can enable Supabase's GitHub App or change Dashboard integration.
"""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

CHECK_NAME = os.getenv("SUPABASE_PREVIEW_CHECK_NAME", "Supabase Preview")
API = "https://api.github.com"


def github_get(url: str, token: str) -> dict:
    request = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "sridha-supabase-preview-root-cause-diagnostic",
    })
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response)


def error(message: str) -> int:
    print(f"::error::{message}", file=sys.stderr)
    return 1


def main() -> int:
    repo = os.getenv("GITHUB_REPOSITORY", "")
    sha = os.getenv("SUPABASE_PREVIEW_SHA") or os.getenv("GITHUB_SHA", "")
    token = os.getenv("GITHUB_TOKEN", "")
    if not repo or not sha or not token:
        return error("Missing GITHUB_REPOSITORY, PR head SHA, or GITHUB_TOKEN.")

    # Local repository readiness checks: do not require a speculative config
    # file, but report whether Supabase project assets are present.
    supabase_dir = Path("supabase")
    migrations = sorted(supabase_dir.glob("migrations/*")) if supabase_dir.exists() else []
    functions = sorted(supabase_dir.glob("functions/*")) if supabase_dir.exists() else []
    config = supabase_dir / "config.toml"
    print("Repository evidence:")
    print(f"  supabase/ directory: {'present' if supabase_dir.is_dir() else 'MISSING'}")
    print(f"  migrations: {len(migrations)} file(s)")
    print(f"  functions: {len(functions)} entr(y/ies)")
    print(f"  supabase/config.toml: {'present' if config.is_file() else 'not found (review project setup)'}")

    try:
        checks = github_get(f"{API}/repos/{repo}/commits/{sha}/check-runs?per_page=100", token)
    except (urllib.error.URLError, urllib.error.HTTPError, json.JSONDecodeError) as exc:
        return error(f"Could not read GitHub check-runs: {exc}")

    matches = [item for item in checks.get("check_runs", [])
               if item.get("name") == CHECK_NAME]
    if not matches:
        print(f"Root cause: no '{CHECK_NAME}' check was published for this commit.")
        print("Likely area: Supabase GitHub App is not authorized/connected to this repository,")
        print("or Supabase did not create a preview for this branch/commit.")
        print("Action: Supabase Dashboard > Project Settings > Integrations > GitHub Integration.")
        print("Authorize the GitHub account, select this repository, set working directory to '.',")
        print("and enable automatic branching if preview branches are intended.")
        return error("Supabase Preview check is missing; external GitHub/Supabase integration needs attention.")

    check = matches[-1]
    status = check.get("status")
    conclusion = check.get("conclusion")
    app = (check.get("app") or {}).get("slug", "unknown")
    details = check.get("details_url") or "(no details URL supplied)"
    print(f"Check: {CHECK_NAME}")
    print(f"  status={status}; conclusion={conclusion}; publisher={app}")
    print(f"  details={details}")

    if conclusion == "skipped":
        print("Root cause classification: Supabase published the check but skipped preview execution.")
        print("This is not a Python/Cauchy/CI calculation failure.")
        print("Check Supabase GitHub Integration authorization, selected repository,")
        print("working directory ('.' for a root-level supabase/ folder), and automatic branching.")
        print("Also verify that the PR has Supabase project/migration changes that should trigger preview.")
        return error("Supabase Preview is SKIPPED; pipeline cannot override a provider-side skip.")

    if status != "completed":
        print("Root cause classification: preview check is still pending.")
        return error("Supabase Preview has not completed yet.")

    if conclusion != "success":
        print(f"Root cause classification: preview ran but finished with {conclusion!r}.")
        print("Open the details URL above and inspect the Supabase branch/deployment logs.")
        return error(f"Supabase Preview finished with {conclusion!r}.")

    print("PASS: Supabase Preview completed successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
