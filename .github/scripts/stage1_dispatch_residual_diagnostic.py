#!/usr/bin/env python3
"""Nullity/residual check for the dispatch run selected by Point 1.

The observation vector must independently contain the expected workflow ID,
workflow_dispatch event, and a valid run ID. The diagonal observation matrix
has full rank only when all three signals are present. It does not prove the
caller was Supabase; a correlation ID is required for cryptographic provenance.
"""
from __future__ import annotations
import json, os, sys
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

WORKFLOW_ID="467353343"

def rank3(m):
    a=[[float(x) for x in row] for row in m]; rank=0
    for col in range(3):
        pivot=next((r for r in range(rank,3) if abs(a[r][col])>1e-12),None)
        if pivot is None: continue
        a[rank],a[pivot]=a[pivot],a[rank]
        p=a[rank][col]; a[rank]=[x/p for x in a[rank]]
        for r in range(3):
            if r!=rank:
                q=a[r][col]; a[r]=[x-q*y for x,y in zip(a[r],a[rank])]
        rank+=1
    return rank

def main():
    repo=os.getenv("GITHUB_REPOSITORY",""); token=os.getenv("GITHUB_TOKEN","")
    run_id=os.getenv("DISPATCH_RUN_ID","").strip()
    if not repo or not token or not run_id.isdigit():
        print("FAIL: repository, token, or selected run ID missing"); return 1
    url=f"https://api.github.com/repos/{repo}/actions/runs/{run_id}"
    req=Request(url,headers={"Accept":"application/vnd.github+json","Authorization":f"Bearer {token}","X-GitHub-Api-Version":"2022-11-28"})
    try:
        with urlopen(req,timeout=20) as res: run=json.loads(res.read().decode())
    except (HTTPError,URLError,TimeoutError,json.JSONDecodeError) as exc:
        print(f"FAIL: run metadata request failed ({getattr(exc,'code','network')})"); return 1
    signals=[
        str(run.get("workflow_id"))==WORKFLOW_ID,
        run.get("event")=="workflow_dispatch",
        str(run.get("id","")).isdigit() and str(run.get("id"))==run_id,
    ]
    matrix=[[int(v) if i==j else 0 for j in range(3)] for i,v in enumerate(signals)]
    rank=rank3(matrix); nullity=3-rank
    residual=[0 if v else 1 for v in signals]
    print("Dispatch observation matrix:",matrix)
    print(f"Rank={rank}; Nullity={nullity}; Residual={residual}")
    if rank!=3:
        print("FAIL: dispatch observation is rank-deficient; one or more independent signals are absent.")
        return 1
    print("PASS: selected run matches workflow ID, dispatch event, and run ID.")
    print("LIMIT: this cannot distinguish Supabase dispatch from a manual GitHub dispatch without a correlation ID.")
    return 0

if __name__=="__main__": raise SystemExit(main())
