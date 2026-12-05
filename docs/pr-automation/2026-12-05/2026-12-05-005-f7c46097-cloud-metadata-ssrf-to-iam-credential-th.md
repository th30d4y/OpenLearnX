# Cloud metadata SSRF to IAM credential theft

- Note ID: `2026-12-05-005-f7c46097`
- Sequence: #5
- Generated: 2026-12-05T20:51:04Z

## Why this matters

This note tracks one check for **cloud metadata ssrf to iam credential theft**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Test with the header removed, not only modified
- [ ] Confirm impact before writing the report
- [ ] Look for the same pattern in sibling endpoints

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-005-f7c46097.md`
