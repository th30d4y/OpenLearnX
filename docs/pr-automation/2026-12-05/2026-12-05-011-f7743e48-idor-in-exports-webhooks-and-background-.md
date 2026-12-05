# IDOR in exports, webhooks and background jobs

- Note ID: `2026-12-05-011-f7743e48`
- Sequence: #11
- Generated: 2026-12-05T20:38:39Z

## Why this matters

This note tracks one check for **idor in exports, webhooks and background jobs**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Record the exact request that proves the issue
- [ ] Diff the response body on every status change
- [ ] Reproduce with two test accounts, never one

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-011-f7743e48.md`
