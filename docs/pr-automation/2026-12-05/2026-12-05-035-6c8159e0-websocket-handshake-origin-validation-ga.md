# WebSocket handshake origin validation gaps

- Note ID: `2026-12-05-035-6c8159e0`
- Sequence: #35
- Generated: 2026-12-05T20:38:39Z

## Why this matters

This note tracks one check for **websocket handshake origin validation gaps**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Reproduce with two test accounts, never one
- [ ] Check the same flaw on the older API version
- [ ] Try the variant that reaches a privileged action

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-035-6c8159e0.md`
