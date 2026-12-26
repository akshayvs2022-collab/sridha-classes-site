import json
import re
import urllib.error
import urllib.request
from pathlib import Path

CONFIG_PATH = Path("assets/admin-config.js")
SITE_ORIGIN = "https://akshayvs2022-collab.github.io"
PAGE_URL = SITE_ORIGIN + "/sridha-classes-site/ai-agent.html"
TEST_QUESTION = "Reply briefly in English: confirm that the SRIDHA Classes AI study assistant is responding."

def read_frontend_config():
    source = CONFIG_PATH.read_text(encoding="utf-8")
    url = re.search(r'SUPABASE_URL:\\s*"([^"]+)"', source)
    key = re.search(r'SUPABASE_ANON_KEY:\\s*"([^"]+)"', source)
    if not url or not key:
        raise SystemExit("Live smoke test could not read the public Supabase configuration from assets/admin-config.js.")
    return url.group(1).rstrip("/"), key.group(1)

def main():
    supabase_url, publishable_key = read_frontend_config()
    endpoint = supabase_url + "/functions/v1/sridha-ai-agent"
    payload = json.dumps({
        "guest": True,
        "message": TEST_QUESTION,
        "history": []
    }).encode("utf-8")
    request = urllib.request.Request(
        endpoint,
        data=payload,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "apikey": publishable_key,
            "Origin": SITE_ORIGIN,
            "Referer": PAGE_URL,
            "Cache-Control": "no-store",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=70) as response:
            status = response.status
            raw = response.read()
    except urllib.error.HTTPError as exc:
        # Never print provider response bodies or credentials into Actions logs.
        raise SystemExit("Live website AI request failed with HTTP " + str(exc.code) + ". Check Supabase Edge Function logs and provider configuration.")
    except Exception as exc:
        raise SystemExit("Live website AI request failed at transport level (" + type(exc).__name__ + ").")

    if status != 200:
        raise SystemExit("Live website AI request returned unexpected HTTP " + str(status) + ".")
    try:
        result = json.loads(raw)
    except json.JSONDecodeError:
        raise SystemExit("Live website AI endpoint returned invalid JSON.")
    answer = result.get("answer") if isinstance(result, dict) else None
    if not isinstance(answer, str) or not answer.strip():
        raise SystemExit("Live website AI endpoint returned no answer.")
    if result.get("guest") is not True:
        raise SystemExit("Live website AI endpoint response did not confirm guest mode.")

    print("PASS: Live SRIDHA website guest request reached the production sridha-ai-agent Edge Function.")
    print("PASS: Request used the same endpoint, publishable key, Origin header, and guest payload as ai-agent.html.")
    print("PASS: Production Edge Function returned HTTP 200 and a non-empty AI answer.")
    print("PASS: No learner account, learning session, or database write was used by this smoke test.")
    print("AI answer length: " + str(len(answer.strip())) + " characters (answer content omitted).")

if __name__ == "__main__":
    main()
