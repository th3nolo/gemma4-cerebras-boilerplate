#!/usr/bin/env python3
"""
Gemma 4 access watcher — poll Cerebras until `gemma-4-31b` is on your account.

The check is cheap (GET /v1/models, 0 tokens): a valid key returns the list of
model ids available to the account; access == "gemma-4-31b" is in that list.

Three ways to use it
---------------------
1. Status API (default) — a server your agent polls:
     export CEREBRAS_API_KEY=csk-...
     python watch.py --serve --port 8765 --interval 30
   then GET http://127.0.0.1:8765/status -> JSON {"gemma4Access": false, ...}

2. One-shot — for an agent that drives its own loop (no server):
     python watch.py --once          # prints JSON, exit 0 = access, 2 = not yet, 1 = error

3. Built-in loop — prints each tick, exits 0 the moment access is granted:
     python watch.py --loop --interval 30 --webhook https://hooks.slack.com/...

The key is read from $CEREBRAS_API_KEY (never a CLI arg, so it stays out of shell history).
"""
import argparse, json, os, subprocess, sys, threading, time, urllib.request, urllib.error
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

BASE = os.getenv("CEREBRAS_BASE_URL", "https://api.cerebras.ai/v1")
MODEL = os.getenv("CEREBRAS_MODEL", "gemma-4-31b")
# Cerebras sits behind Cloudflare, which 403s (error 1010) the default Python-urllib
# User-Agent. Any normal UA passes — this is why curl and the browser work but bare urllib doesn't.
UA = "gemma4-access-watcher/1.0 (+https://github.com/) curl-compatible"

STATE, LOCK, STOP = {}, threading.Lock(), threading.Event()


def iso_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _get(url, key, timeout=15):
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + key, "User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, json.loads((r.read().decode() or "null"))
    except urllib.error.HTTPError as e:
        raw = e.read().decode()
        try:
            return e.code, json.loads(raw)
        except Exception:
            return e.code, raw
    except Exception as e:
        return 0, {"_exc": str(e)}


def check_access(key, model=MODEL, base=BASE):
    """One cheap check. Returns the status dict an agent reads."""
    status, body = _get(base + "/models", key)
    out = {
        "ok": False, "keyValid": False, "gemma4Access": False,
        "model": model, "models": [], "httpStatus": status,
        "checkedAt": iso_now(), "error": None,
    }
    if status == 200 and isinstance(body, dict):
        ids = [m.get("id") for m in body.get("data", []) if m.get("id")]
        out.update(ok=True, keyValid=True, models=ids, gemma4Access=(model in ids))
    elif status == 401:
        out["error"] = "wrong_api_key (401) — key invalid or revoked"
    elif status == 0:
        exc = body.get("_exc") if isinstance(body, dict) else body
        out["error"] = "network error: " + str(exc)
    else:
        msg = (body.get("message") or body.get("detail")) if isinstance(body, dict) else str(body)
        out["error"] = "HTTP %s: %s" % (status, msg)
    return out


def render(s):
    if not s["keyValid"]:
        return "[%s] key NOT valid — %s" % (s["checkedAt"], s["error"])
    flag = "YES ✅" if s["gemma4Access"] else "not yet"
    return "[%s] key ok | %s access: %s | account models: %s" % (
        s["checkedAt"], s["model"], flag, ", ".join(s["models"]) or "none")


def on_grant(s, webhook=None, exec_cmd=None):
    print(">>> ACCESS GRANTED: %s is now on your account <<<" % s["model"], flush=True)
    if webhook:
        try:
            data = json.dumps({"event": "gemma4_access_granted", **s}).encode()
            req = urllib.request.Request(webhook, data=data,
                                         headers={"Content-Type": "application/json", "User-Agent": UA}, method="POST")
            urllib.request.urlopen(req, timeout=15)
            print("    webhook posted -> %s" % webhook, flush=True)
        except Exception as e:
            print("    webhook failed: %s" % e, file=sys.stderr, flush=True)
    if exec_cmd:
        print("    running: %s" % exec_cmd, flush=True)
        subprocess.Popen(exec_cmd, shell=True)


