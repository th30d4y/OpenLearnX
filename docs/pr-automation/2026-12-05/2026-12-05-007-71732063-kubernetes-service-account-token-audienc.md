# Kubernetes service account token audience abuse

- Note ID: `2026-12-05-007-71732063`
- Sequence: #7
- Generated: 2026-12-05T20:51:04Z

## Why this matters

This note tracks one check for **kubernetes service account token audience abuse**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Check the same flaw on the older API version
- [ ] Test with the header removed, not only modified
- [ ] Check whether caching turns it into a stored issue

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-007-71732063.md`
