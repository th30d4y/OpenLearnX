# Next.js middleware auth bypass via static asset paths

- Note ID: `2026-12-05-047-130d1ba1`
- Sequence: #47
- Generated: 2026-12-05T20:38:39Z

## Why this matters

This note tracks one check for **next.js middleware auth bypass via static asset paths**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Test with the header removed, not only modified
- [ ] Try the variant that reaches a privileged action
- [ ] Record the exact request that proves the issue

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-047-130d1ba1.md`
