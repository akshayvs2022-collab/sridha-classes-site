#!/usr/bin/env python3
"""Read-only smoke checks for configured AI providers. Never prints credentials."""
import json
import os
import sys
import time
import urllib.error
import urllib.request

TIMEOUT_SECONDS = 20
PROVIDERS = [
    {
        "name": "Gemini Flash-Lite",
        "url": "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
        "key": os.getenv("GEMINI_API_KEY", "").strip(),
        "model": "gemini-3.5-flash-lite",
        "token_field": "max_completion_tokens",
    },
    {
        "name": "Gemini Flash",
        "url": "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
        "key": os.getenv("GEMINI_API_KEY", "").strip(),
        "model": "gemini-3.8-flash",
        "token_field": "max_completion_tokens",
    },
    {
        "name": "OpenRouter Free",
        "url": "https://openrouter.ai/api/v1/chat/completions",
        "key": os.getenv("OPENROUTER_API_KEY", "").strip(),
        "model": os.getenv("OPENROUTER_MODEL", "openrouter/free").strip(),
        "token_field": "max_tokens",
        "extra_headers": {
            "HTTP-Referer": "https://akshayvs2022-collab.github.io/sridha-classes-site/",
            "X-Title": "SRIDHA CLASSES AI Agent",
        },
    },
    {
        "name": "Cloudflare Workers AI",
        "url": (
            "https://api.cloudflare.com/client/v4/accounts/"
            + os.getenv("CLOUDFLARE_ACCOUNT_ID", "").strip()
            + "/ai/v1/chat/completions"
        ),
        "key": os.getenv("CLOUDFLARE_API_TOKEN", "").strip(),
        "model": os.getenv("CLOUDFLARE_AI_MODEL", "@cf/google/gemma-4-26b-a4b-it").strip(),
        "token_field": "max_tokens",
        "requires": ("CLOUDFLARE_ACCOUNT_ID",),
    },
    {
        "name": "SambaNova Preview",
        "url": "https://api.sambanova.ai/v1/chat/completions",
        "key": os.getenv("SAMBANOVA_API_KEY", "").strip(),
        "model": os.getenv("SAMBANOVA_MODEL", "gpt-oss-120b").strip(),
        "token_field": "max_tokens",
        "experimental": True,
    },
    {
        "name": "Groq",
        "url": "https://api.groq.com/openai/v1/chat/completions",
        "key": os.getenv("GROQ_API_KEY", "").strip(),
        "model": os.getenv("GROQ_MODEL", "openai/gpt-oss-20b").strip(),
        "token_field": "max_completion_tokens",
    },
    {
        "name": "OpenAI",
        "url": "https://api.openai.com/v1/chat/completions",
        "key": os.getenv("OPENAI_API_KEY", "").strip(),
        "model": os.getenv("OPENAI_MODEL", "gpt-4.1-mini").strip(),
        "token_field": "max_completion_tokens",
    },
]


def check(provider):
    name = provider["name"]
    key = provider["key"]
    required_missing = [
        var for var in provider.get("requires", ())
        if not os.getenv(var, "").strip()
    ]
    if not key or required_missing:
        return "SKIPPED", "secret or required account identifier not configured"

    payload = {
        "model": provider["model"],
        "messages": [{"role": "user", "content": "Reply with exactly: OK"}],
        provider.get("token_field", "max_tokens"): 8,
        "stream": False,
    }
    request = urllib.request.Request(
        provider["url"],
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": "Bearer " + key,
            "Content-Type": "application/json",
            **provider.get("extra_headers", {}),
        },
        method="POST",
    )

    for attempt in range(2):
        try:
            with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
                data = json.loads(response.read())
            answer = (
                data.get("choices", [{}])[0]
                .get("message", {})
                .get("content")
            )
            if isinstance(answer, str) and answer.strip():
                return "PASS", "API responded with non-empty text"
            return "FAIL", "HTTP success but empty or unexpected response"
        except urllib.error.HTTPError as exc:
            # Do not print response bodies: they may contain account/provider details.
            if exc.code in (408, 425, 500, 502, 503, 504) and attempt == 0:
                time.sleep(1)
                continue
            return "FAIL", "HTTP " + str(exc.code)
        except (urllib.error.URLError, TimeoutError, OSError, ValueError):
            if attempt == 0:
                time.sleep(1)
                continue
            return "FAIL", "network, timeout or invalid JSON response"
    return "FAIL", "provider unavailable after bounded retry"


def main():
    results = []
    for provider in PROVIDERS:
        status, detail = check(provider)
        requirements_met = all(os.getenv(var, "").strip() for var in provider.get("requires", ()))
        model = provider["model"] if provider.get("key") and requirements_met else "not configured"
        print(f'{provider["name"]}: {status} — {detail}')
        results.append((provider["name"], model, status, detail))

    lines = [
        "## SRIDHA AI provider health check",
        "",
        "| Provider | Model | Result | Details |",
        "|---|---|---|---|",
    ]
    for name, model, status, detail in results:
        safe_model = model.replace("|", "/").replace("\n", " ")
        lines.append(
            f"| {name} | {safe_model} | {status} | {detail} |"
        )

    passed = sum(1 for _, _, status, _ in results if status == "PASS")
    configured = sum(
        1 for item in PROVIDERS
        if item["key"] and all(os.getenv(var, "").strip() for var in item.get("requires", ()))
    )
    lines += [
        "",
        f"**Available providers: {passed}/{len(results)}**",
        f"**Providers with configured credentials: {configured}/{len(results)}**",
        "",
        "Read-only smoke test; credentials and response bodies are never printed.",
        "SambaNova is marked preview/experimental and is not a production dependency.",
    ]
    summary = os.getenv("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as output:
            output.write("\n".join(lines) + "\n")
    if passed == 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
