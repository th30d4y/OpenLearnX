# Kubernetes service account token audience abuse

- Note ID: `2026-12-05-039-d8ed0499`
- Sequence: #39
- Generated: 2026-12-05T20:38:39Z

## Why this matters

This note tracks one check for **kubernetes service account token audience abuse**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Record the exact request that proves the issue
- [ ] Try the variant that reaches a privileged action
- [ ] Confirm impact before writing the report

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-039-d8ed0499.md`
