#!/usr/bin/env python3
"""Program 1: validate the dispatch workflow's source contract."""
from pathlib import Path
import sys
import yaml

PATH=Path(".github/workflows/sridha-ai-developer.yml")
REQUIRED={"mode","task","issue_number"}

def main():
    try:
        doc=yaml.load(PATH.read_text(encoding="utf-8"),Loader=yaml.BaseLoader)
    except (OSError,yaml.YAMLError) as exc:
        print(f"FAIL [CONTRACT]: workflow YAML invalid/unreadable: {exc}"); return 1
    if not isinstance(doc,dict):
        print("FAIL [CONTRACT]: YAML root is not a mapping."); return 1
    triggers=doc.get("on")
    if not isinstance(triggers,dict):
        print("FAIL [CONTRACT]: top-level on trigger map missing."); return 1
    dispatch=triggers.get("workflow_dispatch")
    if not isinstance(dispatch,dict):
        print("FAIL [CONTRACT]: workflow_dispatch trigger missing."); return 1
    inputs=dispatch.get("inputs") or {}
    missing=REQUIRED-set(inputs)
    if missing:
        print("FAIL [CONTRACT]: missing dispatch inputs: "+", ".join(sorted(missing))); return 1
    for name in ("mode","task"):
        if inputs[name].get("required")!="true":
            print(f"FAIL [CONTRACT]: required input {name!r} is not marked required."); return 1
    if not isinstance(doc.get("jobs"),dict) or "develop" not in doc["jobs"]:
        print("FAIL [CONTRACT]: develop job missing."); return 1
    print("PASS [CONTRACT]: YAML, workflow_dispatch, required inputs, and develop job are valid.")
    return 0
if __name__=="__main__": raise SystemExit(main())
