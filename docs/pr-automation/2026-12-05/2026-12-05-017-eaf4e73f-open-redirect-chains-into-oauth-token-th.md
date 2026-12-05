# Open redirect chains into OAuth token theft

- Note ID: `2026-12-05-017-eaf4e73f`
- Sequence: #17
- Generated: 2026-12-05T20:51:04Z

## Why this matters

This note tracks one check for **open redirect chains into oauth token theft**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Record the exact request that proves the issue
- [ ] Look for the same pattern in sibling endpoints
- [ ] Test with the header removed, not only modified

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-017-eaf4e73f.md`
