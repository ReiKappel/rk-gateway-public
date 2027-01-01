#!/usr/bin/env python3
"""Simulate a coding agent stuck in a retry loop and watch RK Gateway's Loop Guard stop it.

The script sends the same "retry the failed deploy" request over and over, the way a stuck
agent does. RK Gateway serves the first attempts, then answers HTTP 429 agent_loop_detected
before the repeats reach your provider. Python 3.8+ standard library only.

Usage:
  export RK_GATEWAY_URL=http://localhost:8000   # or https://api.rkgateway.dev
  export RK_API_KEY=rk-your-virtual-key
  python3 runaway-agent.py
"""

import json
import os
import sys
import time
import urllib.error
import urllib.request

BASE = os.environ.get("RK_GATEWAY_URL", "http://localhost:8000").rstrip("/")
KEY = os.environ.get("RK_API_KEY", "")
ATTEMPTS = int(os.environ.get("ATTEMPTS", "10"))
COLOR = sys.stdout.isatty() or bool(os.environ.get("FORCE_COLOR"))


def paint(text, code):
    return f"\033[{code}m{text}\033[0m" if COLOR else text


def main():
    if not KEY:
        print("Set RK_API_KEY to an RK Gateway virtual key (rk-...).", file=sys.stderr)
        return 2
    body = json.dumps({
        "model": "rk-auto",
        "messages": [{"role": "user", "content": "The deploy failed with 'permission denied'. Retry the deploy."}],
    }).encode()
    served = blocked = 0
    spent = 0.0
    print(paint(f"runaway agent: sending the same retry {ATTEMPTS} times to {BASE}", "2"))
    for i in range(1, ATTEMPTS + 1):
        req = urllib.request.Request(BASE + "/v1/chat/completions", data=body, method="POST", headers={
            "Authorization": f"Bearer {KEY}", "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                cost = float(resp.headers.get("X-RK-Cost-USD") or 0)
                spent += cost
                served += 1
                model = resp.headers.get("X-RK-Routed-Model", "?")
                cache = " (cache hit)" if (resp.headers.get("X-RK-Cache") or "").lower() == "hit" else ""
                print(f"attempt {i:>2}  {paint('HTTP 200', '32')}  {model}  cost ${cost:.5f}{cache}")
        except urllib.error.HTTPError as err:
            try:
                code = json.loads(err.read() or b"{}").get("error", {}).get("code", "")
            except ValueError:
                code = ""
            if err.code == 429:
                blocked += 1
                print(f"attempt {i:>2}  {paint('HTTP 429', '31')}  {code or 'rate limited'}  blocked before the provider")
            else:
                print(f"attempt {i:>2}  HTTP {err.code}  {code}")
        time.sleep(float(os.environ.get("DELAY", "0.3")))
    print(paint(f"served {served}, blocked {blocked}, spent ${spent:.5f}", "1"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
