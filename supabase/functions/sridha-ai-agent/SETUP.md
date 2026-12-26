# SRIDHA AI Agent — provider configuration

The Supabase Edge Function reads all provider credentials from Supabase Edge Function secrets. GitHub Actions secrets do **not** automatically become available in Supabase.

## Provider order

1. Gemini Flash-Lite (`GEMINI_API_KEY`, default model `gemini-3.5-flash-lite`)
2. Gemini Flash (`GEMINI_API_KEY`, default model `gemini-3.8-flash`)
3. OpenRouter Free (`OPENROUTER_API_KEY`, default model `openrouter/free`)
4. Cloudflare Workers AI (`CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`, default model `@cf/google/gemma-4-26b-a4b-it`)
5. SambaNova Preview (`SAMBANOVA_API_KEY`, default model `gpt-oss-120b`; experimental only)
6. Groq (`GROQ_API_KEY`)
7. OpenAI (`OPENAI_API_KEY`)

Optional model overrides: `GEMINI_FLASH_LITE_MODEL`, `GEMINI_FLASH_MODEL`, `OPENROUTER_MODEL`, `CLOUDFLARE_AI_MODEL`, `SAMBANOVA_MODEL`, `GROQ_MODEL`, `OPENAI_MODEL`.

Only configure secrets for providers you have chosen to use. OpenRouter's free-model catalog and rate limits can change; `openrouter/free` dynamically selects an available free model. Cloudflare Workers AI has a daily free allocation subject to account/model eligibility. SambaNova's free tier is preview-only and must not be considered a production guarantee.

## Retry and fallback policy

- Missing optional credentials: skip provider.
- HTTP 401/403/404/429: do not repeat request; continue to next provider.
- HTTP 408/425/500/502/503/504: retry once with a short bounded delay, then continue.
- Network error or request timeout: retry once, then continue.
- Invalid JSON or empty answer: continue to next provider.
- Never return provider response bodies or credentials to the browser.

The student authentication, guest access restrictions, learning-session ownership checks and message persistence remain in the Edge Function. The provider health-check workflow tests GitHub Actions secrets only; it does not prove that matching Supabase secrets exist.

## Current credential verification

No provider secret values are present in source control. Secret presence in Supabase must be verified by a safe provider-invocation check after a secret has been configured. The connected Supabase management interface does not provide a secret-listing action.
