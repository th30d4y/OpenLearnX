# Next.js middleware auth bypass via static asset paths

- Note ID: `2026-12-05-017-2cac3bd2`
- Sequence: #17
- Generated: 2026-12-05T20:38:39Z

## Why this matters

This note tracks one check for **next.js middleware auth bypass via static asset paths**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Check whether caching turns it into a stored issue
- [ ] Record the exact request that proves the issue
- [ ] Verify the fix with a clean session afterwards

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-017-2cac3bd2.md`
