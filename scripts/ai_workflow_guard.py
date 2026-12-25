#!/usr/bin/env python3
"""Validate the SRIDHA AI Developer workflow before it can be merged.

Uses PyYAML's BaseLoader so GitHub Actions' quoted/unquoted event keys are
preserved as strings and GitHub expression syntax remains plain scalar text.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

import yaml

REQUIRED_EVENTS = {"workflow_dispatch", "issues"}
REQUIRED_DISPATCH_INPUTS = {"mode", "task"}
EXPECTED_WORKFLOW_NAME = "SRIDHA AI Developer"


def fail(message: str) -> None:
    print(f"FAIL: {message}", file=sys.stderr)


def validate(path: Path) -> list[str]:
    errors: list[str] = []
    if not path.is_file():
        return [f"Workflow file not found: {path}"]

    try:
        document: Any = yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.BaseLoader)
    except (OSError, yaml.YAMLError) as exc:
        return [f"Workflow YAML cannot be parsed: {exc}"]

    if not isinstance(document, dict):
        return ["Workflow root must be a YAML mapping."]

    if document.get("name") != EXPECTED_WORKFLOW_NAME:
        errors.append(f"Workflow name must be {EXPECTED_WORKFLOW_NAME!r}.")

    # BaseLoader deliberately keeps the key 'on' as a string.
    triggers = document.get("on")
    if not isinstance(triggers, dict):
        errors.append("Missing top-level 'on' mapping. Keep it quoted as \"on\": for YAML 1.1-compatible tooling.")
        triggers = {}

    missing_events = REQUIRED_EVENTS - set(triggers)
    if missing_events:
        errors.append("Missing required event trigger(s): " + ", ".join(sorted(missing_events)))

    dispatch = triggers.get("workflow_dispatch")
    if not isinstance(dispatch, dict):
        errors.append("'workflow_dispatch' must be a mapping with inputs.")
    else:
        inputs = dispatch.get("inputs")
        if not isinstance(inputs, dict):
            errors.append("'workflow_dispatch.inputs' must be a mapping.")
        else:
            missing_inputs = REQUIRED_DISPATCH_INPUTS - set(inputs)
            if missing_inputs:
                errors.append("Missing dispatch input(s): " + ", ".join(sorted(missing_inputs)))
            for key in sorted(REQUIRED_DISPATCH_INPUTS & set(inputs)):
                if inputs[key].get("required") != "true":
                    errors.append(f"Dispatch input {key!r} must be required.")

    issues = triggers.get("issues")
    if not isinstance(issues, dict) or "opened" not in (issues.get("types") or []):
        errors.append("The 'issues' trigger must include the 'opened' event.")

    jobs = document.get("jobs")
    if not isinstance(jobs, dict) or "develop" not in jobs:
        errors.append("Missing required 'develop' job.")

    if errors:
        return errors

    print(f"PASS: {path} parses and declares workflow_dispatch + issues(opened).")
    print("PASS: required dispatch inputs and develop job are present.")
    return []


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--workflow",
        default=".github/workflows/sridha-ai-developer.yml",
        help="Path to the AI Developer workflow YAML file.",
    )
    args = parser.parse_args()
    errors = validate(Path(args.workflow))
    if errors:
        for error in errors:
            fail(error)
        print("ACTION: fix the workflow contract before merge; do not retry dispatch yet.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
