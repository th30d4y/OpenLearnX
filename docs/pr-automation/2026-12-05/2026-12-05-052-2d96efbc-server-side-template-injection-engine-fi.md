# Server side template injection engine fingerprinting

- Note ID: `2026-12-05-052-2d96efbc`
- Sequence: #52
- Generated: 2026-12-05T20:38:39Z

## Why this matters

This note tracks one check for **server side template injection engine fingerprinting**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Diff the response body on every status change
- [ ] Try the variant that reaches a privileged action
- [ ] Test with the header removed, not only modified

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-052-2d96efbc.md`
