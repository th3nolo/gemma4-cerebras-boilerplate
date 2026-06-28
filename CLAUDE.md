# CLAUDE.md

Project guide for Claude Code (and any agent that reads `CLAUDE.md`). The full, language-agnostic
reference lives in `AGENTS.md` and is imported below.

@AGENTS.md

## Rules for this repo
- Read the Cerebras key from the `CEREBRAS_API_KEY` env var only. Never hardcode or commit a key. `config.js` and `.env` are gitignored.
- `gemma-4-31b` is preview/"coming soon" — expect `404 model_not_found` until it's enabled on the account; that is "not yet," not a failure.
- `gpt-oss-120b` and `zai-glm-4.7` are reasoning models: text arrives in `message.reasoning` until they answer — give enough `max_tokens`.
- Cerebras sits behind Cloudflare: any non-browser HTTP client must send a normal `User-Agent` or it gets `403 error 1010`.
- Verify changes against the live API the cheap way: `./probe.sh` or `python watch.py --once` (uses 0 tokens; checks `GET /v1/models`).
