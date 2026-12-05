# GraphQL node IDOR and field level authorization gaps

- Note ID: `2026-12-05-004-ee280d69`
- Sequence: #4
- Generated: 2026-12-05T20:51:04Z

## Why this matters

This note tracks one check for **graphql node idor and field level authorization gaps**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Try the variant that reaches a privileged action
- [ ] Check whether caching turns it into a stored issue
- [ ] Diff the response body on every status change

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-004-ee280d69.md`
