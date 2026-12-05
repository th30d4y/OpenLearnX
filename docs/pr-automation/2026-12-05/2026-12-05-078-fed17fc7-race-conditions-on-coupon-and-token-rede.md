# Race conditions on coupon and token redemption

- Note ID: `2026-12-05-078-fed17fc7`
- Sequence: #78
- Generated: 2026-12-05T20:38:39Z

## Why this matters

This note tracks one check for **race conditions on coupon and token redemption**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Verify the fix with a clean session afterwards
- [ ] Check the same flaw on the older API version
- [ ] Diff the response body on every status change

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-078-fed17fc7.md`
