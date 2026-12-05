# SSRF through PDF and image generators

- Note ID: `2026-12-05-067-4c594506`
- Sequence: #67
- Generated: 2026-12-05T20:38:39Z

## Why this matters

This note tracks one check for **ssrf through pdf and image generators**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Look for the same pattern in sibling endpoints
- [ ] Reproduce with two test accounts, never one
- [ ] Try the variant that reaches a privileged action

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-067-4c594506.md`
