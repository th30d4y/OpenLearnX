# Android exported component intent injection

- Note ID: `2026-12-05-062-a578f48e`
- Sequence: #62
- Generated: 2026-12-05T20:38:39Z

## Why this matters

This note tracks one check for **android exported component intent injection**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Verify the fix with a clean session afterwards
- [ ] Reproduce with two test accounts, never one
- [ ] Record the exact request that proves the issue

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-062-a578f48e.md`
