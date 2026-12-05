# CORS origin reflection with credentials

- Note ID: `2026-12-05-026-c7a6a553`
- Sequence: #26
- Generated: 2026-12-05T20:38:39Z

## Why this matters

This note tracks one check for **cors origin reflection with credentials**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Reproduce with two test accounts, never one
- [ ] Diff the response body on every status change
- [ ] Check whether caching turns it into a stored issue

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-026-c7a6a553.md`
