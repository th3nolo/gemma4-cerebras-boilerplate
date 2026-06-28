# AGENTS.md — Gemma 4 on Cerebras

Guide for any AI agent working in this repo. This is a boilerplate to **prove a Cerebras API
key works**, check whether **`gemma-4-31b`** is live on the account, and **build on it** from
any language. Facts below were verified against the live API on 2026-06-28.

## TL;DR for an agent
- Endpoint is **OpenAI-compatible**. Base URL `https://api.cerebras.ai/v1`, auth `Authorization: Bearer $CEREBRAS_API_KEY`.
- Read the key from the **`CEREBRAS_API_KEY`** env var. Never hardcode or commit a key. `config.js` and `.env` are gitignored.
- **`gemma-4-31b` is preview / "coming soon"** — a call returns `404 model_not_found` until it's enabled on the account.
- To check access cheaply (0 tokens): `GET /v1/models` → access == `gemma-4-31b` is in `data[].id`.
- Models that work today on most accounts: **`gpt-oss-120b`** (production), **`zai-glm-4.7`** (preview).

## API quick reference
| Thing | Value |
|---|---|
| Base URL | `https://api.cerebras.ai/v1` |
| Auth header | `Authorization: Bearer $CEREBRAS_API_KEY` (+ `Content-Type: application/json` on POST) |
| Env var | `CEREBRAS_API_KEY` (official SDKs auto-read it) |
| Chat | `POST /v1/chat/completions` (add `"stream": true` for SSE) |
| Legacy completions | `POST /v1/completions` |
| List models (auth) | `GET /v1/models` → `{object:"list", data:[{id,...}]}`; 200 valid key, 401 invalid |
| Public catalog (no key) | `GET https://api.cerebras.ai/public/v1/models` (`?format=openrouter|huggingface`) |

Minimal request body: `{"model":"gpt-oss-120b","messages":[{"role":"user","content":"Hello!"}]}`

## Models
| Model ID | Status | Speed | Context (free/paid) | Price /M tok (in/out) | Notes |
|---|---|---|---|---|---|
| `gemma-4-31b` | **preview / coming soon** | ~1850 t/s | 65k / 131k | not yet priced | text+image in, text out; image only on chat endpoint; tools + parallel tools + structured outputs (`strict:true`) + streaming + prompt caching; reasoning OFF by default (`reasoning_effort`). HF: `google/gemma-4-31B-it` |
| `gpt-oss-120b` | production | ~3000 t/s | 131k | $0.35 / $0.75 | reasoning model (harmony); tools, json_mode, structured outputs |
| `zai-glm-4.7` | preview | ~1000 t/s | — | $2.25 / $2.75 | the Z.ai / Zhipu GLM model, 355B; non-standard param `clear_thinking` |

Rate limits — Free: 5 req/min, 30k input tok/min, 1M tok/day. Pay-as-you-go: 300 req/min, 500k input tok/min.

## Gotchas an agent WILL hit (read these)
1. **`gemma-4-31b` → `404 model_not_found`** until it's live on the account. That's "not yet," not a broken key. Distinguish from `401` (bad key) and `403` (no key sent).
2. **Reasoning models return text in `message.reasoning`, not `message.content`, until they finish thinking.** `gpt-oss-120b` and `zai-glm-4.7` are reasoning models. With a small `max_tokens` you get only `reasoning` and an empty `content`. Give enough `max_tokens` (≥200) and/or control depth with `reasoning_effort`. When streaming, the field is `delta.reasoning`.
3. **Cloudflare blocks default library User-Agents.** A request with no UA or `Python-urllib/*` gets `403` with body `error code: 1010`. Set any normal `User-Agent` header. `curl` and browsers are fine; bare `urllib`/`requests`-without-UA are not. (See `watch.py` — it sets a UA for exactly this reason.)
4. **CORS is open.** `/v1/*` returns `Access-Control-Allow-Origin: *` on both preflight and responses, and allows the `authorization` header, so a browser `fetch()` from a static file works directly with no proxy (`index.html` relies on this). Do **not** use `credentials:'include'` (wildcard ACAO would be rejected). Never ship a real key in client-side code.
5. **Non-standard params** (e.g. `clear_thinking` for GLM): with the OpenAI SDK pass them via `extra_body`; with the Cerebras SDK pass them directly.
6. **Speed metrics** live in the response `time_info` block: `queue_time`, `prompt_time`, `completion_time`, `total_time`. Server tokens/sec = `usage.completion_tokens / time_info.completion_time`.

## Repo map
| Path | What it is | Run |
|---|---|---|
| `index.html` | Self-contained in-browser access probe (no build, no server) | open it, or `python3 -m http.server 3000 --bind 127.0.0.1` |
| `probe.sh` | curl-only terminal probe (key → gemma-4-31b → live inference) | `export CEREBRAS_API_KEY=…; ./probe.sh` |
| `watch.py` | Zero-dep poller + status API; loop until `gemma-4-31b` access lands | `python watch.py --serve` / `--once` / `--loop` |
| `main.py` | Minimal OpenAI-compatible CLI starter | `python main.py "your prompt"` |
| `examples/` | Drop-in configs: Python, TypeScript, Go, Rust, Ruby, PHP, cURL | see `examples/README.md` |
| `config.example.js` | Browser key injection without hardcoding (copy to gitignored `config.js`) | |

## Env vars
- `CEREBRAS_API_KEY` (required) — your `csk-…` key.
- `CEREBRAS_MODEL` (optional) — default model id; examples honor it. Use `gpt-oss-120b` to run before Gemma 4 is live.
- `CEREBRAS_BASE_URL` (optional) — defaults to `https://api.cerebras.ai/v1`.

## Conventions
- Keys come from the environment (or are pasted at runtime in the browser). No key is ever stored in the repo.
- `config.js`, `.env` are gitignored. Commit author should be a GitHub noreply email, not a personal one.
- When adding a language example: only the **base URL** and the **key env var** change vs. normal OpenAI usage; keep the model id `gemma-4-31b` with a `CEREBRAS_MODEL` fallback.

## Official docs
- Quickstart: https://inference-docs.cerebras.ai/quickstart
- OpenAI compatibility: https://inference-docs.cerebras.ai/resources/openai
- Model catalog: https://inference-docs.cerebras.ai/models/overview
- gemma-4-31b: https://inference-docs.cerebras.ai/models/gemma-4-31b
- Public models API: https://inference-docs.cerebras.ai/api-reference/models
- Get a key: https://cloud.cerebras.ai
