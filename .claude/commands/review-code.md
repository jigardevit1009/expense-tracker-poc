---
description: Review Expense POC changes (branch, paths, PR, full branch) against the project guidelines, or fix findings from a saved report.
argument-hint: "[focus areas] [files/folders... | MR-number | branch | full <branch> [paths]] [--focus areas] [--only folder] [--base branch] [--full-recheck] [--accept <ID> \"reason\"] [--fix-all | --fix <IDs>] [--report path]"
---
Use the `project-code-review` skill and `templates/report-template.md`. Arguments: $ARGUMENTS

## Base and range
- Base: `--base` → `.claude/review-config.json` `baseBranch` (`main`) → `origin/HEAD` → `develop` / `main`.
- Remote `origin` exists → `git fetch origin --prune`, `BASE=origin/<base>`; no remote → local `<base>` (say so).
- Register first (skill steps 1–2): read `docs/code-review/open-issues.md`, re-check open issues, then review only `<last Head>..HEAD` when that Head is an ancestor of HEAD; else the full range.
- `--full-recheck` → ignore the last Head (register still used). `--accept <ID> "reason"` → set that register row `accepted` + reason + date; no review.

## Modes (three-dot `BASE...X`)
- empty → `BASE...HEAD` + uncommitted + untracked files.
- paths → same, `-- <paths>`; no changes there → review those files fully.
- number → PR: ask once (AskUserQuestion): No description · use the PR's own (`gh pr view <n> --json title,body`, TODO: confirm — `gh` not installed) · typed. Diff: `git fetch origin pull/<n>/head:mr-<n>` (`gh pr diff <n>` once `gh` is installed). Description → fetch to `mr-<n>`, review `BASE...mr-<n>`, split it into R1, R2… → ✅ done / ⚠️ partial (P3) / ❌ missing (P2); out-of-scope changes → P4; fill `Requirement coverage`. Focused review → skip the question.
- branch → `BASE...origin/<branch>`.
- `full <branch> [paths]` → `git ls-tree -r --name-only <branch>` + `git show <branch>:<file>`; always full range; no branch-name check.
- `--only <folder>` → filter any mode.
- Skip `.venv/`, `__pycache__/`, `*.pyc`, `logs/`, `data/`, `.agents/`, config `ignore`. Over 300 files → show the plan and ask.
- Name checks: `ticketPattern` / `branchPattern` are `null` → REL-3 / REL-4 skipped.

## Report
- Save to `docs/code-review/<YYYY-MM-DD>-<HHmm>-<target>.md` (target = branch / `mr-<n>` / `full-<branch>` / first path, `/` → `-`; focused review adds `-<focus>`). Never overwrite (add `-2`). Every verified finding, no cap.
- Last step: `node .claude/skills/project-code-review/scripts/fill-token-usage.mjs --report <path>`.
- Add a row at the top of `docs/README.md › Code reviews` (date, target, verdict, P1/P2/P3/P4, fixed / open / new, tokens, link); focused → target `develop · security`.
- Chat: verdict + P1–P4 counts + fixed / still open / new + top 3 + total tokens + report path.
- Token budget: whole run < 100,000 tokens (skill › Token budget).

## Focus mode — `/review-code <area>[,<area>] [target]` or `--focus <areas>`
| Keywords | Rule IDs | Templates |
| --- | --- | --- |
| `security`, `sec` | `SEC-*`, `C*-*` | `security.md`, `security-checklist.md` |
| `database`, `db` | `C*-*` | `security-checklist.md` (section C) |
| `accessibility`, `a11y` | `A11Y-*` | none: "no UI, nothing to check", stop |
| `performance`, `perf` | `PERF-*` | `project-performance.md` |
| `correctness`, `bugs` | `COR-*` | `python-standards.md` |
| `tests`, `testing` | `TST-*` | `testing.md` |
| `standards`, `style` | `STD-*` | `project-rules.md`, `python-standards.md` |
| `lint` | `LINT-*` | `lint.md` |
| `api` · `errors` | `API-*` · `ERR-*` | `api-design.md` · `error-handling.md` |
| `docs` · `release` | `DOC-*` · `REL-*` | – · `git-release.md` |
| `"<free text>"` | matching rule IDs; the rest → Suggestions | closest templates |
- A word that is both a keyword and an existing path / branch → ask once.
- Only focus templates load; ruff + compileall run only for `lint` / `correctness`. Only focus rule IDs count; verdict says `(focus: <areas>)`; report fills `Focus` + `Not checked`. Register re-check only for focus rules.

