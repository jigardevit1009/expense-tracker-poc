# 01 - Project Setup Guide (Windows + PowerShell)

How to create this Python project from an empty folder, with the reason behind every step.

---

## Step 0: Check the tools
```powershell
python --version      # needs 3.12 or newer
python -m pip --version   # Python's package manager (like npm)
git --version
code --version        # VS Code
```
In VS Code, install the **Python** extension (publisher: Microsoft).

| Python | Node.js |
|---|---|
| `python` | `node` |
| `pip` | `npm` |
| `requirements.txt` | `package.json` |
| `.venv/` | `node_modules/` |

---

## Step 1: Create the project folder
```powershell
cd "D:\Jigar Patel\Demo\Python"
mkdir expense-management-poc
cd expense-management-poc
```

---

## Step 2: Create a virtual environment
```powershell
python -m venv .venv
```
- `-m venv` runs Python's built-in `venv` module.
- `.venv` is the folder name. The leading dot is a convention.

**Why do we need it?**
In Node.js, `npm install` puts packages in a local `node_modules` folder automatically. Python installs packages **globally** by default, so two projects could clash. A virtual environment gives this project its own private Python and its own packages.

**Activate it (do this every time you open a new terminal):**
```powershell
.\.venv\Scripts\Activate.ps1
```
If your terminal is **Command Prompt (cmd)** rather than PowerShell, use this instead:
```bat
.venv\Scripts\activate.bat
```
Your prompt now starts with `(.venv)`.

**If PowerShell blocks the script** ("running scripts is disabled"), run this once:
```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

**Check that it worked:**
```powershell
python -c "import sys; print(sys.prefix)"
```
The output should end with `\expense-management-poc\.venv`.

**Deactivate:** `deactivate`

**VS Code:** press `Ctrl+Shift+P` → **Python: Select Interpreter** → pick `.venv`.

---

## Step 3: Create the folder structure
```powershell
New-Item -ItemType Directory -Force app\config, app\core, app\routes, app\controllers, app\services, app\models, app\database\repositories, app\utils, app\exceptions, app\validators, tests\unit, tests\integration, logs, data, documentation
```
`-Force` skips folders that already exist instead of failing (like `mkdir -p`).

| Folder | Responsibility |
|---|---|
| `app/core` | Our mini framework: Request, Response, Router, Handler |
| `app/config` | Reads settings from environment variables |
| `app/routes` | Maps URLs to controller functions |
| `app/controllers` | HTTP layer: reads the request, returns the response |
| `app/services` | Business rules (no HTTP, no SQL) |
| `app/models` | Data classes: User, Expense, Money... |
| `app/database` | Connection pool, transactions, repositories (SQL) |
| `app/validators` | Input checks |
| `app/exceptions` | Custom error classes |
| `app/utils` | Logging, pagination, dates, decorators |
| `tests` | Unit and integration tests |
| `logs`, `data` | Files the app writes at runtime |
| `documentation` | Docs for the team demo |

---

## Step 4: Turn the folders into packages (`__init__.py`)
```powershell
$packages = "app","app\config","app\core","app\routes","app\controllers","app\services","app\models","app\database","app\database\repositories","app\utils","app\exceptions","app\validators","tests","tests\unit","tests\integration"
foreach ($p in $packages) { New-Item -ItemType File -Path "$p\__init__.py" -Force | Out-Null }
```
Line by line:
- `$packages = "a","b"`: a PowerShell array of folder names.
- `foreach (...) { }`: loops over the folders.
- `New-Item -ItemType File`: creates an empty file.
- `| Out-Null`: hides the output.

**Why do we need this?**
A folder with `__init__.py` is a **package**, so Python can import from it:
```python
from app.models.expense import Expense
```
This is like a folder with `index.js` in Node.js. The file can stay empty. Its code runs once, the first time the package is imported.

Keep empty folders in Git (Git does not track empty folders):
```powershell
New-Item -ItemType File logs\.gitkeep, data\.gitkeep -Force | Out-Null
```

---

## Step 5: Write `app/__init__.py`
```python
"""Expense & Finance Management System - main application package."""

