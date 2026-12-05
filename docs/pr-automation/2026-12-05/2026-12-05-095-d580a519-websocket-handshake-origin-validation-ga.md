# WebSocket handshake origin validation gaps

- Note ID: `2026-12-05-095-d580a519`
- Sequence: #95
- Generated: 2026-12-05T20:38:39Z

## Why this matters

This note tracks one check for **websocket handshake origin validation gaps**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Check whether caching turns it into a stored issue
- [ ] Record the exact request that proves the issue
- [ ] Diff the response body on every status change

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-095-d580a519.md`
