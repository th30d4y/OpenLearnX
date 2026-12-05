# JWT alg none and RS256 to HS256 key confusion

- Note ID: `2026-12-05-087-0dac13cd`
- Sequence: #87
- Generated: 2026-12-05T20:38:39Z

## Why this matters

This note tracks one check for **jwt alg none and rs256 to hs256 key confusion**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Reproduce with two test accounts, never one
- [ ] Confirm impact before writing the report
- [ ] Diff the response body on every status change

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-087-0dac13cd.md`
