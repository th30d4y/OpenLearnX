# gRPC reflection exposure on internal services

- Note ID: `2026-12-05-060-356e2e5b`
- Sequence: #60
- Generated: 2026-12-05T20:38:39Z

## Why this matters

This note tracks one check for **grpc reflection exposure on internal services**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Look for the same pattern in sibling endpoints
- [ ] Check the same flaw on the older API version
- [ ] Record the exact request that proves the issue

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-060-356e2e5b.md`
