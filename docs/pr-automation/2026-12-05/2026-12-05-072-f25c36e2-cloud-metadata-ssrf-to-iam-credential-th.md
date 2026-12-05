# Cloud metadata SSRF to IAM credential theft

- Note ID: `2026-12-05-072-f25c36e2`
- Sequence: #72
- Generated: 2026-12-05T20:38:39Z

## Why this matters

This note tracks one check for **cloud metadata ssrf to iam credential theft**: whether the
flaw is reachable without extra privileges, and whether it chains
into account takeover, data exposure, or code execution.

## Checks

- [ ] Verify the fix with a clean session afterwards
- [ ] Check whether caching turns it into a stored issue
- [ ] Record the exact request that proves the issue

## Result

- Status: pending
- Evidence log: `pr-automation/2026-12-05-072-f25c36e2.md`
