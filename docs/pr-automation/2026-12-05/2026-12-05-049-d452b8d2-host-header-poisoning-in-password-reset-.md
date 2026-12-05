# Host header poisoning in password reset emails

- Note ID: `2026-12-05-049-d452b8d2`
- Sequence: #49
- Generated: 2026-12-05T20:38:39Z

## Why this matters

This note tracks one check for **host header poisoning in password reset emails**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Test with the header removed, not only modified
- [ ] Try the variant that reaches a privileged action
- [ ] Diff the response body on every status change

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-049-d452b8d2.md`
