# XXE in DOCX and SVG upload processors

- Note ID: `2026-12-05-014-5321e3b6`
- Sequence: #14
- Generated: 2026-12-05T20:51:04Z

## Why this matters

This note tracks one check for **xxe in docx and svg upload processors**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Try the variant that reaches a privileged action
- [ ] Check whether caching turns it into a stored issue
- [ ] Record the exact request that proves the issue

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-014-5321e3b6.md`
