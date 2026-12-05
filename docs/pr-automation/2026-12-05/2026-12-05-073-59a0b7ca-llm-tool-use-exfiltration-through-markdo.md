# LLM tool use exfiltration through markdown images

- Note ID: `2026-12-05-073-59a0b7ca`
- Sequence: #73
- Generated: 2026-12-05T20:38:39Z

## Why this matters

This note tracks one check for **llm tool use exfiltration through markdown images**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Diff the response body on every status change
- [ ] Check the same flaw on the older API version
- [ ] Confirm impact before writing the report

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-073-59a0b7ca.md`
