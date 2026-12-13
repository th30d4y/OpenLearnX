# OpenLearnX v3.0.2

**Release date:** 2026-12-13
**Previous release:** [v3.0.1](https://github.com/th30d4y/OpenLearnX/releases/tag/v3.0.1) (2026-11-22)
**Scope:** 374 merged pull requests and 759 commits since v3.0.1.

| Channel | Coordinates |
|---|---|
| npm (GitHub Packages) | `@th30d4y/openlearnx@3.0.2` |
| Docker (GHCR) | `ghcr.io/th30d4y/openlearnx:3.0.2` |
| GitHub release / tag | `v3.0.2` |
| Backend API (`GET /`, dashboard root) | reports `3.0.2` |

All four use the same version. The npm package and the backend are kept in step by
`backend/test_version_consistency.py`; the Docker tag and GitHub release come from the
`v3.0.2` git tag.

## Highlights

- **Security hardening across authentication, certificates, exams, quizzes, the admin
  API and the code-execution sandbox** (details below).
- **Fix for GHSA-hhqx-vwf3-c8f5**: the static pre-screen for non-Python languages could be
  bypassed with string splitting or reflection. Reported by
  [baeseungwon1010](https://github.com/baeseungwon1010).
- **Code execution now requires an account or an active exam session** and is rate limited.
- **The public leaderboard no longer exposes user IDs or wallet addresses.**
- New learner features: course catalog pagination and filtering, a coding-problem
  difficulty filter, quiz result CSV export, breadcrumbs and server-enforced quiz deadlines.
- Smart-contract improvements: certificate revocation, non-transferable certificate NFTs and
  Foundry test coverage.
- Docker/CI: GHCR publishing, pinned GitHub Actions, scheduled MongoDB backups.

## Security

> The Docker sandbox (no network, all capabilities dropped, non-root, read-only root,
> pids/memory limits) remains the security boundary for code execution. The static pre-screen
> is defence in depth.

### Code execution
- **GHSA-hhqx-vwf3-c8f5 (Medium, CWE-78).** The non-Python denylist was a plain regex, so
  `require('child'+'_process')` or Java reflection such as `Class.forName("java.lang.Run"+"time")`
  passed it. The validator now canonicalises source (folds literal concatenation, decodes
  `\x`/`\u` escapes, strips block comments), scans original and canonical text, and rejects
  dynamic-resolution primitives (non-literal `require`, `import()`, reflection, callable-by-name,
  `os/exec`/`std::process` imports). Regression tests: `backend/test_non_python_validator.py`.
- Compiler runs require an account or an exam session (#1071) and `POST /api/compiler/execute`
  is rate limited (#1017).
- Security-log false positives for submitted source code removed (#838).

### Authentication and sessions
- Wallet login nonces are single-use and short-lived (#1003); signatures verified with EIP-191
  `recover_message` (#1006); `/api/auth/wallet-login` is now an alias of the hardened
  `/api/auth/verify` (#1101).
- JWTs are decoded with HS256 only (#776); tokens of banned or suspended users are rejected
  (#782, #781); `JWT_EXPIRATION_HOURS` is honoured (#1095); token signing uses Flask
  configuration (#1056).
- Rate limiting on login, register, wallet endpoints and admin-token guessing (#1004).
- Registration validates email format and caps password length (#784, #785); image uploads are
  verified by content (#832); admin password reset generates a random password (#775).

### Data exposure
- Public leaderboard no longer returns `user_id` or `wallet_address` (#1098).
- Certificates: minting requires authentication and course completion (#1000); duplicates
  refused (#999); lookups no longer leak identity or write on read (#990, #991, #992); user
  values are HTML-escaped (#1099); throwaway-key ciphertext is never stored (#998).
- Exam and quiz: host-only endpoints need a host token (#993, #1011); test cases and
  `correct_answer` are no longer sent early (#995, #1010); submissions are bound to the join
  session and the exam window (#1031, #994).
- Exception text is no longer returned to API clients (#1001, #841).

### Platform and supply chain
- Startup fails without required secrets outside development, and dev fallback secrets live in
  a private per-user directory (#840, #1102).
- `X-Forwarded-For` is trusted only when `TRUST_PROXY_HEADERS` is set (#839); CORS no longer
  reflects arbitrary origins with credentials (#778); extra origins via `CORS_ALLOWED_ORIGINS` (#779).
- ML model pickles are verified against a SHA-256 digest before loading (#1033).
- Third-party GitHub Actions pinned to commit SHAs (#829); shell injection via
  `github.ref_name` removed from `dig.yml` (#783); `frontend/.env.local` untracked (#786).
- Admin API: generic writes to audit logs and users blocked, role/status validated
  (#1012, #1013, #1014); room and exam codes generated with `secrets` (#777).

## Added
- Course catalog pagination and filtering (#1061); course and lesson breadcrumbs (#1063);
  active-lesson highlight (#1060).
- Difficulty filter on the coding problem list (#1109); compiler draft persistence (#1042);
  smoke snippets for every language (#1070); TypeScript without package installs (#1069).
- Hosted quiz results CSV export (#1062); server-enforced quiz deadlines (#1081); duplicate
  questions excluded from generated quizzes (#1085).
- Proctoring violation reporting (#1035); wallet-auth-message and join-exam-wallet
  endpoints (#1103).
- Certificate contract: owner revocation (#1008), non-transferable NFTs (#1075), Foundry
  tests (#1076).
- Per-request API timing (#1089); schedulable MongoDB backup for Compose (#1083);
  route-level error/loading boundaries, favicon, robots.txt and manifest (#826, #827); SEO page
  titles (#677 to #680).

## Fixed
- Coding: submissions saved, correct language used, real execute/submit endpoints (#986, #987,
  #988, #1104); exam scoring against real test cases and best-submission counting (#996, #997).
- Contract: `mintCertificate` no longer records a fabricated General/100 result (#1106);
  mint failures raise `MintError` (#1023); gas estimated from the node (#1024).
- Dashboard: UTC activity dates, streak handling, defensive stats cards (#849, #836, #1108);
  username validation with case-insensitive uniqueness (#1097).
- Frontend: single token store with 401 handling (#1091, #1100); shared API origin (#1058);
  rate-limit feedback (#1088); error boundary retry (#1107).
- Courses: consistent course resolution across modules and activity endpoints (#1092).
- Build: `pnpm` lockfile installs in CI (#1027), root-context backend Dockerfile (#1026),
  `eth_abi` dependency range (#1030), Next.js 16 lint (#1049).

## Upgrade notes
- **Breaking (API):** `GET /api/dashboard/global-leaderboard` no longer returns `user_id` or
  `wallet_address`; use the new opaque `public_id`.
- **Breaking (API):** `POST /api/compiler/execute` rejects anonymous callers. Send a valid JWT
  or an active exam `exam_code` and `session_id`.
- Outside development the backend refuses to start without `SECRET_KEY`, `JWT_SECRET_KEY`
  and `ADMIN_TOKEN`.
- Set `CORS_ALLOWED_ORIGINS` for extra frontend origins and `TRUST_PROXY_HEADERS` only behind a
  trusted proxy.

## Install

```bash
npm install @th30d4y/openlearnx@3.0.2
docker pull ghcr.io/th30d4y/openlearnx:3.0.2
```

## Contributors

OpenLearnX v3.0.2 is the work of the whole team. Thank you.

### Core team (organisation members)

| Contributor | GitHub | Role in this release |
|---|---|---|
| Stalin | [@0x5t4l1n](https://github.com/0x5t4l1n) | Maintainer; 305 merged PRs and the release |
| Harshitha Shree | [HARSHITHA-SREE](https://github.com/HARSHITHA-SREE) | Co-author across the release |
| Harini | [harriiinnii](https://github.com/harriiinnii) | Co-author across the release |
| Rohit Surya A T | [RohitSurya2809](https://github.com/RohitSurya2809) | Co-author across the release |
| Reginald Alfret V | [reginaldalfret](https://github.com/reginaldalfret) | 10 merged PRs: SEO titles, exception-handling cleanups, API base URL fix |
| jothiwilfra | [jothiwilfra](https://github.com/jothiwilfra) | Team member |
| rootcrypt | [rootcrypt](https://github.com/rootcrypt) | Team member |
| Darkangle999 | [Darkangle999](https://github.com/Darkangle999) | Team member |
| Hira | [HiraHQ](https://github.com/HiraHQ) | Co-author (internal account) |

### Community contributors
- **Thevindu Fernando** ([ThevinduFernando2003](https://github.com/ThevinduFernando2003)) -
  6 PRs: configurable API base URLs across quiz, coding, course and admin pages, exam-code
  redirect fix, Greetings workflow fix.
- **Flávio Martil** ([flaviomartil](https://github.com/flaviomartil)) - 2 PRs: frontend 401
  handling and token unification (#1091), course resolution fix (#1092).

### Security reporter
- **baeseungwon1010** ([profile](https://github.com/baeseungwon1010)) - reported
  GHSA-hhqx-vwf3-c8f5.

### Automation
- Dependabot (51 dependency updates) and GitHub Actions.

**Full changelog:** https://github.com/th30d4y/OpenLearnX/compare/v3.0.1...v3.0.2
