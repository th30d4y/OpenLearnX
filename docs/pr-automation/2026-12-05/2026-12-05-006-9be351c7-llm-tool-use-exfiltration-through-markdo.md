# LLM tool use exfiltration through markdown images

- Note ID: `2026-12-05-006-9be351c7`
- Sequence: #6
- Generated: 2026-12-05T20:51:04Z

## Why this matters

This note tracks one check for **llm tool use exfiltration through markdown images**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Diff the response body on every status change
- [ ] Verify the fix with a clean session afterwards
- [ ] Confirm impact before writing the report

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-006-9be351c7.md`
