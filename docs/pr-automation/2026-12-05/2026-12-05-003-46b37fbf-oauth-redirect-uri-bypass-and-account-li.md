# OAuth redirect_uri bypass and account linking CSRF

- Note ID: `2026-12-05-003-46b37fbf`
- Sequence: #3
- Generated: 2026-12-05T20:38:39Z

## Why this matters

This note tracks one check for **oauth redirect_uri bypass and account linking csrf**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Test with the header removed, not only modified
- [ ] Record the exact request that proves the issue
- [ ] Try the variant that reaches a privileged action

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-003-46b37fbf.md`
