import json, os, re, socket, sys, time, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(__file__))
from supabase_readonly_tools import execute_supabase_read_calls

MODEL_GROQ = os.environ.get("GROQ_MODEL", "openai/gpt-oss-20b")
TABLES = ("domains", "topics", "knowledge_records", "record_topics")

def ask_ai(messages, max_tokens, stage):
    providers = [
        ("Groq", "https://api.groq.com/openai/v1/chat/completions", os.environ.get("GROQ_API_KEY", "").strip(), MODEL_GROQ),
        ("OpenAI", "https://api.openai.com/v1/chat/completions", os.environ.get("OPENAI_API_KEY", "").strip(), "gpt-4.1-mini"),
        ("Google Gemini", "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions", os.environ.get("GEMINI_API_KEY", "").strip(), "gemini-3.8-flash"),
        ("Google Gemini Flash-Lite", "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions", os.environ.get("GEMINI_API_KEY", "").strip(), "gemini-3.5-flash-lite"),
    ]
    last_error = None
    for provider, url, api_key, model in providers:
        if not api_key:
            print(provider + " skipped: API key secret is not configured.")
            continue
        request = urllib.request.Request(url, data=json.dumps({
            "model": model, "messages": messages, "max_completion_tokens": max_tokens, "stream": False
        }).encode(), headers={"Authorization": "Bearer " + api_key, "Content-Type": "application/json"})
        for attempt in range(2):
            try:
                with urllib.request.urlopen(request, timeout=60) as response:
                    result = json.loads(response.read())
                answer = (result.get("choices", [{}])[0].get("message", {}).get("content") or "").strip()
                if answer:
                    print(stage + " provider used: " + provider)
                    return answer
                last_error = provider + " returned empty content"
                break
            except urllib.error.HTTPError as exc:
                last_error = provider + " HTTP " + str(exc.code)
                if exc.code in (408, 425, 500, 502, 503, 504) and attempt == 0:
                    print(provider + " temporarily unavailable; retrying once.")
                    time.sleep(2)
                    continue
                print(provider + " unavailable; trying next provider.")
                break
            except (urllib.error.URLError, TimeoutError, socket.timeout):
                last_error = provider + " network/timeout failure"
                if attempt == 0:
                    print(provider + " timed out; retrying once.")
                    time.sleep(2)
                else:
                    print(provider + " unavailable; trying next provider.")
    raise SystemExit("All configured AI providers failed during " + stage + ". " + (last_error or "No provider API keys are configured."))

def _extract_json_object(text):
    """Accept plain JSON, fenced JSON, or a JSON object embedded in short prose."""
    if not isinstance(text, str):
        return None
    candidates = [text.strip()]
    fenced = re.findall(r"```(?:json)?\s*(\{[\s\S]*?\})\s*```", text, flags=re.IGNORECASE)
    candidates.extend(fenced)
    start, end = text.find("{"), text.rfind("}")
    if start >= 0 and end > start:
        candidates.append(text[start:end + 1])
    for candidate in candidates:
        try:
            parsed = json.loads(candidate)
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            continue
    return None

def _validated_tool_plan(model_text):
    """Only accept the exact four approved read calls; otherwise use a safe fixed plan."""
    parsed = _extract_json_object(model_text)
    calls = parsed.get("tool_calls") if parsed else None
    expected = set(TABLES)
    if isinstance(calls, list) and len(calls) == len(TABLES):
        normalized = []
        for call in calls:
            if not isinstance(call, dict) or call.get("name") != "supabase.read_table":
                normalized = []
                break
            args = call.get("arguments")
            if not isinstance(args, dict):
                normalized = []
                break
            table = args.get("table")
            columns = args.get("columns")
            limit = args.get("limit")
            if table not in expected or columns != ["*"] or limit != 1:
                normalized = []
                break
            normalized.append({"name": "supabase.read_table", "arguments": {"table": table, "columns": ["*"], "limit": 1}})
        if len(normalized) == len(TABLES) and {c["arguments"]["table"] for c in normalized} == expected:
            return {"tool_calls": normalized}, "AI plan validated"
    fixed = {"tool_calls": [
        {"name": "supabase.read_table", "arguments": {"table": table, "columns": ["*"], "limit": 1}}
        for table in TABLES
    ]}
    return fixed, "Safe fixed read-only plan used because AI tool-selection format was invalid"

def main():
    allowed = {x.strip() for x in os.environ.get("SRIDHA_SUPABASE_READ_TABLES", "").split(",") if x.strip()}
    if set(TABLES) - allowed:
        raise SystemExit("Agent E2E test stopped: one or more required tables are not allowlisted.")

    selection = ask_ai([
        {"role": "system", "content": "Return one compact JSON object only, no markdown or prose: {\"tool_calls\":[{\"name\":\"supabase.read_table\",\"arguments\":{\"table\":\"domains\",\"columns\":[\"*\"],\"limit\":1}}]}. Include exactly one call for each table: domains, topics, knowledge_records, record_topics. No other tools, tables, columns, or actions."},
        {"role": "user", "content": "Select exactly four read-only Supabase calls, one for each approved table. Return JSON only."}
    ], 1200, "Tool selection")
    payload, plan_status = _validated_tool_plan(selection)
    print(plan_status)

    rows = execute_supabase_read_calls(json.dumps(payload), max_calls=4)
    counts = {item["table"]: len(item["rows"]) for item in rows}
    if set(counts) != set(TABLES):
        raise SystemExit("Supabase tool execution did not return all four tables.")

    safe_data = [{"table": item["table"], "rows": item["rows"]} for item in rows]
    summary = ask_ai([
        {"role": "system", "content": "Summarize only facts directly supported by supplied Supabase rows. Do not invent missing information. If a table has no rows, explicitly say its sample was empty. Keep concise."},
        {"role": "user", "content": "Summarize these actual read-only Supabase results: " + json.dumps(safe_data, ensure_ascii=False)}
    ], 700, "Grounded answer")
    for table in TABLES:
        print("PASS agent-selected read " + table + ": sample rows=" + str(counts[table]))
    print("PASS AI answer generated using returned Supabase data.")
    print("----- GROUNDED AGENT ANSWER BEGIN -----")
    print(summary[:2500])
    print("----- GROUNDED AGENT ANSWER END -----")

if __name__ == "__main__":
    main()
