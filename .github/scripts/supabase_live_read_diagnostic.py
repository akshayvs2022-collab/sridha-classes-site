import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from supabase_readonly_tools import execute_supabase_read_calls

TABLES = ("domains", "topics", "knowledge_records", "record_topics")

def main():
    allowed = {item.strip() for item in os.environ.get("SRIDHA_SUPABASE_READ_TABLES", "").split(",") if item.strip()}
    missing = [table for table in TABLES if table not in allowed]
    if missing:
        raise SystemExit("Diagnostic stopped: required tables are not in the explicit allowlist: " + ", ".join(missing))
    calls = {"tool_calls": [
        {"name": "supabase.read_table", "arguments": {"table": table, "columns": ["*"], "limit": 1}}
        for table in TABLES
    ]}
    rows = execute_supabase_read_calls(json.dumps(calls), max_calls=4)
    checked = {item["table"]: len(item["rows"]) for item in rows}
    if set(checked) != set(TABLES):
        raise SystemExit("Diagnostic incomplete: not all four tables returned a valid read response.")
    for table in TABLES:
        print("PASS " + table + ": SELECT permitted; sample rows returned=" + str(checked[table]))
    print("PASS Supabase read-only connectivity and four-table RLS diagnostic.")
if __name__ == "__main__":
    main()
