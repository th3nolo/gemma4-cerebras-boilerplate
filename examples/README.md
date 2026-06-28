# Drop-in Cerebras configs (gemma-4-31b)

Every example does the same thing: point an OpenAI-style client at Cerebras and call
`gemma-4-31b`. The only thing that changes from normal OpenAI usage is the **base URL**
(`https://api.cerebras.ai/v1`) and the **key env var** (`CEREBRAS_API_KEY`).

```bash
export CEREBRAS_API_KEY=csk-...
# optional: run today on a live model before Gemma 4 is on your account
export CEREBRAS_MODEL=gpt-oss-120b
```

> `gemma-4-31b` is in **preview / "coming soon."** Until it's on your account a call returns
> `404 model_not_found`. Set `CEREBRAS_MODEL=gpt-oss-120b` (production) or `zai-glm-4.7` to run
> the exact same code right now — only the model string changes.

## Python (`examples/python/`)
```bash
cd examples/python
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt          # or install just the one you want
python cerebras_sdk.py                    # official SDK
python openai_compat.py                   # OpenAI SDK + base_url
python langchain_cerebras.py
python llamaindex_cerebras.py
python crewai_cerebras.py
python pydantic_ai_cerebras.py
python agno_cerebras.py
```

## TypeScript / Node (`examples/typescript/`)
```bash
cd examples/typescript
npm install
node cerebras-sdk.mjs
node vercel-ai-sdk.mjs
node openai-compat.mjs
node langchain.mjs
node mastra.mjs
```

## Other languages
| File | Run |
|------|-----|
| `examples/go/main.go`   | `cd examples/go && go mod init probe && go get github.com/sashabaranov/go-openai && go run main.go` |
| `examples/rust/main.rs` | `cargo new probe && cd probe`, copy `main.rs`, `cargo add async-openai tokio --features tokio/full`, `cargo run` |
| `examples/ruby/chat.rb` | `gem install ruby-openai && ruby chat.rb` |
| `examples/php/chat.php` | `composer require openai-php/client && php chat.php` |
| `../probe.sh`           | `./probe.sh` — curl-only access probe (no SDK) |

Package names and class names here were verified against the live docs/registries on 2026-06-28.
