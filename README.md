# AI Data Analyst Agent

## Project Overview
A portfolio project that will answer business questions using a PostgreSQL database. **Only Phase 1 is completed:** Python configuration, logging, an entry point, and automated foundation tests.

## Problem Statement
Business users need understandable answers from data without writing SQL. The planned application will translate questions into validated, read-only queries and explain results with charts.

## Planned Features
- Natural-language questions and structured SQL generation.
- Database permissions, SQL validation, approved tables, and query limits.
- Pandas analysis, trusted Plotly chart generation, and explanations.
- LangGraph orchestration, FastAPI backend, and Streamlit frontend.
- Evaluation cases, Docker packaging, and portfolio documentation.

These features are planned, not implemented. Model-generated SQL will be untrusted; arbitrary model-generated Python will never be executed.

## Planned Architecture
User → Streamlit → FastAPI → LangGraph → schema inspection → SQL generation → validation → read-only PostgreSQL → Pandas analysis → Plotly charts → explanation.

Phase 1 implements only the shared configuration and logging foundation.

## Technology Stack
**Installed now:** Python 3.12.10, Pydantic, Pydantic Settings, python-dotenv, pytest. Python provides logging and virtual environments without extra packages. Git is available for version control.

**Planned:** PostgreSQL, SQL, Pandas, Plotly, an LLM API, LangGraph, FastAPI, Streamlit, Docker, and GitHub.

## Development Phases
1. Project foundation and Python environment — completed.
2. PostgreSQL database design and realistic sample dataset — pending.
3. Python database access, SQL analytics, and Pandas integration — pending.
4. Plotly analytics and manual dashboard — pending.
5. Natural-language-to-SQL LLM engine — pending.
6. SQL safety, schema intelligence, and LangGraph workflow — pending.
7. FastAPI backend and Streamlit application — pending.
8. Evaluations, tests, Docker, deployment, documentation, and demo — pending.

## Current Status
Phase 1 only. No database, AI integrations, analytics, charts, API, or UI exist yet. See PROJECT_PROGRESS.md for verification and decisions.

## Local Setup
Run these PowerShell commands from the project directory. Python 3.12 is the tested baseline; compatibility of future dependencies will be checked in their respective phases.

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

The delivered project already has a working `.venv` and `.env`; recreation is only needed for a fresh checkout. Virtual environments isolate this project's packages from other projects and should not be copied between machines or committed.

If PowerShell blocks activation, activation is optional: use `.\.venv\Scripts\python.exe` instead of `python` in commands below. This avoids changing execution policy. In Command Prompt, activate with `.venv\Scripts\activate.bat`.

On the detected machine, `python` works but `py --list-paths` reports no installations. Use `python`, not `py`, for setup.

`requirements.txt` pins the four direct dependencies actually installed. `requirements-lock.txt` records their full resolved dependency set; use `python -m pip install -r requirements-lock.txt` to reproduce the verified Windows environment more precisely. Review and refresh dependencies deliberately as the project develops.

### Configuration and code layout
- `app/core/config.py`: Pydantic Settings reads environment variables and `.env`, then validates types and allowed values. Pydantic supplies field validation; python-dotenv parses the file through Pydantic Settings.
- Precedence: explicit constructor values → process environment → project `.env` → defaults. The `.env` path is anchored to the project, independent of the current working directory.
- `APP_NAME` must be nonblank. `APP_ENV` accepts `development`, `testing`, or `production`. `LOG_LEVEL` accepts `DEBUG`, `INFO`, `WARNING`, `ERROR`, or `CRITICAL` (uppercase).
- Unknown `.env` keys are rejected to catch typos. Add future settings explicitly when needed. Secrets belong in the ignored `.env`, never `.env.example` or source code.
- `app/core/logging_config.py`: reusable console logging. Logs go to stderr and respect the configured threshold; INFO startup messages are intentionally hidden at WARNING or higher.
- `app/main.py`: loads settings, configures logging, reports startup, and exits. Invalid settings produce an error naming the affected fields and exit code 1 without printing their values.
- `tests/test_smoke.py`: pytest checks defaults, precedence, invalid settings, and real subprocess startup.
- `database/`, `agents/`, `analytics/`, and `visualization/` are empty package placeholders under `app/`. `__init__.py` marks a Python package.
- `data/` and `scripts/` contain `.gitkeep` placeholders so Git retains the directories. Generated data is ignored; selectively add reviewed sample data in Phase 2.
- `pyproject.toml` holds pytest settings only. Packaging and extra tooling are unnecessary for this phase.

Type hints describe expected values; Pydantic performs runtime validation. The `if __name__ == "__main__"` guard prevents startup during imports, and `SystemExit` gives the shell a success or failure code. Running with `-m` resolves imports from the project root.

## Running the Project
From the project root, with the environment activated:

```powershell
python -m app.main
```

Or without activation:

```powershell
.\.venv\Scripts\python.exe -m app.main
```

Expected default output:

```text
INFO | __main__ | AI Data Analyst Agent starting
INFO | __main__ | Environment: development
INFO | __main__ | Phase 1 environment check successful
```

## Running Tests
```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m pip check
```

Seven test cases are expected to pass. Tests use temporary configuration and controlled environment variables. They verify the CLI exits with 0 for valid settings and 1 for an invalid log level.

## Git Checkpoint
A local repository is initialized. Nothing has been committed or pushed; no GitHub repository was created. Review files before committing:

```powershell
git status --short
git add .
git commit -m "chore: initialize AI data analyst project foundation"
```
