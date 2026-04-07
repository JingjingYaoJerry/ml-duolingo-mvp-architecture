# Product scope (locked for MVP)

## Platform

- **Primary**: Web app as a **responsive PWA** (service worker + manifest in a later polish pass; MVP ships as a SPA with installable manifest stub).
- **Native**: Out of scope for MVP; same REST API can serve future thin clients.

## Monetization

- **MVP**: No payment integration. Schema includes optional `subscription_tier` on users for future gating (`free` default).
- **Future**: Subscription or ads—feature flags and billing webhooks plug in without changing core learning tables.

## Code execution

- **MVP**: **Self-hosted** grading in an isolated **subprocess** with resource limits (`timeout`, no network in harness). Suitable for local dev and small deployments.
- **Production path**: Swap the runner for **gVisor/Firecracker/Docker** workers behind the same job queue contract; API and lesson JSON stay unchanged.

## Time zones

- **Streaks and daily goals**: Computed using the user’s **`timezone` string** (IANA, e.g. `America/New_York`) with a documented fallback to `UTC` if invalid.
