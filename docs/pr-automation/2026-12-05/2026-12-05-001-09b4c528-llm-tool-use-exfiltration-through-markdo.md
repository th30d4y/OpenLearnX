# LLM tool use exfiltration through markdown images

- Note ID: `2026-12-05-001-09b4c528`
- Sequence: #1
- Generated: 2026-12-05T20:34:27Z

## Why this matters

This note tracks one check for **llm tool use exfiltration through markdown images**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Try the variant that reaches a privileged action
- [ ] Test with the header removed, not only modified
- [ ] Diff the response body on every status change

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-001-09b4c528.md`
