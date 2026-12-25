#!/usr/bin/env python3
"""Program 3: verify a recent workflow_dispatch run is visible to GitHub Actions."""
import json,os
from datetime import datetime,timedelta,timezone
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError
WORKFLOW_ID="467353343"
def main():
    repo=os.getenv("GITHUB_REPOSITORY",""); token=os.getenv("GITHUB_TOKEN","")
    try:
        with open(os.getenv("GITHUB_EVENT_PATH",""),encoding="utf-8") as f:
            minutes=int((json.load(f).get("inputs") or {}).get("lookback_minutes","30"))
        if not 1<=minutes<=180: raise ValueError("lookback must be 1..180")
    except (OSError,ValueError,json.JSONDecodeError) as exc:
        print(f"FAIL [ARRIVAL]: invalid lookback input ({exc})."); return 1
    if not repo or not token:
        print("FAIL [ARRIVAL]: repository or token unavailable."); return 1
    cutoff=datetime.now(timezone.utc)-timedelta(minutes=minutes)
    url=f"https://api.github.com/repos/{repo}/actions/workflows/{WORKFLOW_ID}/runs?event=workflow_dispatch&per_page=50"
    req=Request(url,headers={"Accept":"application/vnd.github+json","Authorization":f"Bearer {token}","X-GitHub-Api-Version":"2022-11-28"})
    try:
        with urlopen(req,timeout=20) as response: data=json.loads(response.read().decode())
    except HTTPError as exc:
        print(f"FAIL [ARRIVAL]: GitHub runs API returned HTTP {exc.code}."); return 1
    except (URLError,TimeoutError,json.JSONDecodeError) as exc:
        print(f"FAIL [ARRIVAL]: GitHub runs API request failed: {type(exc).__name__}."); return 1
    candidates=[]
    for run in data.get("workflow_runs",[]):
        try: created=datetime.fromisoformat(run["created_at"].replace("Z","+00:00"))
        except (KeyError,ValueError,TypeError): continue
        if created>=cutoff: candidates.append(run)
    if not candidates:
        print(f"FAIL [ARRIVAL]: no workflow_dispatch run found in the last {minutes} minutes.")
        print("ACTION: submit the website task first, then run this diagnostic immediately.")
        print("If still failing, inspect Supabase Edge Function logs for GitHub HTTP 403/422.")
        return 1
    run=max(candidates,key=lambda item:item["created_at"])
    print("PASS [ARRIVAL]: a recent workflow_dispatch run is visible in GitHub Actions.")
    print(f"Run ID: {run.get('id')} | Status: {run.get('status')} | Conclusion: {run.get('conclusion') or 'pending'}")
    print(f"Run URL: {run.get('html_url','unavailable')}")
    print("LIMIT: event/time evidence alone cannot prove Supabase was the caller.")
    with open(os.environ["GITHUB_OUTPUT"],"a",encoding="utf-8") as output: output.write(f"run_id={run.get('id')}\n")
    return 0
if __name__=="__main__": raise SystemExit(main())
