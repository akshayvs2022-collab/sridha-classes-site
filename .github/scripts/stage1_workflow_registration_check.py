#!/usr/bin/env python3
"""Program 2: compare the registered GitHub workflow with the expected source path."""
import json, os
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError

WORKFLOW_ID="467353343"
EXPECTED_PATH=".github/workflows/sridha-ai-developer.yml"
def main():
    repo=os.getenv("GITHUB_REPOSITORY",""); token=os.getenv("GITHUB_TOKEN","")
    if not repo or not token:
        print("FAIL [REGISTRATION]: GITHUB_REPOSITORY/GITHUB_TOKEN unavailable."); return 1
    url=f"https://api.github.com/repos/{repo}/actions/workflows/{WORKFLOW_ID}"
    req=Request(url,headers={"Accept":"application/vnd.github+json","Authorization":f"Bearer {token}","X-GitHub-Api-Version":"2022-11-28"})
    try:
        with urlopen(req,timeout=20) as response: data=json.loads(response.read().decode())
    except HTTPError as exc:
        print(f"FAIL [REGISTRATION]: GitHub API returned HTTP {exc.code}. Check token Actions read access and repository access."); return 1
    except (URLError,TimeoutError,json.JSONDecodeError) as exc:
        print(f"FAIL [REGISTRATION]: GitHub API request failed: {type(exc).__name__}."); return 1
    path=data.get("path","").lstrip("/")
    state=data.get("state")
    if path!=EXPECTED_PATH:
        print(f"FAIL [REGISTRATION]: workflow ID {WORKFLOW_ID} points to {path!r}, expected {EXPECTED_PATH!r}."); return 1
    if state!="active":
        print(f"FAIL [REGISTRATION]: registered workflow state is {state!r}, expected 'active'."); return 1
    print(f"PASS [REGISTRATION]: workflow {WORKFLOW_ID} is active at {path}.")
    return 0
if __name__=="__main__": raise SystemExit(main())
