# IDOR in exports, webhooks and background jobs

- Note ID: `2026-12-05-041-9bfc604c`
- Sequence: #41
- Generated: 2026-12-05T20:38:39Z

## Why this matters

This note tracks one check for **idor in exports, webhooks and background jobs**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Record the exact request that proves the issue
- [ ] Look for the same pattern in sibling endpoints
- [ ] Reproduce with two test accounts, never one

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-041-9bfc604c.md`
