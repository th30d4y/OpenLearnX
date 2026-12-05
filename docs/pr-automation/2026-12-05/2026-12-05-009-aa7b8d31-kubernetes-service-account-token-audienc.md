# Kubernetes service account token audience abuse

- Note ID: `2026-12-05-009-aa7b8d31`
- Sequence: #9
- Generated: 2026-12-05T20:38:39Z

## Why this matters

This note tracks one check for **kubernetes service account token audience abuse**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Look for the same pattern in sibling endpoints
- [ ] Check the same flaw on the older API version
- [ ] Diff the response body on every status change

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-009-aa7b8d31.md`
