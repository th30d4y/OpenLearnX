# GitHub Actions workflow injection via pull_request_target

- Note ID: `2026-12-05-013-bb53527d`
- Sequence: #13
- Generated: 2026-12-05T20:51:04Z

## Why this matters

This note tracks one check for **github actions workflow injection via pull_request_target**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Diff the response body on every status change
- [ ] Try the variant that reaches a privileged action
- [ ] Look for the same pattern in sibling endpoints

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-013-bb53527d.md`