APP_NAME = "Expense & Finance Management System"
__version__ = "0.1.0"
```
- `"""..."""` is a **docstring**: documentation for the module.
- UPPER_CASE means "constant" by convention only. Python has no `const`.

---

## Step 6: Write the entry point `app/main.py`
```python
from app import APP_NAME, __version__


def main() -> None:
    print(f"{APP_NAME} v{__version__}")


if __name__ == "__main__":
    main()
```
- `from app import ...` works like `const { APP_NAME } = require('./app')`.
- `-> None` is a type hint ("returns nothing"). Python does not enforce it.
- `f"..."` is an f-string, like a JS template literal.
- `if __name__ == "__main__":` is true only when this file is run directly, not when it is imported. The Node equivalent is `require.main === module`.

---

## Step 7: Run it (from the project root)
```powershell
python -m app.main
```
This prints the app name. In Phase 3 the same command will start the HTTP server.

**Why `-m`?** `python -m app.main` treats the current folder (the project root) as the starting point for imports, so `from app import ...` works.

`python app\main.py` starts from inside `app\` instead, so it fails with `ModuleNotFoundError: No module named 'app'`.

---

## Step 8: Dependencies (`requirements.txt`)
```text
psycopg[binary]>=3.2
psycopg_pool>=3.2
```
Commands (Phase 4; Phases 2-3 need nothing extra):
```powershell
pip install -r requirements.txt     # like: npm install
pip install some-package            # like: npm install some-package
pip list                            # what is installed
pip freeze > requirements.txt       # save exact versions (like a lock file)
```
Always activate `.venv` first. Otherwise packages are installed globally.

---

## Step 9: Environment variables (`.env.example` → `.env`)
Create `.env.example` (committed to Git, contains no real secrets):
```text
APP_ENV=development
PORT=8000
LOG_LEVEL=INFO
DB_HOST=localhost
DB_PORT=5432
DB_NAME=expense_db
DB_USER=postgres
DB_PASSWORD=change_me
```
Make your private copy:
```powershell
Copy-Item .env.example .env
```
Then put your real password in `.env`. We will read it with `os.environ` in `app/config/settings.py`, the same idea as `process.env` in Node.

---

## Step 10: `.gitignore`
```text
__pycache__/
*.pyc
.venv/
.env
logs/*
!logs/.gitkeep
data/*
!data/.gitkeep
.vscode/
.idea/
```
- `__pycache__/` holds compiled bytecode that Python creates automatically.
- `.venv/` is never committed, just like `node_modules/`.
- `.env` holds your secrets.
- `!logs/.gitkeep` means "ignore everything in logs except this file".

---

## Step 11: Git
```powershell
git init
git add .
git status            # confirm .venv and .env are NOT listed
git commit -m "Initial project skeleton"
```
Push to GitHub (create an empty repository on GitHub first):
```powershell
git remote add origin https://github.com/<your-user>/expense-management-poc.git
git branch -M main
git push -u origin main
```

---

## Step 12: How a teammate sets up your project
```powershell
git clone <repo-url>
cd expense-management-poc
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env      # then edit .env
python -m app.main
```

---

## Common errors
| Error | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'app'` | Ran `python app\main.py`, or not in the project root | `cd` to the root, then `python -m app.main` |
| "running scripts is disabled" | PowerShell execution policy | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| `pip install` works but the import fails | `.venv` was not active | Activate it; select the `.venv` interpreter in VS Code |
| `'pip' is not recognized` | Python's `Scripts` folder is not on PATH (common with the Python Install Manager) | Use `python -m pip ...`, or activate `.venv` (plain `pip` works inside it) |
| `python` opens the Microsoft Store | Python is not on PATH | Reinstall Python with "Add to PATH" checked, or use `py` |

## Checklist
- [ ] `.venv` created and active (`(.venv)` shows in the prompt)
- [ ] All folders exist, each package has an `__init__.py`
- [ ] `python -m app.main` prints the app name
- [ ] `.env` exists locally and is ignored by Git
- [ ] First commit done
