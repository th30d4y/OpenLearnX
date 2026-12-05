# Next.js middleware auth bypass via static asset paths

- Note ID: `2026-12-05-077-dfbf43f2`
- Sequence: #77
- Generated: 2026-12-05T20:38:39Z

## Why this matters

This note tracks one check for **next.js middleware auth bypass via static asset paths**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Check the same flaw on the older API version
- [ ] Diff the response body on every status change
- [ ] Record the exact request that proves the issue

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-077-dfbf43f2.md`
