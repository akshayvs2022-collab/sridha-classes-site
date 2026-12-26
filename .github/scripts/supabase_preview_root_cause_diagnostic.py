#!/usr/bin/env python3
"""Diagnose Supabase Preview only when a pull request changes Supabase assets.

Supabase may legitimately publish a skipped (or no) Preview check for PRs
that do not touch the Supabase project. Such a PR must not fail static-site CI.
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


def changed_files(repo: str, pr_number: str, token: str) -> list[str]:
    files: list[str] = []
    page = 1
    while True:
        payload = github_get(
            f"{API}/repos/{repo}/pulls/{pr_number}/files?per_page=100&page={page}",
            token,
        )
        batch = payload if isinstance(payload, list) else []
        files.extend(item.get("filename", "") for item in batch)
        if len(batch) < 100:
            return files
        page += 1


def main() -> int:
    repo = os.getenv("GITHUB_REPOSITORY", "")
    sha = os.getenv("SUPABASE_PREVIEW_SHA") or os.getenv("GITHUB_SHA", "")
    token = os.getenv("GITHUB_TOKEN", "")
    pr_number = os.getenv("SUPABASE_PREVIEW_PR_NUMBER", "")
    if not repo or not sha or not token or not pr_number:
        return error("Missing repository, PR head SHA, token, or PR number.")

    try:
        files = changed_files(repo, pr_number, token)
    except (urllib.error.URLError, urllib.error.HTTPError, json.JSONDecodeError) as exc:
        return error(f"Could not inspect pull-request files: {exc}")

    supabase_changes = [
        name for name in files
        if name == "supabase" or name.startswith("supabase/")
    ]
    print(f"Pull request: #{pr_number}")
    print(f"Changed files: {len(files)}; Supabase project files changed: {len(supabase_changes)}")

    # The native Supabase integration only needs to create a Preview when
    # Supabase project assets are part of the PR. Do not turn an expected
    # provider-side skip on unrelated website/workflow changes into CI failure.
    if not supabase_changes:
        print("NOT APPLICABLE: this PR does not change supabase/ project files.")
        print("A missing or skipped Supabase Preview is expected; repository CI may continue.")
        return 0

    supabase_dir = Path("supabase")
    migrations = sorted(supabase_dir.glob("migrations/*")) if supabase_dir.exists() else []
    functions = sorted(supabase_dir.glob("functions/*")) if supabase_dir.exists() else []
    config = supabase_dir / "config.toml"
    print("Repository evidence:")
    print(f"  supabase/ directory: {'present' if supabase_dir.is_dir() else 'MISSING'}")
    print(f"  migrations: {len(migrations)} file(s)")
    print(f"  functions: {len(functions)} entr(y/ies)")
    print(f"  supabase/config.toml: {'present' if config.is_file() else 'not found (not required by this diagnostic)'}")

    try:
        checks = github_get(f"{API}/repos/{repo}/commits/{sha}/check-runs?per_page=100", token)
    except (urllib.error.URLError, urllib.error.HTTPError, json.JSONDecodeError) as exc:
        return error(f"Could not read GitHub check-runs: {exc}")

    matches = [item for item in checks.get("check_runs", [])
               if item.get("name") == CHECK_NAME]
    if not matches:
        print(f"Root cause: no '{CHECK_NAME}' check was published for a PR that changes Supabase assets.")
        print("Check Supabase GitHub Integration authorization, repository selection,")
        print("working directory ('.' for this repository's root-level supabase/ folder),")
        print("and whether automatic branching/Preview is enabled for this project.")
        return error("Supabase Preview check is missing for a Supabase-changing PR.")

    # Select the newest matching check deterministically.
    check = max(matches, key=lambda item: (
        item.get("started_at") or "",
        item.get("completed_at") or "",
        item.get("id") or 0,
    ))
    status = check.get("status")
    conclusion = check.get("conclusion")
    app = (check.get("app") or {}).get("slug", "unknown")
    details = check.get("details_url") or "(no details URL supplied)"
    print(f"Check: {CHECK_NAME}")
    print(f"  status={status}; conclusion={conclusion}; publisher={app}")
    print(f"  details={details}")

    if conclusion == "skipped":
        print("Supabase Preview skipped despite this PR changing Supabase assets.")
        print("Review GitHub Integration authorization, repository selection, working directory,")
        print("and Preview/automatic branching configuration in the Supabase Dashboard.")
        return error("Supabase Preview is skipped for a Supabase-changing PR.")

    if status != "completed":
        return error("Supabase Preview has not completed yet.")

    if conclusion != "success":
        print(f"Open the details URL above and inspect Supabase branch/deployment logs.")
        return error(f"Supabase Preview finished with {conclusion!r}.")

    print("PASS: Supabase Preview completed successfully for a Supabase-changing PR.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
