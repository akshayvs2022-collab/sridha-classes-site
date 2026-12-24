# SRIDHA AI Developer setup

The workflow `.github/workflows/sridha-ai-developer.yml` creates a proposed website change on a separate branch and opens a pull request. It does **not** merge or deploy changes.

## One-time setup

1. Open the repository on GitHub.
2. Go to **Settings → Secrets and variables → Actions → New repository secret**.
3. Create a secret named exactly `OPENAI_API_KEY` and paste your OpenAI API key into the secret value. Never put the key in website files, chat messages, or commits.
4. Open **Actions → SRIDHA AI Developer (review before deploy) → Run workflow**.
5. Enter one focused website task and run it.

## Review and publish

- Open the pull request created by the workflow.
- Review the changed files and the automated checks.
- Merge only after you approve the changes. The normal GitHub Pages deployment then publishes the approved `main` branch.

## Current guardrails

- Only website `.html`, `.css`, `.js`, `.md`, and `.svg` files may be changed by the AI patch generator.
- The AI cannot change workflows, Supabase functions, database migrations, secrets, or deployment configuration.
- Every task runs against `main` and proposes a separate branch.
- No automatic merge or deployment is configured.
- Keep the API key private. API usage may incur charges under your OpenAI API account.
