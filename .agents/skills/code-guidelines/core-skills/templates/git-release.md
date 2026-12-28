# Git and release — Expense POC

| Item | Value | Source |
| --- | --- | --- |
| Remote | `origin` (GitHub) | detected: `git remote -v` |
| Base branch | `main` (review config); daily work on `develop` | detected: `origin/HEAD`, `git branch -a` |
| Commit format | one imperative sentence, capital first letter, no type prefix | detected: `git log` |
| Ticket / branch name checks | off (`null` in `.claude/review-config.json`) | user |
| Tags / semver | none yet: TODO: confirm | detected: `git tag` (empty) |
| Changelog | none: TODO: confirm | detected |
| Git hooks | none | user |

## Commits
- Header = what the commit does, imperative mood.
  ✅ `Add Incomes API and monthly-income report`
  ✅ `Stop category owner changes; check existence first on PUT`
  ❌ `On going on POC`
- Body (optional) lists the main changes as `- ` lines; commits written with Claude end with the `Co-Authored-By:` trailer line.
- One logical change per commit; code, its tests and its doc update go together.
- Never commit `.env`, `logs/`, `data/`, `.venv/` (all in `.gitignore`); `.agents/` stays untracked on purpose.
- Claude never commits or pushes unless the developer asks; never `--no-verify`.

## Branches
- `develop` = integration branch for the POC; `main` = stable.
- Feature branches: none so far; if used, branch from `develop` and merge back with a pull request.

## Release
- Release process: TODO: confirm (no tags, no CHANGELOG). Proposed: tag `vX.Y.Z` on `main` after merging `develop`.
