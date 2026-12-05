# XXE in DOCX and SVG upload processors

- Note ID: `2026-12-05-100-0d25d22e`
- Sequence: #100
- Generated: 2026-12-05T20:38:39Z

## Why this matters

This note tracks one check for **xxe in docx and svg upload processors**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Check the same flaw on the older API version
- [ ] Check whether caching turns it into a stored issue
- [ ] Record the exact request that proves the issue

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-100-0d25d22e.md`
