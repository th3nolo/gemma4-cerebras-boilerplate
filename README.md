# Gemma 4 · Cerebras access probe + starter

Prove two things in one second: **is my Cerebras API key valid**, and **do I have
`gemma-4-31b`** (it's still preview / "coming soon", so most accounts don't yet).
Then build on it from any language.

## Fastest proof — open the HTML, paste a key

```bash
open index.html        # macOS   (or: xdg-open index.html  /  just double-click it)
```

`index.html` is one self-contained file, no build, no server. Paste your `csk-...` key and
hit **Run full probe**. It calls `https://api.cerebras.ai/v1` directly from the browser
(Cerebras returns `Access-Control-Allow-Origin: *`, so CORS allows it — verified) and shows:

1. **Key valid?** — `GET /v1/models`, spends 0 tokens (200 = good, 401 = wrong key).
2. **Have `gemma-4-31b`?** — checks your model list, then the live response (`404 model_not_found` = not on your account yet).
3. **Live inference + real speed** — runs a completion on the best model you can reach and shows server tokens/sec.

### Key without putting it in the HTML
A browser can't read `process.env`, so for a static file use one of these (index.html checks them in order):

1. `?key=csk-...` in the URL.
2. `config.js` next to `index.html`: `cp config.example.js config.js`, paste your key. It's `.gitignored`.
3. Paste in the field with **Remember** off (kept in memory only) or on (saved to this browser's `localStorage`).

## Fastest proof — terminal

```bash
export CEREBRAS_API_KEY=csk-...
./probe.sh
```

Same three checks via `curl` only (uses `jq` for token/speed stats if installed). No SDK needed.

## Watch for access — for an agent in a loop (`watch.py`)

`gemma-4-31b` isn't on your account yet. `watch.py` polls Cerebras (cheap — `GET /v1/models`,
0 tokens) and tells you the moment it appears. Zero dependencies (Python stdlib). Reads
`CEREBRAS_API_KEY` from env, so the key never touches the agent that polls.

**A) Status API your agent polls**
```bash
export CEREBRAS_API_KEY=csk-...
python watch.py --serve --port 8765 --interval 30        # background poller + HTTP API
```
```bash
# any agent / script, every 30s:
until curl -sf localhost:8765/status | jq -e '.gemma4Access'; do sleep 30; done
echo "Gemma 4 is live — go build."
```
`GET /status` →
```json
{"ok":true,"keyValid":true,"gemma4Access":false,"model":"gemma-4-31b",
 "models":["gpt-oss-120b","zai-glm-4.7"],"httpStatus":200,"checkedAt":"…Z","error":null}
```
(There's also an `X-Gemma4-Access: true|false` response header for header-only checks.)

**B) One-shot — agent drives its own loop, no server**
```bash
python watch.py --once     # prints JSON; exit 0 = access, 2 = not yet, 1 = error
```

**C) Built-in loop — exits the moment access lands, can fire a webhook / command**
```bash
python watch.py --loop --interval 30 \
  --webhook https://hooks.slack.com/... \
  --exec 'notify-send "Gemma 4 is live"'
```

Free tier is ~5 req/min, so keep `--interval` ≥ 12s (default 30s is fine).
Watching a different model? `--model zai-glm-4.7`.

## Python starter (`main.py`)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export CEREBRAS_API_KEY=csk-...
python main.py "Why does fast inference matter?"
python main.py --stream --model gpt-oss-120b "Write a 5-bullet smoke-test checklist."
```

Defaults to `gpt-oss-120b` (live today). Set `--model gemma-4-31b` or `CEREBRAS_MODEL=gemma-4-31b`
once Gemma 4 is on your account.

## Every framework (`examples/`)

Drop-in config for Python (Cerebras SDK, OpenAI SDK, LangChain, LlamaIndex, CrewAI, Pydantic AI, Agno),
TypeScript (Cerebras SDK, Vercel AI SDK, OpenAI SDK, LangChain.js, Mastra), and Go / Rust / Ruby / PHP / cURL.
See [`examples/README.md`](examples/README.md). The only change from normal OpenAI usage is the base URL
(`https://api.cerebras.ai/v1`) and the key env var (`CEREBRAS_API_KEY`).

## Using an AI agent on this repo

`AGENTS.md` (the [agents.md](https://agents.md) standard) and `CLAUDE.md` hold a distilled,
auto-discoverable guide — model ids, endpoints, env vars, and the non-obvious gotchas
(404-until-live, reasoning fields, the Cloudflare User-Agent block, open CORS). Any agent that
reads either file gets what it needs to build here.

## The facts (verified 2026-06-28)

| | |
|---|---|
| Base URL | `https://api.cerebras.ai/v1` (OpenAI-compatible) |
| Auth | `Authorization: Bearer $CEREBRAS_API_KEY` |
| Target model | `gemma-4-31b` — **preview / coming soon**, ~1850 tok/s, 65k/131k ctx, text+image in |
| Live probe models | `gpt-oss-120b` (production, ~3000 tok/s), `zai-glm-4.7` (preview, the Z.ai/GLM model) |
| Key check | `GET /v1/models` → 200 valid / 401 wrong key, 0 tokens |
| Reasoning | `gpt-oss-120b` & `zai-glm-4.7` are reasoning models — text arrives in `message.reasoning` until they answer; give enough `max_tokens` |

> Security: a key pasted into any web page is visible to that page. Use a short-lived key for
> testing and the server-side examples for anything real. `config.js`, `.env` are `.gitignored`.
