# IDOR in exports, webhooks and background jobs

- Note ID: `2026-12-05-020-73270b1f`
- Sequence: #20
- Generated: 2026-12-05T20:51:04Z

## Why this matters

This note tracks one check for **idor in exports, webhooks and background jobs**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Check whether caching turns it into a stored issue
- [ ] Look for the same pattern in sibling endpoints
- [ ] Diff the response body on every status change

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-020-73270b1f.md`
