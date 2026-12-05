# GitHub Actions workflow injection via pull_request_target

- Note ID: `2026-12-05-006-a5968f8a`
- Sequence: #6
- Generated: 2026-12-05T20:38:39Z

## Why this matters

This note tracks one check for **github actions workflow injection via pull_request_target**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Check whether caching turns it into a stored issue
- [ ] Verify the fix with a clean session afterwards
- [ ] Try the variant that reaches a privileged action

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-006-a5968f8a.md`