## Fix mode — `--fix-all` · `--fix <IDs>` (runs no new review)
- Selectors: `--fix-all` · `--fix P2-1,P3-4` · `--fix P1` / `--fix P1,P2` · `--fix "<register ID>"`; with `--focus` → only those areas.
- Report: `--report <path>` → else newest report for the target in `docs/code-review/`. None → "Run `/review-code` first". No P1–P4 → "Nothing to fix".
- Never fixed: Suggestions, Pre-existing, `accepted` rows, ❌ missing requirements, REL-3 / REL-4. Unknown ID → list valid IDs, stop.
- Report `Head` ≠ HEAD → re-locate each finding by its Evidence line; not found → ⏭ skipped "code changed — re-run `/review-code`".
- Plan first: table (finding · ID · file · one-line fix). Ask once (batched) only for risky fixes: `schema.sql` / `seed.sql` change · response shape or status (every `API-7`) · dependency change · file delete · > 5 files · any change to business logic. No → skip.
- No-side-effect guard: for every valid input the result stays identical (return values, `Decimal` maths, DB writes, status codes, response shape). Security / validation fixes only reject invalid input. Classify each fix `none` / `business logic`; not `none` → ask with the exact change; unclear → ⏭ skipped.
- Run `.venv\Scripts\python.exe -m unittest discover -s tests` before (baseline) and after; a test that passed must still pass; never edit an existing assertion.
- Fix P1 → P4, one at a time: read ±30 lines; smallest change; follow `core-skills` + `project-specific` + `security-checklist.md`. `LINT-*` → `ruff check --fix <files>` first. `CMT-*` → author from `git blame`, never fill a blank `@author`. Security / correctness P1–P2 → add a regression test in `tests/`.
- After all fixes: ruff on changed files, `compileall`, tests. A fix breaks a check → correct once; still failing → undo only that fix's own edits (never `git checkout` / `git stash`) → ❌ failed. Check each fix's `git diff` for lines outside its location.
- Append once to the report:
  `## Fix log — <YYYY-MM-DD HH:mm>` + table `| Finding | ID | Result | Impact | Files | Note |` + `Checks: ruff · compileall · tests (baseline n → now n)` + `Tokens (fix run): {{input_tokens}} input ({{cache_read_tokens}} cache reads) · {{output_tokens}} output · {{total_tokens}} total`.
- Register: fixed rows stay `open` with Note `fix applied <date> — confirm with /review-code`. Last step: `fill-token-usage.mjs --report <path>`.
- Chat: ✅ fixed n · ⏭ skipped n · ❌ failed n · files · checks · total tokens · next `/review-code` · suggested commit `Fix review findings P2-1, P3-4`. Never commit.

## Examples
```
/review-code                                   # develop vs main, incremental
/review-code full develop                      # whole branch
/review-code app/routes                        # paths only
/review-code 12                                # PR #12
/review-code security                          # focused
/review-code security,perf app/database        # focused, paths
/review-code --focus "error handling" minihttp
/review-code --full-recheck
/review-code --accept "<register ID>" "<reason>"
/review-code --fix-all
/review-code --fix P2-1,P3-4
/review-code --fix P1 --report <report path>
/review-code --only app/services
```
