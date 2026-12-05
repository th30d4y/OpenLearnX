# GraphQL node IDOR and field level authorization gaps

- Note ID: `2026-12-05-081-599062aa`
- Sequence: #81
- Generated: 2026-12-05T20:38:39Z

## Why this matters

This note tracks one check for **graphql node idor and field level authorization gaps**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Try the variant that reaches a privileged action
- [ ] Check the same flaw on the older API version
- [ ] Record the exact request that proves the issue

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-081-599062aa.md`
