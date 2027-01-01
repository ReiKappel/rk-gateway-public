# Security Policy

## Reporting a vulnerability

Please report security issues privately by email to **reikappel@gmail.com**. Do not open a public issue for a vulnerability.

Include what you found, the affected version (`curl -s http://localhost:8000/health` shows it) and steps to reproduce. You will get a reply within 72 hours. Fixes ship in a new Docker image and are listed in the [changelog](CHANGELOG.md).

## Supported versions

Security fixes go into the latest release of `ghcr.io/reikappel/rk-gateway`. Please run the `latest` tag or the newest version tag.

## Scope

- The self-hosted gateway and dashboard images
- RK Gateway Cloud at rkgateway.dev and api.rkgateway.dev

Please do not run load tests or automated scanners against RK Gateway Cloud.
