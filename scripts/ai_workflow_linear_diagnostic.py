#!/usr/bin/env python3
"""Linear-algebra diagnostic for the SRIDHA AI workflow contract.

This is a structural diagnostic, not a proof that GitHub's live dispatch API
will accept a workflow. It uses a binary incidence matrix, Gaussian-elimination
rank, and a residual vector to expose missing or dependent checks.
"""
from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

import yaml

COLUMNS = ("yaml_parse", "dispatch_trigger", "issue_trigger", "inputs", "job", "permissions")
REQUIRED_INPUTS = ("mode", "task")


def matrix_rank(matrix: list[list[int]]) -> int:
    """Return rank over the rational numbers using Gaussian elimination."""
    if not matrix:
        return 0
    a = [[float(value) for value in row] for row in matrix]
    rows, cols = len(a), len(a[0])
    rank = pivot_row = 0
    for col in range(cols):
        pivot = next((r for r in range(pivot_row, rows) if abs(a[r][col]) > 1e-12), None)
        if pivot is None:
            continue
        a[pivot_row], a[pivot] = a[pivot], a[pivot_row]
        scale = a[pivot_row][col]
        a[pivot_row] = [v / scale for v in a[pivot_row]]
        for r in range(rows):
            if r != pivot_row and abs(a[r][col]) > 1e-12:
                factor = a[r][col]
                a[r] = [x - factor * y for x, y in zip(a[r], a[pivot_row])]
        rank += 1
        pivot_row += 1
        if pivot_row == rows:
            break
    return rank


def inspect(path: Path) -> tuple[list[str], list[list[int]], list[int]]:
    errors: list[str] = []
    checks: list[tuple[str, bool, int]] = []
    try:
        doc: Any = yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.BaseLoader)
    except (OSError, yaml.YAMLError) as exc:
        return [f"Cannot parse workflow YAML: {exc}"], [], []

    if not isinstance(doc, dict):
        return ["Workflow root is not a mapping."], [], []

    triggers = doc.get("on") or {}
    jobs = doc.get("jobs") or {}
    dispatch = triggers.get("workflow_dispatch") if isinstance(triggers, dict) else None
    inputs = dispatch.get("inputs") if isinstance(dispatch, dict) else {}
    permissions = doc.get("permissions") or {}

    checks = [
        ("YAML parsed", True, 0),
        ("workflow_dispatch exists", isinstance(dispatch, dict), 1),
        ("issues.opened exists", isinstance(triggers, dict) and isinstance(triggers.get("issues"), dict)
         and "opened" in (triggers.get("issues", {}).get("types") or []), 2),
        ("required inputs mode/task exist", isinstance(inputs, dict)
         and all(k in inputs and inputs[k].get("required") == "true" for k in REQUIRED_INPUTS), 3),
        ("develop job exists", isinstance(jobs, dict) and "develop" in jobs, 4),
        ("write permissions declared", isinstance(permissions, dict)
         and all(permissions.get(k) == "write" for k in ("contents", "issues", "pull-requests")), 5),
    ]
    incidence: list[list[int]] = []
    state: list[int] = []
    for label, passed, col in checks:
        row = [0] * len(COLUMNS)
        row[col] = 1
        incidence.append(row)
        state.append(1 if passed else 0)
        if not passed:
            errors.append(label)
    return errors, incidence, state


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workflow", default=".github/workflows/sridha-ai-developer.yml")
    args = parser.parse_args()
    errors, matrix, state = inspect(Path(args.workflow))
    if not matrix:
        print("FAIL: no structural matrix could be built.")
        return 1

    rank = matrix_rank(matrix)
    residual = [1 - value for value in state]
    print("Linear-algebra workflow diagnostic")
    print(f"Checks: {len(state)} | Passed: {sum(state)} | Failed: {sum(residual)}")
    print(f"Incidence matrix shape: {len(matrix)} x {len(COLUMNS)}")
    print(f"Matrix rank: {rank}")
    print(f"Residual vector: {residual}")
    if errors:
        print("FAIL: " + "; ".join(errors))
        print("ACTION: repair failed structural constraints before testing live dispatch.")
        return 1
    print("PASS: all structural constraints are satisfied.")
    print("LIMIT: matrix rank does not establish GitHub API acceptance or runner availability.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
