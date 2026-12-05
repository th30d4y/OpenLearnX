# IDOR in exports, webhooks and background jobs

- Note ID: `2026-12-05-071-2824a3df`
- Sequence: #71
- Generated: 2026-12-05T20:38:39Z

## Why this matters

This note tracks one check for **idor in exports, webhooks and background jobs**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Verify the fix with a clean session afterwards
- [ ] Look for the same pattern in sibling endpoints
- [ ] Test with the header removed, not only modified

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-071-2824a3df.md`
