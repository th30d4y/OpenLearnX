# OAuth redirect_uri bypass and account linking CSRF

- Note ID: `2026-12-05-009-a4012988`
- Sequence: #9
- Generated: 2026-12-05T20:51:04Z

## Why this matters

This note tracks one check for **oauth redirect_uri bypass and account linking csrf**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Test with the header removed, not only modified
- [ ] Check whether caching turns it into a stored issue
- [ ] Diff the response body on every status change

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-009-a4012988.md`
