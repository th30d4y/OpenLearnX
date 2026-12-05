# WebSocket handshake origin validation gaps

- Note ID: `2026-12-05-065-7a828ffc`
- Sequence: #65
- Generated: 2026-12-05T20:38:39Z

## Why this matters

This note tracks one check for **websocket handshake origin validation gaps**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Reproduce with two test accounts, never one
- [ ] Look for the same pattern in sibling endpoints
- [ ] Check whether caching turns it into a stored issue

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-065-7a828ffc.md`
