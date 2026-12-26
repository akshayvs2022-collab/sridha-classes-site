import json
import re
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

CONFIG_PATH = Path("assets/admin-config.js")
FUNCTION_PATH = Path("supabase/functions/sridha-ai-agent/index.ts")
TABLES = ("ai_learning_sessions", "ai_learning_messages")


def config():
    source = CONFIG_PATH.read_text(encoding="utf-8")
    url = re.search(r'SUPABASE_URL:\\s*"([^"]+)"', source)
    key = re.search(r'SUPABASE_ANON_KEY:\\s*"([^"]+)"', source)
    if not url or not key:
        raise SystemExit("Isolation test could not read public Supabase configuration.")
    return url.group(1).rstrip("/"), key.group(1)


def assert_server_ownership_contract():
    source = FUNCTION_PATH.read_text(encoding="utf-8")
    required = (
        'if (body.guest === true)',
        'if (origin !== "https://akshayvs2022-collab.github.io")',
        'supabase.auth.getUser()',
        '.eq("id", sessionId).eq("user_id", userData.user.id)',
        '.eq("session_id", sessionId).eq("user_id", userData.user.id)',
        'user_id: userData.user.id, role: "user"',
        'user_id: userData.user.id, role: "assistant"',
    )
    missing = [fragment for fragment in required if fragment not in source]
    if missing:
        raise SystemExit("Session isolation contract missing required ownership guard(s): " + str(len(missing)))
    guest_start = source.index('if (body.guest === true)')
    auth_start = source.index('const authHeader = req.headers.get("Authorization")')
    if guest_start > auth_start:
        raise SystemExit("Guest handling must remain separate from the authenticated session flow.")
    guest_branch = source[guest_start:auth_start]
    if "ai_learning_sessions" in guest_branch or "ai_learning_messages" in guest_branch:
        raise SystemExit("Guest branch must not access learner session/message tables.")
    print("PASS: source contract enforces JWT identity and user_id ownership for sessions and messages.")
    print("PASS: guest branch is origin-restricted and does not access learner persistence tables.")


def anonymous_table_check(base_url, publishable_key, table):
    query = urllib.parse.urlencode({"select": "id", "limit": "1"})
    request = urllib.request.Request(
        base_url + "/rest/v1/" + table + "?" + query,
        headers={"apikey": publishable_key, "Accept": "application/json"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            if response.status != 200:
                raise SystemExit("Anonymous isolation check returned unexpected HTTP status for " + table)
            rows = json.loads(response.read())
    except urllib.error.HTTPError as exc:
        if exc.code in (401, 403):
            print("PASS: anonymous access denied for " + table + " (HTTP " + str(exc.code) + ").")
            return
        raise SystemExit("Anonymous isolation check failed for " + table + " (HTTP " + str(exc.code) + ").")
    except Exception as exc:
        raise SystemExit("Anonymous isolation check failed for " + table + " (" + type(exc).__name__ + ").")
    if not isinstance(rows, list) or rows:
        raise SystemExit("FAIL: anonymous role can read rows from " + table + ".")
    print("PASS: anonymous role receives zero rows from " + table + ".")


def main():
    base_url, publishable_key = config()
    assert_server_ownership_contract()
    for table in TABLES:
        anonymous_table_check(base_url, publishable_key, table)
    print("PASS: guest and unauthenticated session-isolation checks completed; no data was modified.")


if __name__ == "__main__":
    main()
