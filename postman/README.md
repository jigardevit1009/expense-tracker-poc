# Postman collection

File: `Expense-POC.postman_collection.json` (Postman collection format v2.1).

## Import
Postman → **Import** → choose the file. The variable `baseUrl` is set to `http://127.0.0.1:8000`; change it in the collection's **Variables** tab if the app runs on another port.

## Before running
1. Reset the database: run `app/database/schema.sql`, then `app/database/seed.sql` in pgAdmin. Some checks expect the seed totals (for example the year total 68659.00).
2. Start the API: `python -m app.main`.

## Folders
| Folder | What it does |
|---|---|
| **1. Demo flow** | The live demo, in the order of `documentation/demo-plan-60min.md` (requests 01–17). It creates a demo user, category, expense and income, and saves their ids in the variables `userId`, `categoryId`, `expenseId` and `incomeId`. |
| **1. Demo flow / Cleanup** | Deletes the demo income, category and user, so the database is back to the seed data and the collection can be run again. |
| **2. Reference** | All other endpoints: lists, filters, reports and expected errors. Nothing is changed in the database. |

Every request has a test (Postman's **Test Results** tab): the expected status code, plus a value check where useful (for example `"amount": "250.50"`, the `Allow` header on 405, the December balance `58190.75`).

**Run everything at once:** right-click the collection → **Run collection** → **Run**. All 42 tests should pass. The collection was checked twice in a row on 25 Dec 2026, and the data stayed at 2 users / 6 categories / 18 expenses / 5 incomes.

**During the live demo**, send the requests one by one with **Send**, in order. Requests 04–12 use the ids saved by 02, 04 and 05, so don't skip 02, 04 or 05.
