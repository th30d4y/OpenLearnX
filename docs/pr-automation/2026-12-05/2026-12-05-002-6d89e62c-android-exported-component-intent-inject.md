# Android exported component intent injection

- Note ID: `2026-12-05-002-6d89e62c`
- Sequence: #2
- Generated: 2026-12-05T20:38:39Z

## Why this matters

This note tracks one check for **android exported component intent injection**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Try the variant that reaches a privileged action
- [ ] Look for the same pattern in sibling endpoints
- [ ] Diff the response body on every status change

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-002-6d89e62c.md`
