#!/usr/bin/env python3
"""Preflight the AI workflow trigger definition against GitHub's registered workflow."""
from __future__ import annotations

import json
import os
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

WORKFLOW_ID = "467353343"
WORKFLOW_PATH = ".github/workflows/sridha-ai-developer.yml"


def fail(message: str) -> int:
    print(f"FAIL: {message}")
    return 1


def main() -> int:
    repo = os.getenv("GITHUB_REPOSITORY", "")
    token = os.getenv("GITHUB_TOKEN", "")
    path = WORKFLOW_PATH
    if not repo or not token:
        return fail("repository or GitHub API token is unavailable")

    try:
        with open(path, encoding="utf-8") as handle:
            source = handle.read()
    except OSError as exc:
        return fail(f"cannot read {path}: {exc}")

    # The workflow uses a quoted top-level key for YAML 1.1 compatibility.
    if not re.search(r'(?m)^\s*["\']?on["\']?\s*:\s*(?:#.*)?$', source):
        return fail(f"{path} has no top-level on: trigger map")
    if not re.search(r'(?m)^\s{2}workflow_dispatch\s*:', source):
        return fail(f"{path} does not declare workflow_dispatch under on:")
    if not re.search(r'(?m)^\s{2}issues\s*:', source):
        print("WARN: issue-opened trigger was not found; dispatch preflight continues")

    url = f"https://api.github.com/repos/{repo}/actions/workflows/{WORKFLOW_ID}"
    request = Request(url, headers={
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": "2022-11-28",
    })
    try:
        with urlopen(request, timeout=20) as response:
            metadata = json.loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as exc:
        return fail(f"GitHub workflow metadata API failed ({getattr(exc, 'code', 'network')})")

    actual_path = metadata.get("path", "").lstrip("/")
    if actual_path != WORKFLOW_PATH:
        return fail(f"workflow ID {WORKFLOW_ID} resolves to {actual_path!r}, expected {WORKFLOW_PATH!r}")
    if metadata.get("state") != "active":
        return fail(f"workflow ID {WORKFLOW_ID} is not active (state={metadata.get('state')!r})")

    print("PASS: source workflow declares workflow_dispatch.")
    print(f"PASS: GitHub workflow ID {WORKFLOW_ID} is active at {actual_path}.")
    print("NOTE: this is a preflight only; the actual website/Supabase POST dispatch still needs a live test.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
