#!/usr/bin/env python3
"""Rank test for two independent dispatch prerequisites.

The 2x2 diagonal matrix represents (a) source declares workflow_dispatch and
(b) GitHub registers the expected active workflow. Full rank 2 means both
independent prerequisites are present; rank deficiency identifies missing
evidence. This is a diagnostic gate, not proof of a live Supabase POST.
"""
from __future__ import annotations
import json, os
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

WORKFLOW_ID = "467353343"
EXPECTED_PATH = ".github/workflows/sridha-ai-developer.yml"

def rank2(m):
    a=[[float(x) for x in row] for row in m]
    rank=0
    for col in range(2):
        pivot=next((r for r in range(rank,2) if abs(a[r][col])>1e-12),None)
        if pivot is None: continue
        a[rank],a[pivot]=a[pivot],a[rank]
        p=a[rank][col]
        a[rank]=[x/p for x in a[rank]]
        for r in range(2):
            if r!=rank:
                q=a[r][col]
                a[r]=[x-q*y for x,y in zip(a[r],a[rank])]
        rank+=1
    return rank

def main():
    repo,token=os.getenv("GITHUB_REPOSITORY",""),os.getenv("GITHUB_TOKEN","")
    if not repo or not token:
        print("FAIL: missing repository or read-only API token"); return 1
    try:
        source=open(EXPECTED_PATH,encoding="utf-8").read()
    except OSError as exc:
        print(f"FAIL: cannot read workflow source: {exc}"); return 1
    source_ok=('"on":' in source or "\non:" in source) and "workflow_dispatch:" in source
    url=f"https://api.github.com/repos/{repo}/actions/workflows/{WORKFLOW_ID}"
    req=Request(url,headers={"Accept":"application/vnd.github+json","Authorization":f"Bearer {token}","X-GitHub-Api-Version":"2022-11-28"})
    try:
        with urlopen(req,timeout=20) as res: meta=json.loads(res.read().decode())
    except (HTTPError,URLError,TimeoutError,json.JSONDecodeError) as exc:
        print(f"FAIL: workflow metadata request failed ({getattr(exc,'code','network')})"); return 1
    registered_ok=meta.get("path","").lstrip("/") == EXPECTED_PATH and meta.get("state")=="active"
    matrix=[[int(source_ok),0],[0,int(registered_ok)]]
    rank=rank2(matrix); nullity=2-rank
    print("Dispatch prerequisite matrix:",matrix)
    print(f"Rank={rank}; Nullity={nullity}; required rank=2")
    print(f"Source trigger={'PASS' if source_ok else 'FAIL'}; GitHub registration={'PASS' if registered_ok else 'FAIL'}")
    if rank!=2:
        print("FAIL: rank-deficient prerequisite system; repair the missing independent condition.")
        return 1
    print("PASS: two independent dispatch prerequisites are present.")
    return 0

if __name__=="__main__": raise SystemExit(main())
