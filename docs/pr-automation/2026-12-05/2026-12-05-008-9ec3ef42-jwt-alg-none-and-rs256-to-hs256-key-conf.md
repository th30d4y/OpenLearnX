# JWT alg none and RS256 to HS256 key confusion

- Note ID: `2026-12-05-008-9ec3ef42`
- Sequence: #8
- Generated: 2026-12-05T20:51:04Z

## Why this matters

This note tracks one check for **jwt alg none and rs256 to hs256 key confusion**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Confirm impact before writing the report
- [ ] Try the variant that reaches a privileged action
- [ ] Check the same flaw on the older API version

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-008-9ec3ef42.md`
