# Open issues — code review register
Maintained by `/review-code`. Edit `Status` to `accepted` (+ reason) to stop an issue being reported.
Status: open · fixed · accepted · gone

| ID | Rule | Sev | Title | Location | Branch | Status | First seen | Last checked | Note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `expense_validator › COR-1` | COR-1 | P2 | Amount rounding to 0.00 passes validation → DB CHECK → 500 | `app/validators/expense_validator.py:24`, `income_validator.py:31` | develop | open | 2026-12-25 | 2026-12-25 | |
| `rules › SEC-B2` | SEC-B2 | P2 | No upper bound on ids → bigint out of range → 500 | `app/validators/rules.py:14` | develop | open | 2026-12-25 | 2026-12-25 | |
| `dates › COR-1` | COR-1 | P2 | `?month=9999-12` → ValueError → 500 | `app/utils/dates.py:24` | develop | open | 2026-12-25 | 2026-12-25 | |
| `books_api › COR-1` | COR-1 | P2 | Non-object JSON body → AttributeError → 500 | `examples/books_api.py:39` | develop | open | 2026-12-25 | 2026-12-25 | |
| `user_repository › C1-4` | C1-4 | P3 | ILIKE search does not escape % and _ | `app/database/repositories/user_repository.py:27` | develop | open | 2026-12-25 | 2026-12-25 | |
| `user_service › COR-4` | COR-4 | P3 | PUT user validates before 404 check | `app/services/user_service.py:28` | develop | open | 2026-12-25 | 2026-12-25 | |
| `settings › C1-5` | C1-5 | P3 | Default DB user is postgres superuser | `app/config/settings.py:32` | develop | open | 2026-12-25 | 2026-12-25 | |
| `sql_injection_demo › STD-5` | STD-5 | P3 | print() in app/ demo scripts | `app/database/sql_injection_demo.py:13`, `transaction_demo.py:26` | develop | open | 2026-12-25 | 2026-12-25 | |
| `tests › TST-1` | TST-1 | P3 | No tests for validators, services, routes, minihttp | `tests/unit/` | develop | open | 2026-12-25 | 2026-12-25 | Phase 6 skipped by decision |
| `tests › STD-1` | STD-1 | P4 | Missing docstrings (tests, demos, handler do_*) | `tests/unit/test_money.py:1` +5 | develop | open | 2026-12-25 | 2026-12-25 | |
| `expense_service › CMT-1` | CMT-1 | P4 | No header comment tags in app/ | `app/services/expense_service.py:9` +all | develop | open | 2026-12-25 | 2026-12-25 | rule added after code |
| `base_repository › SEC-B15` | SEC-B15 | P4 | Deletes not logged | `app/database/repositories/base_repository.py:111` | develop | open | 2026-12-25 | 2026-12-25 | |
| `git › REL-1` | REL-1 | P4 | Non-imperative commit header | commit `046daaf` | develop | open | 2026-12-25 | 2026-12-25 | history, no fix |
