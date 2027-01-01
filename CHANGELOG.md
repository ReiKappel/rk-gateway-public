# Changelog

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
