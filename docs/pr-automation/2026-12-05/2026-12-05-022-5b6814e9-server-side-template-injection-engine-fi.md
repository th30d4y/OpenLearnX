# Server side template injection engine fingerprinting

- Note ID: `2026-12-05-022-5b6814e9`
- Sequence: #22
- Generated: 2026-12-05T20:38:39Z

## Why this matters

This note tracks one check for **server side template injection engine fingerprinting**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Record the exact request that proves the issue
- [ ] Diff the response body on every status change
- [ ] Check the same flaw on the older API version

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-022-5b6814e9.md`
