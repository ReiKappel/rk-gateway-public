<div align="center">

<img src="assets/rk-logo.png" alt="RK Gateway logo" width="112" />

# RK Gateway

**AI gateway and control plane for coding agents.**<br/>
Smart routing, Agent Loop Guard and hard USD caps behind one base URL.

[![Website](https://img.shields.io/badge/website-rkgateway.dev-10b981)](https://rkgateway.dev)
[![API](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fapi.rkgateway.dev%2Fhealth&query=%24.status&label=api&color=10b981)](https://api.rkgateway.dev/health)
[![Version](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fapi.rkgateway.dev%2Fhealth&query=%24.version&prefix=v&label=version&color=27272a)](https://api.rkgateway.dev/health)
[![Benchmark](https://img.shields.io/badge/benchmark-reproducible-27272a)](https://github.com/ReiKappel/rk-gateway-bench)
[![X](https://img.shields.io/badge/X-%40ReiKappel-000000?logo=x)](https://x.com/ReiKappel)

[Website](https://rkgateway.dev) · [Playground](https://rkgateway.dev/playground) · [Calculator](https://rkgateway.dev/calculator) · [Pricing](https://rkgateway.dev/pricing) · [Benchmark](https://github.com/ReiKappel/rk-gateway-bench)

</div>

<br/>

## Why RK Gateway

Coding agents retry, loop and send simple prompts to the most expensive model.
RK Gateway sits between your agents and your providers and keeps that spend under control.

Change one line (`base_url`) in any OpenAI or Anthropic SDK. Your code stays the same.

<br/>

## Benchmark

<div align="center">
<a href="https://github.com/ReiKappel/rk-gateway-bench"><img src="assets/benchmark.png" alt="RK Gateway offline agent cost benchmark" width="860" /></a>
</div>

<br/>

| Scenario | Result |
|---|---|
| Mixed 50-request agent workload | **61.8% lower spend**<br/>$0.3500 → $0.1337 |
| Runaway agent loop, 50 requests | **90% burn prevented**<br/>$0.3500 → $0.0350 |

- In the loop scenario, 5 requests go through and 45 are blocked with HTTP 429.
- Reproduce it in about 5 seconds with Python 3.10+. No API keys, no network calls.
- Method and limits: [rk-gateway-bench](https://github.com/ReiKappel/rk-gateway-bench)

```bash
git clone https://github.com/ReiKappel/rk-gateway-bench && cd rk-gateway-bench && python3 bench.py
```

<br/>

## Quickstart

Create a free account at [rkgateway.dev](https://rkgateway.dev), connect your own OpenAI, Anthropic or OpenRouter key under **Providers & Billing**, create a virtual key (`rk-...`), then point your client at the API. RK Gateway Cloud always sends requests with your own provider key.

**OpenAI Python SDK**

```python
from openai import OpenAI

client = OpenAI(base_url="https://api.rkgateway.dev/v1", api_key="rk-your-virtual-key")
resp = client.chat.completions.create(
    model="rk-auto",
    messages=[{"role": "user", "content": "What is the weather today?"}],
)
print(resp.choices[0].message.content)
```

**curl**

```bash
curl -i https://api.rkgateway.dev/v1/chat/completions \
  -H "Authorization: Bearer rk-..." \
  -H "Content-Type: application/json" \
  -d '{"model": "rk-auto", "messages": [{"role": "user", "content": "Refactor this React component and fix the failing unit test."}]}'
```

Responses include `X-RK-Routed-Model`, `X-RK-Cost-USD` and `X-RK-Saved-USD` headers, so you see the routed model, cost and savings per call.

**Claude Code**

```bash
export ANTHROPIC_BASE_URL=https://api.rkgateway.dev
export ANTHROPIC_API_KEY=rk-your-virtual-key
export ANTHROPIC_MODEL=rk-auto   # lets RK Gateway pick the model per request
claude
```

Claude Code streams every turn, so its requests go through routing, Loop Guard and budgets but skip the response cache.

<details>
<summary><b>Cursor, Cline, Roo Code, OpenHands, LangChain, CrewAI, n8n</b></summary>

<br/>

**Cursor:** Settings, Models, API Keys. Set the OpenAI API Key to your `rk-...` key, enable "Override OpenAI Base URL" with `https://api.rkgateway.dev/v1`, then add the custom model `rk-auto`.

**Cline / Roo Code:** API Provider `OpenAI Compatible`, Base URL `https://api.rkgateway.dev/v1`, Model ID `rk-auto`.

**OpenHands**

```bash
export LLM_BASE_URL=https://api.rkgateway.dev/v1
export LLM_API_KEY=rk-your-virtual-key
export LLM_MODEL=openai/rk-auto
```

**LangChain / LangGraph**

```python
from langchain_openai import ChatOpenAI
llm = ChatOpenAI(model="rk-auto", base_url="https://api.rkgateway.dev/v1", api_key="rk-your-virtual-key")
```

**CrewAI**

```python
from crewai import LLM
llm = LLM(model="openai/auto", base_url="https://api.rkgateway.dev/v1", api_key="rk-your-virtual-key")
```

**n8n:** Credentials, OpenAI. Base URL `https://api.rkgateway.dev/v1`, API Key `rk-...`, model `rk-auto` in the OpenAI Chat Model node.

</details>

<br/>

## Self-host with Docker

The self-hosted edition ships as a public Docker image. Run it on your own server, and your traffic only goes to the providers you configure.

```bash
docker run -d --name rk-gateway -p 8000:8000 \
  -e RK_GATEWAY_ADMIN_KEY=change-me \
  -e UPSTREAM_API_KEY=sk-or-your-provider-key \
  -v rk-gateway-data:/data \
  ghcr.io/reikappel/rk-gateway:latest

curl -s http://localhost:8000/health
```

Create a virtual key for your agent, then use `http://localhost:8000/v1` as the base URL:

```bash
curl -s -X POST http://localhost:8000/admin/keys \
  -H "X-Admin-Key: change-me" -H "Content-Type: application/json" \
  -d '{"name": "my-agent"}'
```

Optional dashboard on `http://localhost:3000`:

```bash
docker run -d --name rk-dashboard -p 3000:3000 ghcr.io/reikappel/rk-gateway-dashboard:latest
```

| Variable | What it does |
|---|---|
| `RK_GATEWAY_ADMIN_KEY` | Admin key for the dashboard and the admin API. Pick a long random value. |
| `UPSTREAM_API_KEY` | Your OpenRouter key (default upstream). Or set `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GEMINI_API_KEY`, `XAI_API_KEY`, `DEEPSEEK_API_KEY`. |
| `UPSTREAM_BASE_URL` | Any OpenAI-compatible endpoint. Default `https://openrouter.ai/api/v1`. |
| `RK_LICENSE_KEY` | Your Pro or Team license key from the purchase email. |

<br/>

## Features

**Cost control**
- **Smart routing (`rk-auto`).** Simple prompts go to fast, cheap models. Code and complex reasoning stay on frontier models. OpenAI, Anthropic and xAI.
- **Agent Loop Guard.** Repeated prompts from a stuck agent are blocked with HTTP 429 before they burn budget.
- **Hard per-key USD budgets.** Monthly caps, enforced with `402 budget_exceeded`.
- **Response cache.** Exact-match cache for non-streaming requests. A cache hit costs $0.

**Reliability**
- **Provider failover chains.** Primary, then up to two fallbacks on 429, 5xx and network errors. Streaming included.
- **Per-key limits.** RPM limits and model allowlists for every virtual key.

**Security**
- **PII and secrets guard.** Redacts or blocks API keys, tokens, passwords in connection URLs, .env style secrets and personal data before a request leaves. Git remotes such as `git@github.com:owner/repo.git` are left alone.
- **Prompt injection guard.** Warn or block mode, with custom patterns per organization.
- **Teams.** Role-based access, multi-org workspaces and audit logs.

**Visibility**
- **Live Request Inspector.** Model, status, latency, tokens and cost for every request. Prompts are never shown.
- **Alerts** to Slack, Discord or any webhook at 80% and 100% of a budget, and on Loop Guard triggers.
- **Prometheus `/metrics`** and a ready Grafana dashboard.

<br/>

## See it in 27 seconds

<div align="center">
<a href="https://www.youtube.com/watch?v=VHxlXe4VVkQ"><img src="assets/demo-thumbnail.png" alt="Watch the RK Gateway 27 second demo" width="640" /></a>
</div>

<br/>

## Pricing

| Plan | Price | For |
|---|---|---|
| **Pro** | $49 / month | Commercial license, up to 3 production nodes, no virtual key cap when self-hosted, RK Gateway Cloud Pro (1M requests/month, 25 virtual keys), email support |
| **Team** | $199 / month | Everything in Pro, up to 10 developers or services, multi-org workspaces and audit export, RK Gateway Cloud Team (10M requests/month, 100 virtual keys) |

Paddle is the Merchant of Record. Cancel anytime, with a full refund within 14 days.
Full plan details: [rkgateway.dev/pricing](https://rkgateway.dev/pricing)

<br/>

## Links

- Website: [rkgateway.dev](https://rkgateway.dev)
- Live playground, no signup: [rkgateway.dev/playground](https://rkgateway.dev/playground)
- Savings calculator: [rkgateway.dev/calculator](https://rkgateway.dev/calculator)
- Guides: [rkgateway.dev/guides](https://rkgateway.dev/guides)
- Comparisons: [LiteLLM](https://rkgateway.dev/vs/litellm), [Portkey](https://rkgateway.dev/vs/portkey), [Helicone](https://rkgateway.dev/vs/helicone), [OpenRouter](https://rkgateway.dev/vs/openrouter)
- Benchmark: [ReiKappel/rk-gateway-bench](https://github.com/ReiKappel/rk-gateway-bench)
- X: [@ReiKappel](https://x.com/ReiKappel)
- Support: [reikappel@gmail.com](mailto:reikappel@gmail.com)

<br/>

## About this repository

This is the public home of RK Gateway. The gateway source code is kept private.
Questions, integration requests and bug reports are welcome in [Issues](https://github.com/ReiKappel/rk-gateway-public/issues).

<div align="center">
<br/>
<sub>© 2026 RK Gateway</sub>
</div>