# ---------- server mode ----------
class Handler(BaseHTTPRequestHandler):
    def _json(self, code, obj):
        payload = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("X-Gemma4-Access", str(obj.get("gemma4Access", False)).lower())
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        with LOCK:
            snap = dict(STATE)
        if self.path.startswith("/status"):
            self._json(200, snap or {"ok": False, "error": "no check yet"})
        elif self.path.startswith("/healthz"):
            self._json(200, {"up": True, "checkedAt": snap.get("checkedAt")})
        elif self.path == "/" or self.path.startswith("/index"):
            self._json(200, {
                "service": "gemma4-access-watcher",
                "poll": "GET /status -> {gemma4Access, keyValid, models, ...}",
                "current": snap,
            })
        else:
            self._json(404, {"error": "not found", "try": "/status"})

    def log_message(self, *a):
        pass  # quiet; we print our own poll lines


def poller(key, model, base, interval, webhook, exec_cmd, stop_on_grant):
    prev = None
    while not STOP.is_set():
        s = check_access(key, model, base)
        with LOCK:
            STATE.clear(); STATE.update(s)
        print(render(s), flush=True)
        if s["gemma4Access"] and prev is False:
            on_grant(s, webhook, exec_cmd)
            if stop_on_grant:
                STOP.set(); break
        prev = s["gemma4Access"]
        STOP.wait(interval)


def main():
    ap = argparse.ArgumentParser(description="Watch for gemma-4-31b access on a Cerebras account.")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--serve", action="store_true", help="run the status API (default)")
    mode.add_argument("--once", action="store_true", help="check once, print JSON, exit (0=access,2=no,1=error)")
    mode.add_argument("--loop", action="store_true", help="poll in foreground, exit 0 when access granted")
    ap.add_argument("--interval", type=int, default=30, help="seconds between checks (default 30)")
    ap.add_argument("--port", type=int, default=8765, help="status API port (default 8765)")
    ap.add_argument("--model", default=MODEL, help="model id to watch (default gemma-4-31b)")
    ap.add_argument("--webhook", help="POST JSON here when access is granted")
    ap.add_argument("--exec", dest="exec_cmd", help="shell command to run when access is granted")
    ap.add_argument("--stop-on-grant", action="store_true", help="(serve/loop) stop once access is granted")
    args = ap.parse_args()

    key = os.getenv("CEREBRAS_API_KEY")
    if not key:
        print("CEREBRAS_API_KEY is not set. Run: export CEREBRAS_API_KEY=csk-...", file=sys.stderr)
        sys.exit(1)
    if args.interval < 10:
        print("note: free tier allows ~5 req/min; intervals under 10s may hit 429.", file=sys.stderr)

    # one-shot
    if args.once:
        s = check_access(key, args.model, BASE)
        print(json.dumps(s, indent=2))
        sys.exit(0 if s["gemma4Access"] else (1 if s["error"] else 2))

    # foreground loop
    if args.loop:
        try:
            poller(key, args.model, BASE, args.interval, args.webhook, args.exec_cmd, stop_on_grant=True)
        except KeyboardInterrupt:
            pass
        sys.exit(0 if STATE.get("gemma4Access") else 130)

    # default: serve + background poll
    t = threading.Thread(target=poller,
                         args=(key, args.model, BASE, args.interval, args.webhook, args.exec_cmd, args.stop_on_grant),
                         daemon=True)
    t.start()
    srv = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    print("watcher API on http://127.0.0.1:%d  ->  GET /status   (Ctrl-C to stop)" % args.port, flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        STOP.set()
        print("\nstopped.", flush=True)


if __name__ == "__main__":
    main()
