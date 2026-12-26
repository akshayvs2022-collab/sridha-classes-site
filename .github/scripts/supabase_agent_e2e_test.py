import json
import os
import sys
import urllib.request
import urllib.error

sys.path.insert(0, os.path.dirname(__file__))
from supabase_readonly_tools import execute_supabase_read_calls

API_KEY = os.environ.get("GROQ_API_KEY", "").strip()
MODEL = os.environ.get("GROQ_MODEL", "openai/gpt-oss-20b")
TABLES = ("domains", "topics", "knowledge_records", "record_topics")
URL = "https://api.groq.com/openai/v1/chat/completions"

def ask_groq(messages, max_tokens):
    if not API_KEY:
        raise SystemExit("GROQ_API_KEY is missing; agent E2E test cannot run.")
    payload = json.dumps({
        "model": MODEL,
        "messages": messages,
        "max_completion_tokens": max_tokens,
        "stream": False
    }).encode()
    request = urllib.request.Request(
        URL, data=payload,
        headers={"Authorization": "Bearer " + API_KEY, "Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            result = json.loads(response.read())
    except urllib.error.HTTPError as exc:
        raise SystemExit("Groq agent E2E request failed with HTTP " + str(exc.code))
    except (urllib.error.URLError, TimeoutError):
        raise SystemExit("Groq agent E2E request timed out.")
    answer = result.get("choices", [{}])[0].get("message", {}).get("content")
    if not isinstance(answer, str) or not answer.strip():
        raise SystemExit("Groq returned an empty response in agent E2E test.")
    return answer.strip()

def main():
    allowed = {item.strip() for item in os.environ.get("SRIDHA_SUPABASE_READ_TABLES", "").split(",") if item.strip()}
    if set(TABLES) - allowed:
        raise SystemExit("Agent E2E test stopped: one or more required tables are not allowlisted.")

    selection = ask_groq([
        {"role": "system", "content": "You are the tool-selection stage of the SRIDHA repository agent. Return JSON only: {\"tool_calls\":[...]}. You may call only supabase.read_table with arguments table, columns, limit. Select all four named tables, use columns [\"*\"] and limit 1 for each. No other tools or actions."},
        {"role": "user", "content": "Retrieve one read-only sample from each of these allowlisted knowledge tables: " + ", ".join(TABLES) + ". Return exactly four supabase.read_table calls."}
    ], 700)
    try:
        payload = json.loads(selection)
    except json.JSONDecodeError:
        raise SystemExit("Agent tool-selection response was not valid JSON.")
    calls = payload.get("tool_calls") if isinstance(payload, dict) else None
    if not isinstance(calls, list) or len(calls) != 4:
        raise SystemExit("Agent did not select exactly four Supabase read-only tool calls.")
    requested = [call.get("arguments", {}).get("table") for call in calls if isinstance(call, dict) and call.get("name") == "supabase.read_table"]
    if set(requested) != set(TABLES) or len(requested) != 4:
        raise SystemExit("Agent tool selection did not cover exactly the four allowlisted tables.")

    rows = execute_supabase_read_calls(json.dumps(payload), max_calls=4)
    counts = {item["table"]: len(item["rows"]) for item in rows}
    if set(counts) != set(TABLES):
        raise SystemExit("Supabase tool execution did not return all four tables.")

    safe_data = [{"table": item["table"], "rows": item["rows"]} for item in rows]
    summary = ask_groq([
        {"role": "system", "content": "You are the SRIDHA knowledge assistant. Summarize only facts directly supported by the supplied Supabase rows. Do not invent missing information. If a table has no rows, explicitly say its sample was empty. Keep the answer concise."},
        {"role": "user", "content": "Summarize the actual read-only Supabase results for an internal end-to-end verification. Data: " + json.dumps(safe_data, ensure_ascii=False)}
    ], 700)
    if not summary:
        raise SystemExit("Agent failed to produce an answer from fetched Supabase data.")

    for table in TABLES:
        print("PASS agent-selected read " + table + ": sample rows=" + str(counts[table]))
    print("PASS AI answer generated using returned Supabase data.")
    print("----- GROUNDED AGENT ANSWER BEGIN -----")
    print(summary[:2500])
    print("----- GROUNDED AGENT ANSWER END -----")

if __name__ == "__main__":
    main()
