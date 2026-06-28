#!/usr/bin/env bash
# Cerebras access probe — the terminal twin of index.html.
# Answers, in ~1 second: is my key valid, and do I have gemma-4-31b?
#
#   export CEREBRAS_API_KEY=csk-...
#   ./probe.sh
#
# No dependencies beyond curl. (jq used only for pretty output if present.)

set -u
BASE="https://api.cerebras.ai/v1"
TARGET="gemma-4-31b"
KEY="${CEREBRAS_API_KEY:-}"

bold() { printf "\033[1m%s\033[0m\n" "$1"; }
ok()   { printf "  \033[32m✓\033[0m %s\n" "$1"; }
bad()  { printf "  \033[31m✕\033[0m %s\n" "$1"; }
warn() { printf "  \033[33m!\033[0m %s\n" "$1"; }

if [ -z "$KEY" ]; then
  bad "CEREBRAS_API_KEY is not set.  Run:  export CEREBRAS_API_KEY=csk-..."
  exit 1
fi

# ---- 1. key valid? (GET /v1/models, 0 tokens) ----
bold "1) Is the key valid?  GET /v1/models"
RESP="$(curl -s -w $'\n%{http_code}' "$BASE/models" -H "Authorization: Bearer $KEY")"
CODE="${RESP##*$'\n'}"; BODY="${RESP%$'\n'*}"
if [ "$CODE" != "200" ]; then
  bad "HTTP $CODE — key rejected."
  echo "$BODY"
  exit 1
fi
ok "HTTP 200 — key works."
if command -v jq >/dev/null 2>&1; then
  MODELS="$(echo "$BODY" | jq -r '.data[].id' | paste -sd' ' -)"
else
  MODELS="$(echo "$BODY" | grep -o '"id":"[^"]*"' | sed 's/"id":"//;s/"//' | paste -sd' ' -)"
fi
echo "     models on this account: $MODELS"

# ---- 2. gemma-4-31b on this account? ----
bold "2) Do you have $TARGET?"
if echo " $MODELS " | grep -q " $TARGET "; then
  ok "$TARGET is listed on your account."
  HAVE_GEMMA=1
else
  GRESP="$(curl -s -w $'\n%{http_code}' "$BASE/chat/completions" \
    -H "Authorization: Bearer $KEY" -H "Content-Type: application/json" \
    -d "{\"model\":\"$TARGET\",\"messages\":[{\"role\":\"user\",\"content\":\"ping\"}],\"max_tokens\":1}")"
  GCODE="${GRESP##*$'\n'}"
  if [ "$GCODE" = "200" ]; then ok "$TARGET responded — you have access."; HAVE_GEMMA=1
  elif [ "$GCODE" = "404" ]; then warn "404 model_not_found — preview/\"coming soon\", not on your account yet."; HAVE_GEMMA=0
  else bad "HTTP $GCODE"; echo "${GRESP%$'\n'*}"; HAVE_GEMMA=0; fi
fi

# ---- 3. live inference + speed on the best model you can reach ----
RUN_MODEL="$TARGET"
if [ "${HAVE_GEMMA:-0}" != "1" ]; then
  for m in gpt-oss-120b zai-glm-4.7 llama3.1-8b; do
    if echo " $MODELS " | grep -q " $m "; then RUN_MODEL="$m"; break; fi
  done
fi
bold "3) Live inference on $RUN_MODEL"
IRESP="$(curl -s "$BASE/chat/completions" \
  -H "Authorization: Bearer $KEY" -H "Content-Type: application/json" \
  -d "{\"model\":\"$RUN_MODEL\",\"messages\":[{\"role\":\"user\",\"content\":\"In one sentence, why is fast inference a big deal?\"}],\"max_tokens\":200}")"
if command -v jq >/dev/null 2>&1; then
  TOK="$(echo "$IRESP" | jq -r '.usage.completion_tokens // 0')"
  CT="$(echo "$IRESP" | jq -r '.time_info.completion_time // 0')"
  TXT="$(echo "$IRESP" | jq -r '.choices[0].message.content // .choices[0].message.reasoning // ""')"
  if [ "$CT" != "0" ] && [ "$TOK" != "0" ]; then
    TPS="$(awk "BEGIN{printf \"%.0f\", $TOK/$CT}")"
    ok "$TOK tokens at ~${TPS} tok/s (server)."
  fi
  echo "     \"$TXT\""
else
  ok "response received (install jq for token/speed stats)."
fi

echo
if [ "${HAVE_GEMMA:-0}" = "1" ]; then
  bold "VERDICT: key works AND you have $TARGET. Build on Gemma 4."
else
  bold "VERDICT: key works. $TARGET not on your account yet — build on $RUN_MODEL, flip the model id when Gemma 4 lands."
fi
