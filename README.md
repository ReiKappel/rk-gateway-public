<div align="center">

<img src="assets/rk-logo.png" alt="RK Gateway logo" width="112" />

# RK Gateway

**Stop runaway coding agents before they burn your budget.**<br/>
Daily, monthly and per-session USD caps (HTTP 402) and Loop Guard (HTTP 429) sit in front of Claude Code, Cursor, Codex and your product.

[![Version](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fapi.rkgateway.dev%2Fhealth&query=%24.version&prefix=v&label=version&color=10b981)](CHANGELOG.md)
[![License: ELv2](https://img.shields.io/badge/license-Elastic%202.0-27272a)](LICENSE)
[![Quickstart check](https://github.com/ReiKappel/rk-gateway-public/actions/workflows/quickstart.yml/badge.svg)](https://github.com/ReiKappel/rk-gateway-public/actions/workflows/quickstart.yml)
[![API](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fapi.rkgateway.dev%2Fhealth&query=%24.status&label=api&color=10b981)](https://api.rkgateway.dev/health)
[![Benchmark](https://img.shields.io/badge/benchmark-reproducible-27272a)](https://github.com/ReiKappel/rk-gateway-bench)

[Website](https://rkgateway.dev) · [Docs](https://rkgateway.dev/docs) · [Playground](https://rkgateway.dev/playground) · [Pricing](https://rkgateway.dev/pricing) · [Benchmark](https://github.com/ReiKappel/rk-gateway-bench)

</div>

<br/>

<div align="center">
<img src="assets/loop-guard-demo.gif" alt="A runaway agent sends the same retry 10 times. RK Gateway serves 5 and blocks 5 with HTTP 429 agent_loop_detected." width="860" />
<br/>
<sub>Local run of <a href="examples/runaway-agent.py">examples/runaway-agent.py</a> against RK Gateway with a mock provider. Raw recording: <a href="assets/loop-guard-demo.cast">assets/loop-guard-demo.cast</a></sub>
</div>

<br/>

## Why RK Gateway

Coding agents retry, loop and keep spending after a session should have stopped.
RK Gateway sits between your agents and your providers and stops that bill.
Change one base URL in Claude Code, Cursor or Codex. Your client stays the same.

- **USD caps.** Daily, monthly and per-session caps on each virtual key and workspace. Estimated max cost is reserved before each request, so concurrent requests no longer overshoot the cap. A request that would pass a cap gets HTTP 402 `budget_exceeded` before any paid call. Session caps use `X-RK-Session`. If a provider bills more tokens than the estimate, spend can exceed the cap by at most that difference on in-flight requests, then the next request is blocked.
- **Loop Guard.** Repeated calls stop after the fifth repeat with HTTP 429, before the next paid call. The guard also covers repeated identical tool calls, runaway context growth and session loops.
- **Drop-in setup.** Point Claude Code, Cursor or Codex at RK Gateway and use an `rk-` virtual key.
- **`rk-auto` routing.** Simple turns can go to a fast model. Code and complex reasoning stay on the flagship model. Routing savings depend on the workload: about 9% on heavy coding, up to about 62% on lighter mixed traffic.
- **Response cache.** Exact-match cache hits cost $0. The cache stores response text for the TTL. Request logs do not store prompts.
- **Cost by tags, customer and user.** Attribute spend with `X-RK-Tags`, `X-RK-Customer` and `X-RK-User`.
- **Optional PII guard.** Off by default. When enabled, it can redact or block supported secrets, emails and card numbers before a prompt leaves.

<br/>

## Public incidents

These are public reports, not RK Gateway customer results.

- A Claude Code cron workflow billed about **$1,818** over two days (`~$960` and `~$858`). Source: [anthropics/claude-code#37686](https://github.com/anthropics/claude-code/issues/37686).
- A Claude Code loop ran about **17 hours** and cost about **$2.1k**. Source: [Reddit PSA](https://www.reddit.com/r/ClaudeAI/comments/1x540si/psa_claude_code_wrote_me_an_uncapped_test_loop/).

USD caps and Loop Guard are built for this class of runaway spend. They do not rewrite a bill that already happened.

<br/>

## Quickstart in 30 seconds

Full docs: [rkgateway.dev/docs](https://rkgateway.dev/docs) · [Quickstart](https://rkgateway.dev/docs/quickstart) · [Budgets](https://rkgateway.dev/docs/budgets) · [Loop Guard](https://rkgateway.dev/docs/loop-guard)

**1. Run the gateway.** `UPSTREAM_API_KEY` is your OpenRouter key (the default upstream).

The public image is `ghcr.io/reikappel/rk-gateway`. A `1.11.1` tag is not published. Use `latest`, which currently resolves to the 1.11.0 build. Pin `1.11.0` if you want that exact tag.

```bash
docker run -d --name rk-gateway -p 8000:8000 \
  -e RK_GATEWAY_ADMIN_KEY=change-me-admin-key \
  -e UPSTREAM_API_KEY=sk-or-your-openrouter-key \
  -v rk-gateway-data:/data \
  ghcr.io/reikappel/rk-gateway:latest

curl -s http://localhost:8000/health
```

**2. Create a virtual key** for your agent, with optional daily, monthly and per-session caps. Copy the `key` value (`rk-...`) from the response.

```bash
curl -s -X POST http://localhost:8000/admin/keys \
  -H "X-Admin-Key: change-me-admin-key" -H "Content-Type: application/json" \
  -d '{"name": "my-agent", "monthly_budget_usd": 20}'
```

Daily and session caps use `daily_budget_usd` and `session_budget_usd`. See [budgets and caps](https://rkgateway.dev/docs/budgets).

**3. Point your agent at it.**

Claude Code ([docs](https://rkgateway.dev/docs/claude-code)):

```bash
export ANTHROPIC_BASE_URL=http://localhost:8000
export ANTHROPIC_API_KEY=rk-your-virtual-key
export ANTHROPIC_MODEL=rk-auto   # lets RK Gateway pick the model per request
claude
```

Cursor ([docs](https://rkgateway.dev/docs/cursor)): Settings, Models, API Keys. Set the OpenAI API Key to your `rk-...` key, enable "Override OpenAI Base URL" with `http://localhost:8000/v1`, then add the custom model `rk-auto`.

Codex ([docs](https://rkgateway.dev/docs/responses)):

```toml
model = "rk-auto"
model_provider = "rk"

[model_providers.rk]
name = "RK Gateway"
base_url = "http://localhost:8000/v1"
env_key = "RK_API_KEY"
wire_api = "responses"
```

Cloud Codex uses `base_url = "https://api.rkgateway.dev/v1"`.

OpenAI Python SDK ([docs](https://rkgateway.dev/docs/openai)):

```python
from openai import OpenAI

client = OpenAI(base_url="http://localhost:8000/v1", api_key="rk-your-virtual-key")
resp = client.chat.completions.create(
    model="rk-auto",
    messages=[{"role": "user", "content": "Refactor this function and add tests."}],
)
print(resp.choices[0].message.content)
```

**4. Watch Loop Guard stop a runaway agent** (Python 3.8+, no dependencies):

```bash
git clone https://github.com/ReiKappel/rk-gateway-public && cd rk-gateway-public
RK_API_KEY=rk-your-virtual-key python3 examples/runaway-agent.py
```

Every response carries `X-RK-Routed-Model`, `X-RK-Cost-USD` and `X-RK-Saved-USD` headers, so you see the routed model, cost and savings per call.
The [quickstart check](.github/workflows/quickstart.yml) runs these steps against the published image on every change and every week.

Coming from another gateway? [Migrate from Portkey](https://rkgateway.dev/migrate/portkey) · [Migrate from Helicone](https://rkgateway.dev/migrate/helicone)

<details>
<summary><b>Optional dashboard, environment variables and more clients</b></summary>

<br/>

Dashboard on `http://localhost:3000`:

```bash
docker run -d --name rk-dashboard -p 3000:3000 ghcr.io/reikappel/rk-gateway-dashboard:latest
```

| Variable | What it does |
|---|---|
| `RK_GATEWAY_ADMIN_KEY` | Admin key for the dashboard and the admin API. Use a long random value. |
| `UPSTREAM_API_KEY` | Your OpenRouter key (default upstream). Direct provider keys also work: `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GEMINI_API_KEY`, `XAI_API_KEY`, `DEEPSEEK_API_KEY`. |
| `UPSTREAM_BASE_URL` | Any OpenAI-compatible endpoint. Default `https://openrouter.ai/api/v1`. |
| `DATABASE_URL` | SQLite in the `/data` volume by default. Set a PostgreSQL URL for production. |
| `REDIS_URL` | Shares the cache and Loop Guard state across workers. |
| `RK_LICENSE_KEY` | Your Pro or Team license key from the purchase email. |

**Cline / Roo Code** ([docs](https://rkgateway.dev/docs/cline)): API Provider `OpenAI Compatible`, Base URL `http://localhost:8000/v1`, Model ID `rk-auto`.

**OpenHands** ([docs](https://rkgateway.dev/docs/openhands)):

```bash
export LLM_BASE_URL=http://localhost:8000/v1
export LLM_API_KEY=rk-your-virtual-key
export LLM_MODEL=openai/rk-auto
```

**LangChain / LangGraph:**

```python
from langchain_openai import ChatOpenAI
llm = ChatOpenAI(model="rk-auto", base_url="http://localhost:8000/v1", api_key="rk-your-virtual-key")
```

Prefer not to run anything? [RK Gateway Cloud](https://rkgateway.dev) works the same way with `https://api.rkgateway.dev` as the base URL and your own provider key. Self-host settings: [rkgateway.dev/docs/self-host](https://rkgateway.dev/docs/self-host).

</details>

<br/>

## How it works

```mermaid
flowchart TD
    A["Agent or SDK"] --> G["Key auth and optional PII guard"]
    G --> L["Loop Guard"]
    L -- "fifth repeat or other loop trip" --> X1["HTTP 429"]
    L -- "new turn" --> R["rk-auto router"]
    R --> B["Reserve estimated cost against USD caps"]
    B -- "over the cap" --> X2["HTTP 402 budget_exceeded"]
    B -- "within the cap" --> C["Response cache"]
    C -- "hit" --> H["Cached answer, $0"]
    C -- "miss" --> U["Your provider, with fallbacks"]
```

Every step runs in the gateway before a paid call. Cache hits cost $0 and do not reserve budget. Failed upstream calls (429, 5xx, network errors) move to your fallback chain. Loop Guard 429 and budget 402 happen before any upstream call, so they never trigger a fallback.

<br/>

## Benchmark

Routing savings are a range. Heavy coding saved about 9% on the 500-request public benchmark. Lighter mixed traffic saved up to about 62% on the older 50-request synthetic mock. Real savings depend on your prompts, models and whether requests stream.

| Scenario | Result |
|---|---|
| Heavy coding, 500 SWE-bench Verified tasks with TraceLab Claude Code token counts | **8.74% saved**<br/>$25.475085 to $23.248163 |
| Older 50-request synthetic mock, lighter mixed traffic, `--legacy` only | **61.81% saved**<br/>$0.3500 to $0.1337 |
| Runaway agent loop, 50 requests | **45 of 50 blocked**<br/>90% burn prevented, 5 served |

Reproduce the default 500-request run, or the legacy mock, with Python 3.10+, no API keys and no network calls:

```bash
git clone https://github.com/ReiKappel/rk-gateway-bench && cd rk-gateway-bench && python3 bench.py
python3 bench.py --legacy
```

The 500-request public workload is the default result. The older mock uses fixed token counts and a hand-built mix. Quality is not measured. Method and limits: [rk-gateway-bench](https://github.com/ReiKappel/rk-gateway-bench). Dollar estimates for your own spend: [rkgateway.dev/calculator](https://rkgateway.dev/calculator). Product site: [rkgateway.dev](https://rkgateway.dev).

<br/>

## Features

**Cost control:** daily, monthly and per-session USD caps per key and per workspace (HTTP 402) with estimated cost reserved before each request, Loop Guard (HTTP 429) after the fifth repeat, `rk-auto` routing across OpenAI, Anthropic and xAI models, streaming response cache, per-key RPM limits, model allowlists, and cost attribution with `X-RK-Tags`, `X-RK-Customer` and `X-RK-User`.

**Reliability:** provider failover chains on retryable 429, 5xx and network errors, streaming included. Native Anthropic `POST /v1/messages` with SSE streaming, OpenAI-compatible `POST /v1/chat/completions`, and Codex via `POST /v1/responses`.

**Security:** optional PII and secrets guard, off by default (redact or block), prompt injection guard (warn or block, custom patterns), role-based access and a tamper-evident audit log.

**Visibility:** request inspector (model, status, latency, tokens, cost; logs do not store prompts), spend by tag, customer and user, alerts to Slack, Discord, Telegram or any webhook at 80% and 100% of a USD cap and on Loop Guard triggers, and Prometheus `/metrics`. The response cache can store response text for the TTL.

<br/>

## How it compares

- **Main focus.** RK Gateway: runaway-bill protection for coding agents. LiteLLM: one proxy for 100+ providers. Portkey: routing plus a hosted platform. Helicone: observability plus an AI gateway.
- **Stops runaway agent loops.** RK Gateway: Loop Guard, HTTP 429 after the fifth repeat, and for repeated identical tool calls, runaway context growth and session loops. LiteLLM: budgets, rate limits and a max-iterations cap. Portkey: not a listed built-in. Helicone: rate limits.
- **USD caps.** RK Gateway: daily, monthly and per-session caps, HTTP 402, with estimated cost reserved before each request. LiteLLM: key budgets. Portkey: virtual key or workspace budgets, depending on plan. Helicone: dollar-based rate limits.
- **Built-in PII redaction.** RK Gateway: optional, off by default, no extra service. LiteLLM: Presidio containers. Portkey: paid hosted plans. Helicone: not in the gateway README.
- **License.** RK Gateway: Elastic License 2.0. LiteLLM: MIT core. Portkey: MIT gateway. Helicone: Apache-2.0, GPLv3 gateway.

Details and sources: [vs LiteLLM](https://rkgateway.dev/vs/litellm), [vs Portkey](https://rkgateway.dev/vs/portkey), [vs Helicone](https://rkgateway.dev/vs/helicone). Migration maps: [Portkey](https://rkgateway.dev/migrate/portkey), [Helicone](https://rkgateway.dev/migrate/helicone). Pick LiteLLM, Portkey or Helicone if you need their provider breadth, hosted observability or an OSI open source license.

<br/>

## Pricing

- **Self-Hosted Free, $0.** The full gateway on your own servers under the Elastic License 2.0, free for internal and commercial use.
- **Pro, $49/month.** RK Gateway Cloud Pro (1,000,000 requests/month, 25 virtual keys), a Pro license key that unlocks up to 5 organizations on your own servers, email support.
- **Team, $199/month.** Everything in Pro, RK Gateway Cloud Team (10,000,000 requests/month, 100 virtual keys), a Team license key that unlocks multi-organization workspaces (up to 100) and audit log export on your own servers, priority email support.

RK Gateway Cloud also has a free plan with 50,000 requests/month and 3 virtual keys. Every plan uses your own provider key. Paddle is the Merchant of Record, and every payment has a full refund within 14 days. Full details: [rkgateway.dev/pricing](https://rkgateway.dev/pricing)

<br/>

## FAQ

<details>
<summary><b>Self-hosted: does my data leave my servers?</b></summary>
<br/>
No. Prompts, provider keys, virtual keys and request logs stay on your infrastructure. The only outbound calls go to the AI providers you configure. Request logs do not store prompts. If the response cache is on, it can store response text for the cache TTL.
</details>

<details>
<summary><b>RK Gateway Cloud: what passes through your servers?</b></summary>
<br/>
Your requests pass through api.rkgateway.dev on their way to your provider. We store request metadata (time, model, tokens, cost). Request logs do not store prompts. The response cache can store response text for the cache TTL. Provider keys are stored encrypted. Details are in the <a href="https://rkgateway.dev/privacy">Privacy Policy</a>.
</details>

<details>
<summary><b>How is RK Gateway licensed?</b></summary>
<br/>
The gateway in the Docker images is licensed under the <a href="LICENSE">Elastic License 2.0</a>. You can use it for free, at work and inside your own products. You may not offer it to third parties as a hosted or managed service, circumvent its license key functionality, or remove its notices. RK Gateway is not open source software. This repository holds documentation, examples and release notes. The images ship compiled modules.
</details>

<details>
<summary><b>What does a license key unlock?</b></summary>
<br/>
A Pro key unlocks multi-organization workspaces for up to 5 organizations on self-hosted deployments. A Team key unlocks up to 100 organizations and audit log export on self-hosted deployments. Routing, cache, Loop Guard, optional PII guard and budgets are already in Self-Hosted Free. The PII guard is off by default.
</details>

<details>
<summary><b>Do I need my own AI provider key?</b></summary>
<br/>
Yes. RK Gateway does not resell model usage. Requests go out with your own OpenRouter, OpenAI or Anthropic key, so you pay providers directly at their own prices.
</details>

<br/>

## Links

- Website: [rkgateway.dev](https://rkgateway.dev)
- Docs: [rkgateway.dev/docs](https://rkgateway.dev/docs)
- Quickstart: [rkgateway.dev/docs/quickstart](https://rkgateway.dev/docs/quickstart)
- Codex and Responses: [rkgateway.dev/docs/responses](https://rkgateway.dev/docs/responses)
- Pricing: [rkgateway.dev/pricing](https://rkgateway.dev/pricing)
- Migrate from Portkey: [rkgateway.dev/migrate/portkey](https://rkgateway.dev/migrate/portkey)
- Migrate from Helicone: [rkgateway.dev/migrate/helicone](https://rkgateway.dev/migrate/helicone)
- Guides: [rkgateway.dev/guides](https://rkgateway.dev/guides)
- Live playground, no signup: [rkgateway.dev/playground](https://rkgateway.dev/playground)
- Savings calculator: [rkgateway.dev/calculator](https://rkgateway.dev/calculator)
- Benchmark: [ReiKappel/rk-gateway-bench](https://github.com/ReiKappel/rk-gateway-bench)
- Changelog: [CHANGELOG.md](CHANGELOG.md) · Security: [SECURITY.md](SECURITY.md)
- Questions and ideas: [Discussions](https://github.com/ReiKappel/rk-gateway-public/discussions) · Bugs: [Issues](https://github.com/ReiKappel/rk-gateway-public/issues)
- X: [@ReiKappel](https://x.com/ReiKappel) · Email: [reikappel@gmail.com](mailto:reikappel@gmail.com)

<br/>

## License

RK Gateway is licensed under the [Elastic License 2.0](LICENSE). Licensor: Rei Kappel. RK Gateway is not open source software.

<div align="center">
<br/>
<sub>© 2026 Rei Kappel</sub>
</div>
