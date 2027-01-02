# Changelog

## 1.11.0 (2027-01-02)

- **USD cap reservations.** Estimated max cost is reserved before each request, so concurrent requests can no longer overshoot a monthly, daily, session, key or organization cap. If a provider bills more tokens than the estimate, spend can exceed the cap by at most that difference on in-flight requests, and the next request is blocked. Cache hits do not reserve. Errors and disconnects release the hold.
- **Optional PII guard.** Detects Google API keys, labeled AWS secret keys, Azure account keys, IBANs and several other cloud tokens. The dashboard warns when the effective mode is off. Default remains off because coding-agent prompts often contain example secrets.
- **Loop Guard with Redis.** Repeat checks stay consistent across workers when `REDIS_URL` is set. Context-growth history is stored in Redis. If Redis is configured and down, Loop Guard fails closed with HTTP 503.
- **License status.** Self-hosted license status reports the Elastic License 2.0 edition and the Self-Hosted Free plan. Existing issued keys still verify.
- **Request limits.** Request body size, `max_tokens` and stream duration are configurable limits.

## 1.10.1 (2027-01-02)

- **Honest public copy.** The hero is "Stop runaway coding agents before they burn your budget." Linked public cases are the GitHub claude-code issue that reports about $1,818 over two days, and the Reddit post that reports about $2.1k over 17 hours.
- **USD caps.** Caps are no longer described as hard. New requests are blocked once recorded spend reaches the cap. An unset `max_tokens` reserves 512 output tokens. Streaming cost is recorded when the stream ends.
- **Cache and privacy.** Streaming cache applies when temperature is 0.2 or lower and the request is otherwise cacheable. Request logs do not store prompts. The response cache stores response text for the cache TTL.
- **PII guard.** The guard is opt-in and off by default.
- **Benchmark.** Public docs lead with the 500-request 8.74% result and the honest routing range.

## 1.10.0 (2027-01-02)

- **Runaway-bill protection.** Daily, monthly and per-session USD caps reject a request that would pass a key or workspace budget with HTTP 402, before the provider call. Session caps use `X-RK-Session`.
- **Loop Guard v2.** HTTP 429 now covers repeated prompts, repeated identical tool calls, runaway context growth and session loops.
- **Codex via `/v1/responses`.** Codex and other Responses clients can point at the gateway with `wire_api = "responses"`. Docs: [rkgateway.dev/docs/responses](https://rkgateway.dev/docs/responses).
- **Cost attribution.** Agencies can attribute spend with `X-RK-Tags`, `X-RK-Customer` and `X-RK-User`.
- **Streaming response cache.** Exact-match cache hits can replay as SSE. `X-RK-Cache` reports HIT or MISS, including streaming requests.
- **Honest routing range.** Public docs report about 9% savings on the 500-request heavy coding benchmark and up to about 62% on the older 50-request synthetic mock. See [rk-gateway-bench](https://github.com/ReiKappel/rk-gateway-bench) and [rkgateway.dev/calculator](https://rkgateway.dev/calculator).
- **Docs and migration pages.** Current setup lives at [rkgateway.dev/docs](https://rkgateway.dev/docs). Migration maps: [Portkey](https://rkgateway.dev/migrate/portkey) and [Helicone](https://rkgateway.dev/migrate/helicone).

## 1.9.3 (2027-01-01)

- **Pro to Team upgrade.** Upgrading from Pro to Team now switches your existing subscription in place. You pay only the prorated difference, and your organization never drops to Free in between.

## 1.9.2 (2027-01-01)

- **Sign up.** Registering with an email that already has an account now offers a "Sign in instead?" link that opens the sign-in form with the email filled in.

## 1.9.1 (2027-01-01)

- **Pro license and organizations.** A Pro license key now unlocks multi-organization workspaces for up to 5 organizations on your own servers. Team keeps up to 100 organizations and audit log export. Self-Hosted Free is unchanged.

## 1.9.0 (2027-01-01)

- **License: Elastic License 2.0.** RK Gateway 1.9.0 and later are licensed under ELv2. Self-Hosted Free stays free for internal and commercial use on your own servers. Versions up to 1.8.1 were published under AGPL-3.0-or-later, and copies of those versions keep that license.
- **Compiled Docker image.** The gateway image now ships compiled modules instead of Python source. Same environment variables, port 8000, non-root user, health check and data volume.
- **`rk-gateway` command in the image:** `docker exec rk-gateway rk-gateway --version` and `rk-gateway keygen`.
- **Honest pricing.** Pro and Team list only what they include: the matching RK Gateway Cloud plan, support and a license key. A Team key unlocks multi-organization workspaces and audit log export on self-hosted deployments.
- **Install from Docker.** The PyPI package is no longer updated. Use `ghcr.io/reikappel/rk-gateway`.

## 1.8.1 (2027-01-01)

- The free plan is called Self-Hosted Free everywhere.

## 1.8.0 (2027-01-01)

- Site, guides, pricing and FAQ texts match what the gateway does.
- Mobile navigation and layout fixes.
- PII guard: git remotes such as `git@github.com:owner/repo.git` are no longer treated as emails, passwords in connection URLs and `.env` style secrets are redacted.

## 1.7.2 (2027-01-01)

- Billing: late Paddle events no longer change a plan, a second purchase of the same plan is blocked, a welcome page follows checkout.
- Login attempt limits, and logout or password reset end old sessions.

## 1.7.1 (2027-01-01)

- Private and metadata addresses are rejected as custom upstream URLs.
- Clear error when no provider key is configured.
- Loop Guard compares whole agent turns, so legitimate tool loops are no longer blocked.
- Email verification for purchases and OAuth sign-in.
