# Host header poisoning in password reset emails

- Note ID: `2026-12-05-079-2ea7cd70`
- Sequence: #79
- Generated: 2026-12-05T20:38:39Z

## Why this matters

This note tracks one check for **host header poisoning in password reset emails**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Check the same flaw on the older API version
- [ ] Look for the same pattern in sibling endpoints
- [ ] Verify the fix with a clean session afterwards

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-079-2ea7cd70.md`
