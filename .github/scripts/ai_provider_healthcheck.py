#!/usr/bin/env python3
"""Read-only smoke test for configured AI providers. Never edits repository files."""
import json
import os
import sys
import time
import urllib.error
import urllib.request

PROVIDERS = [
    ("Groq", "https://api.groq.com/openai/v1/chat/completions",
     os.getenv("GROQ_API_KEY", "").strip(), os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")),
    ("OpenAI", "https://api.openai.com/v1/chat/completions",
     os.getenv("OPENAI_API_KEY", "").strip(), "gpt-4.1-mini"),
    ("Gemini Flash", "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
     os.getenv("GEMINI_API_KEY", "").strip(), "gemini-3.8-flash"),
    ("Gemini Flash-Lite", "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
     os.getenv("GEMINI_API_KEY", "").strip(), "gemini-3.5-flash-lite"),
]

def check(name, url, key, model):
    if not key:
        return "SKIPPED", "secret not configured"
    payload = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": "Reply with exactly: OK"}],
        "max_completion_tokens": 8,
        "stream": False,
    }).encode()
    req = urllib.request.Request(
        url, data=payload,
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
    )
    last = "unknown error"
    for attempt in range(2):
        try:
            with urllib.request.urlopen(req, timeout=35) as response:
                data = json.loads(response.read())
            answer = (data.get("choices", [{}])[0].get("message", {}).get("content") or "").strip()
            if not answer:
                return "FAIL", "HTTP success but empty model response"
            return "PASS", "API responded successfully"
        except urllib.error.HTTPError as exc:
            detail = exc.read(500).decode(errors="replace")
            last = f"HTTP {exc.code}: {detail}"
            if exc.code in (500, 502, 503, 504) and attempt == 0:
                time.sleep(5)
                continue
            return "FAIL", last
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last = f"network/timeout: {getattr(exc, 'reason', exc)}"
            if attempt == 0:
                time.sleep(3)
                continue
            return "FAIL", last
    return "FAIL", last

def main():
    results = []
    for provider in PROVIDERS:
        name, _, key, model = provider
        status, detail = check(*provider)
        print(f"{name}: {status} — {detail}")
        results.append((name, model, status, detail))
    lines = ["## SRIDHA AI provider health check", "", "| Provider | Model | Result | Details |", "|---|---|---|---|"]
    for name, model, status, detail in results:
        safe = detail.replace("|", "/").replace("\n", " ")
        lines.append(f"| {name} | {model} | {status} | {safe} |")
    passed = sum(1 for _, _, status, _ in results if status == "PASS")
    lines += ["", f"**Available providers: {passed}/{len(results)}**", "",
              "This is a read-only API smoke test. It does not modify files, create branches, or open PRs."]
    summary = os.getenv("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as out:
            out.write("\n".join(lines) + "\n")
    if passed == 0:
        sys.exit(1)

if __name__ == "__main__":
    main()
