#!/usr/bin/env python3
"""Fail the PR pipeline when the Supabase Preview integration is skipped.

This guard does not enable Supabase previews: that is controlled by the
Supabase-GitHub integration settings. It makes the missing preview visible
and prevents a skipped deployment from being mistaken for a green pipeline.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request

REPOSITORY = os.environ.get("GITHUB_REPOSITORY", "")
SHA = os.environ.get("SUPABASE_PREVIEW_SHA") or os.environ.get("GITHUB_SHA", "")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
CHECK_NAME = os.environ.get("SUPABASE_PREVIEW_CHECK_NAME", "Supabase Preview")
WAIT_SECONDS = int(os.environ.get("SUPABASE_PREVIEW_WAIT_SECONDS", "90"))

def fail(message):
    print(f"::error::{message}")
    print(message, file=sys.stderr)
    raise SystemExit(1)

if not (REPOSITORY and SHA and TOKEN):
    fail("Missing GITHUB_REPOSITORY, GITHUB_SHA, or GITHUB_TOKEN.")

url = f"https://api.github.com/repos/{REPOSITORY}/commits/{SHA}/check-runs"
headers = {
    "Accept": "application/vnd.github+json",
    "Authorization": f"Bearer {TOKEN}",
    "X-GitHub-Api-Version": "2022-11-28",
    "User-Agent": "sridha-supabase-preview-guard",
}
deadline = time.monotonic() + WAIT_SECONDS
last = None
while True:
    request = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            payload = json.load(response)
    except (urllib.error.URLError, urllib.error.HTTPError) as exc:
        fail(f"Could not inspect GitHub check-runs for Supabase Preview: {exc}")

    matches = [item for item in payload.get("check_runs", []) if item.get("name") == CHECK_NAME]
    if matches:
        last = matches[-1]
        if last.get("status") == "completed":
            conclusion = last.get("conclusion")
            if conclusion == "success":
                print("Supabase Preview check completed successfully.")
                raise SystemExit(0)
            if conclusion == "skipped":
                fail(
                    "Supabase Preview was SKIPPED. The preview deployment did not run. "
                    "Enable/configure Supabase GitHub integration preview branches for this "
                    "repository in the Supabase Dashboard > Project Settings > Integrations, "
                    "then rerun the PR checks. This guard cannot change dashboard integration settings."
                )
            fail(f"Supabase Preview completed with conclusion: {conclusion!r}.")
    if time.monotonic() >= deadline:
        if last is None:
            fail(f"Supabase Preview check '{CHECK_NAME}' did not appear within {WAIT_SECONDS}s.")
        fail(f"Supabase Preview check did not complete within {WAIT_SECONDS}s (status={last.get('status')!r}).")
    time.sleep(10)
