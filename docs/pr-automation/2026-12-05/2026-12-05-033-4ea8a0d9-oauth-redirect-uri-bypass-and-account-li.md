# OAuth redirect_uri bypass and account linking CSRF

- Note ID: `2026-12-05-033-4ea8a0d9`
- Sequence: #33
- Generated: 2026-12-05T20:38:39Z

## Why this matters

This note tracks one check for **oauth redirect_uri bypass and account linking csrf**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Look for the same pattern in sibling endpoints
- [ ] Verify the fix with a clean session afterwards
- [ ] Test with the header removed, not only modified

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-033-4ea8a0d9.md`
