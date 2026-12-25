#!/usr/bin/env python3
"""Program 3: verify a workflow_dispatch run arrived after a recorded start time."""
import json,os
from datetime import datetime,timezone
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError

WORKFLOW_ID="467353343"
def main():
    repo=os.getenv("GITHUB_REPOSITORY",""); token=os.getenv("GITHUB_TOKEN","")
    started=os.getenv("DISPATCH_CHECK_STARTED_AT","").strip()
    if not repo or not token or not started:
        print("FAIL [ARRIVAL]: repository, token, or DISPATCH_CHECK_STARTED_AT missing."); return 1
    try:
        start=datetime.fromisoformat(started.replace("Z","+00:00"))
        if start.tzinfo is None: raise ValueError("timestamp must include timezone")
    except ValueError:
        print("FAIL [ARRIVAL]: start timestamp must be ISO-8601 with timezone."); return 1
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
        if created>=start: candidates.append(run)
    if not candidates:
        print(f"FAIL [ARRIVAL]: no workflow_dispatch run found after {started}.")
        print("ACTION: check the Supabase Edge Function dispatch response and its logs for HTTP 403/422.")
        return 1
    run=max(candidates,key=lambda item:item["created_at"])
    print("PASS [ARRIVAL]: GitHub received a workflow_dispatch run after the check start.")
    print(f"Run ID: {run.get('id')} | Status: {run.get('status')} | Conclusion: {run.get('conclusion') or 'pending'}")
    print(f"Run URL: {run.get('html_url','unavailable')}")
    print("LIMIT: timestamp/event evidence does not cryptographically prove Supabase was the caller.")
    with open(os.environ["GITHUB_OUTPUT"],"a",encoding="utf-8") as output:
        output.write(f"run_id={run.get('id')}\n")
    return 0
if __name__=="__main__": raise SystemExit(main())
