# JWT alg none and RS256 to HS256 key confusion

- Note ID: `2026-12-05-027-0b1a2b31`
- Sequence: #27
- Generated: 2026-12-05T20:38:39Z

## Why this matters

This note tracks one check for **jwt alg none and rs256 to hs256 key confusion**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Confirm impact before writing the report
- [ ] Diff the response body on every status change
- [ ] Test with the header removed, not only modified

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-027-0b1a2b31.md`
