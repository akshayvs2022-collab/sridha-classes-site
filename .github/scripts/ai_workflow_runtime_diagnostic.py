#!/usr/bin/env python3
"""Runtime contract checks for the SRIDHA AI Developer GitHub Actions workflow.

This program validates the event context that GitHub actually delivered to the
runner. It never prints secret values and does not attempt to dispatch another
workflow, create commits, or modify repository data.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path


def fail(message: str) -> None:
    print(f"FAIL: {message}", file=sys.stderr)


def main() -> int:
    event_name = os.getenv("GITHUB_EVENT_NAME", "")
    event_path = os.getenv("GITHUB_EVENT_PATH", "")
    repository = os.getenv("GITHUB_REPOSITORY", "")
    ref = os.getenv("GITHUB_REF", "")
    workflow = os.getenv("GITHUB_WORKFLOW", "")
    run_id = os.getenv("GITHUB_RUN_ID", "")

    checks: list[tuple[str, bool, str]] = [
        ("GitHub event name is available", bool(event_name), event_name or "missing"),
        ("Repository context is available", bool(repository), repository or "missing"),
        ("Workflow ref is available", bool(ref), ref or "missing"),
        ("Workflow name is available", bool(workflow), workflow or "missing"),
        ("Run ID is available", bool(run_id), run_id or "missing"),
        ("GitHub event payload file exists", bool(event_path) and Path(event_path).is_file(), event_path or "missing"),
    ]

    payload: dict = {}
    if event_path and Path(event_path).is_file():
        try:
            loaded = json.loads(Path(event_path).read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                payload = loaded
            else:
                checks.append(("Event payload is a JSON object", False, "unexpected JSON root"))
        except (OSError, json.JSONDecodeError) as exc:
            checks.append(("Event payload is valid JSON", False, str(exc)))

    if event_name == "workflow_dispatch":
        inputs = payload.get("inputs") or {}
        checks.extend([
            ("Manual dispatch payload contains inputs", isinstance(inputs, dict), "inputs object"),
            ("Dispatch mode is inspect or develop", inputs.get("mode") in {"inspect", "develop"}, str(inputs.get("mode", "missing"))),
            ("Dispatch task is non-empty", isinstance(inputs.get("task"), str) and bool(inputs["task"].strip()), "task presence checked; content hidden"),
        ])
    elif event_name == "issues":
        issue = payload.get("issue") or {}
        checks.extend([
            ("Issue event contains issue number", isinstance(issue.get("number"), int), str(issue.get("number", "missing"))),
            ("Issue event contains title", isinstance(issue.get("title"), str) and bool(issue["title"].strip()), "title presence checked"),
            ("Issue event is opened", payload.get("action") == "opened", str(payload.get("action", "missing"))),
        ])
    else:
        checks.append(("Event type is supported", False, event_name))

    failed = []
    print("SRIDHA AI Developer runtime diagnostic")
    print(f"Repository: {repository or 'unknown'}")
    print(f"Workflow: {workflow or 'unknown'}")
    print(f"Event: {event_name or 'unknown'}")
    print(f"Ref: {ref or 'unknown'}")
    print(f"Run ID: {run_id or 'unknown'}")
    for label, passed, detail in checks:
        print(f"{'PASS' if passed else 'FAIL'}: {label} ({detail})")
        if not passed:
            failed.append(label)

    if failed:
        print("RESULT: FAIL — " + "; ".join(failed))
        return 1
    print("RESULT: PASS — GitHub delivered a valid supported runtime event.")
    print("LIMIT: this does not verify the separate SRIDHA_GITHUB_TOKEN stored by Supabase.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
