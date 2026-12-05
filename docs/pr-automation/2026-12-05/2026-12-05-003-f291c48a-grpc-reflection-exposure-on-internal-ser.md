# gRPC reflection exposure on internal services

- Note ID: `2026-12-05-003-f291c48a`
- Sequence: #3
- Generated: 2026-12-05T20:51:04Z

## Why this matters

This note tracks one check for **grpc reflection exposure on internal services**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Test with the header removed, not only modified
- [ ] Diff the response body on every status change
- [ ] Check the same flaw on the older API version

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-003-f291c48a.md`
