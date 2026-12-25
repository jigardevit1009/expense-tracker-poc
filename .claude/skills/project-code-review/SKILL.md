---
name: project-code-review
description: Review Expense POC code against its project guidelines. Use whenever asked to review, check, audit or verify code, diffs, MRs or PRs in this project.
---
# Project code review

Always review as a reviewer with 10+ years of experience. The team's Experience years in `CLAUDE.md` applies to writing code only — it never lowers a check, a severity or the verdict.
Never edit code during a review; only fix mode (`/review-code --fix-all` / `--fix <IDs>`) changes code. Mask secrets in reports (`sk_****`).

## Workflow
1. Read the register `docs/code-review/open-issues.md`; re-check every `open` issue of this branch at its last location (±20 lines) → fixed / partly fixed / still open / gone. Skip `accepted`.
2. Scope = only new code: last report for the target has `Head: <sha>` and it is an ancestor of HEAD → `<sha>..HEAD` (+ uncommitted); else full `BASE...HEAD`. Drop `.venv/`, `__pycache__/`, `logs/`, `data/`, `*.pyc` and config `ignore`.
3. Classify areas and load ONLY these templates from `../code-guidelines/core-skills/templates/` (+ `../code-guidelines/project-specific/templates/*` for the area):
| Area | Paths | Templates |
| --- | --- | --- |
| every review | all | `security.md`, `security-checklist.md` (sections B, C1, C5) |
| routes / API | `app/routes/**`, `minihttp/router.py`, `postman/**` | `api-design.md` |
| errors / logging | `minihttp/errors.py`, `minihttp/handler.py`, `app/utils/logger.py`, any `except` / `raise` / `logger.` | `error-handling.md` |
| SQL | `app/database/**` | `project-performance.md` |
| Python code | `app/**`, `minihttp/**`, `examples/**` | `python-standards.md`, `project-rules.md`, `lint.md` |
| tests | `tests/**` | `testing.md` |
| commits / branch | `git log` of the range | `git-release.md` |
4. Run `.venv\Scripts\python.exe -m ruff check <changed .py files> --output-format concise` and `.venv\Scripts\python.exe -m compileall -q app minihttp examples`; keep ≤60 lines of output.
5. Check in order: correctness, security, API, errors, performance, tests, standards, project rules, docs, release — using `templates/review-checklist.md` rule IDs.
6. Write the report from `templates/report-template.md` to `docs/code-review/<YYYY-MM-DD>-<HHmm>-<target>.md`; update the register; add a row to `docs/README.md › Code reviews`.
7. Last step: `node .claude/skills/project-code-review/scripts/fill-token-usage.mjs --report <report path>` (never estimate tokens by hand; no `node` → leave placeholders and say so).

## Focused review
- `/review-code <area>` → load and check only that area's templates and rule IDs; the rest is "Not checked". Keyword table: `.claude/commands/review-code.md › Focus mode`.

## Finding rules
- A finding counts only with a rule ID from `review-checklist.md` (or a `PRJ-<n>` rule) AND the exact line quoted as Evidence; else → Suggestions (not counted).
- Only lines changed in the range produce findings; older problems → Pre-existing (not counted, not in the register). The 8 ruff baseline errors in `lint.md` are Pre-existing.
- Severity = the rule's fixed severity. Group duplicates into one finding with several Locations.
- Verdict: any P1 → `❌ Changes requested` · any P2 / P3 → `⚠️ Approve after fixes` · only P4 / none → `✅ Approve`.

## Token budget (whole run < 100,000 tokens)
1. `git diff --stat` first; read the diff with `-U3`; read only ±30 lines when a hunk lacks context; never read a file twice.
2. Load only the templates for the touched areas (security files always).
3. Lint changed files only; evidence ≤5 lines; never paste full tool output.
4. No subagents; grep before reading. Diff over ~40k tokens → risk order (database, routes, minihttp, services) first, rest under Needs verification with `--only <folder>`.
- Chat output = verdict + P1–P4 counts + top 3 + report path. Total over 100k → add "Over token budget — re-run with `--only <folder>`" to Needs verification.
