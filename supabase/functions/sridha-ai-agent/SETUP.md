# SRIDHA AI Agent setup

The AI Agent page is `ai-agent.html`. It uses Supabase Auth and the existing private `ai_learning_sessions` / `ai_learning_messages` tables. The server-side function is deployed as `sridha-ai-agent`.

## Required provider secret

The function expects `OPENAI_API_KEY` as a Supabase Edge Function secret. Never place this key in browser JavaScript, `assets/admin-config.js`, or Git.

1. Open the [Supabase Edge Function Secrets page](https://supabase.com/dashboard/project/hqeihrfdcaxwctdnlpev/functions/secrets).
2. Add secret name `OPENAI_API_KEY` and paste the OpenAI API key as its value.
3. Save. Supabase makes new secrets available to deployed functions without a redeploy.
4. Sign in to the website at `account.html`, then open `ai-agent.html` and send a test question.

## Security and behavior

- The Edge Function requires a valid Supabase user JWT (`verify_jwt: true`).
- It checks that the requested learning session belongs to the signed-in user.
- User and assistant messages are stored through the user's authenticated Supabase client and existing row-level security policies.
- The OpenAI key is read only by the Edge Function.
- The function returns a setup error until the provider secret is configured.
