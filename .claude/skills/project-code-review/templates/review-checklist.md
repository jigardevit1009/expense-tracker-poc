# Review checklist — fixed rule IDs and severities

IDs never change or get reused; new checks take the next free number of their prefix. Details live in the linked templates.

## Security — `security-checklist.md`
- `SEC-A1`…`SEC-A17` = section A items in order. Not applicable: the project has no UI.
| ID | Check (section B, in order) | Sev |
| --- | --- | --- |
| SEC-B1 | Every input validated (body via validator, query via `get_int` / helpers) | P2 |
| SEC-B2 | Max lengths, ranges, body size limit enforced | P2 |
| SEC-B3 | Authentication on non-public endpoints (when auth exists) | P1 |
| SEC-B4 | Ownership checked on resource access (owner rules, IDOR) | P1 |
| SEC-B5 | No role checks from client flags | P1 |
| SEC-B6 | Token checks (when tokens exist) | P1 |
| SEC-B7 | No hard-coded or committed secrets | P1 |
| SEC-B8 | `.env` git-ignored, `.env.example` up to date | P2 |
| SEC-B9 | No stack trace / SQL / path in error responses | P2 |
| SEC-B10 | Rate limiting on expensive endpoints | P3 |
| SEC-B11 | CORS only known origins | P2 |
| SEC-B12 | No SSRF from user input | P1 |
| SEC-B13 | No user input in shell commands | P1 |
| SEC-B14 | Uploads checked (none today) | P2 |
| SEC-B15 | Audit log for security-relevant actions | P4 |
| C1-1 | No values concatenated / interpolated into SQL (`%s` only) | P1 |
| C1-2 | No raw-query escape hatch with user input | P1 |
| C1-3 | Identifiers via `sql.Identifier` or a hard-coded allowlist | P1 |
| C1-4 | `LIKE` / `ILIKE` input escapes `%` and `_` | P3 |
| C1-5 | App DB user least privilege | P3 |
| C1-6 | No real data / credentials in `schema.sql` / `seed.sql` | P2 |
| C5-1 | Connection settings from `.env` via `settings` | P2 |
| C5-2 | Passwords hashed (when stored) | P1 |
| C5-3 | Sensitive columns protected | P3 |
| C5-4 | Queries scoped by `user_id` where data is per user | P2 |
| C5-5 | Max page size enforced (`MAX_PAGE_SIZE`) | P2 |

## Code areas
| ID | Check | Sev | Source |
| --- | --- | --- | --- |
| COR-1 | Logic bug: wrong result, wrong status, crash on valid input | P2 | `python-standards.md` |
| COR-2 | Money uses `Decimal` / `Money`, never `float` | P2 | `python-standards.md › Models` |
| COR-3 | Transaction used for multi-statement writes (`get_transaction`) | P2 | `project-performance.md › Connections` |
| COR-4 | PUT checks existence (404) before body errors | P3 | `api-design.md › Status codes` |
| COR-5 | No mutable default arguments | P3 | `python-standards.md › Functions` |
| PERF-1 | Filtering / paging / aggregation done in SQL | P3 | `project-performance.md › Queries` |
| PERF-2 | No query inside a loop (N+1) | P2 | `project-performance.md › Queries` |
| PERF-3 | New frequent filter has an index | P3 | `project-performance.md › Queries` |
| PERF-4 | List endpoint paged on the server (large-list rule) | P3 | `project-performance.md › Large lists` |
| TST-1 | New / changed endpoint or service function without a test | P3 | `testing.md` |
| TST-2 | Test file outside `tests/unit` / `tests/integration` or not named `test_<module>.py` | P3 | `testing.md › Layout` |
| TST-3 | Integration test does not clean up its data | P3 | `testing.md` |
| TST-4 | Existing assertion weakened to pass | P2 | `testing.md` |
| STD-1 | Module / class / public function without a docstring | P4 | `python-standards.md` |
| STD-2 | Import groups out of order | P4 | `python-standards.md › Imports` |
| STD-3 | `minihttp/` imports from `app/` | P2 | `python-standards.md › Imports` |
| STD-4 | Layer breach: SQL or validation in a route, repository in a service | P3 | `python-standards.md › Layers` |
| STD-5 | Banned pattern (`project-rules.md › Banned patterns`) | P3 | `project-rules.md` |
| STD-6 | New runtime dependency without approval | P2 | `project-rules.md` |
| STD-7 | Naming style broken | P4 | `python-standards.md › Naming` |
| LINT-1 | ruff error in changed lines (incl. C901 / PLR0912 / PLR0913 / PLR0915 / F401 / F841) | P2 | `lint.md` |
| LINT-2 | `compileall` fails | P1 | `lint.md` |
| LINT-3 | `# noqa` without rule code and reason | P3 | `lint.md` |
| DOC-1 | Behaviour change without updating `docs/features/` or the `documentation/` step guide | P4 | `core-skills/SKILL.md › Docs first` |
| DOC-2 | Route change without updating the Postman collection | P3 | `api-design.md › Contract` |
| REL-1 | Commit header not an imperative sentence | P4 | `git-release.md` |
| REL-2 | `.env`, `logs/`, `data/` or `.venv/` committed | P1 | `git-release.md` |
| REL-3 | Commit header has no `ticketPattern` match (check off: `null`) | P3 | `git-release.md` |
| REL-4 | Branch name does not match `branchPattern` (check off: `null`) | P4 | `git-release.md` |

## API — `api-design.md` (API-1…API-9, severities there)
## Errors — `error-handling.md` (ERR-1…ERR-7, severities there; ERR-8 not used: no UI)
## Header comment — `project-rules.md › Header comment`
| ID | Check | Sev |
| --- | --- | --- |
| CMT-1 | Header or tag missing | P4 |
| CMT-2 | `@author` or `@since` overwritten / filled | P3 |
| CMT-3 | `@maintainer` / `@updated` not updated | P4 |

## Project lead rules
- `PRJ-<n>` from `../code-guidelines/project-specific/SKILL.md`, with their own severity.
