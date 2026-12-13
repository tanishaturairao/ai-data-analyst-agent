# Project Progress

## Current phase
Phase 2 — PostgreSQL database design and realistic sample dataset (completed and verified).

## Completed phases
- Phase 1: modular project structure, isolated Python environment, pinned dependencies, validated environment configuration, reusable console logging, executable startup check, pytest tests, local Git initialization, and README.

- Phase 2: PostgreSQL database and dedicated owner, normalized schema, constraints/indexes, deterministic CSV generation, transactional COPY loading, analytics verification, tests and updated documentation.

## Important architecture decisions
- Python 3.12.10 is the detected and verified interpreter. Use `python`; the `py` launcher reports no installed versions.
- `.venv` isolates dependencies. Five direct packages are installed across Phases 1–2; their required dependencies are recorded in requirements-lock.txt.
- Pydantic Settings reads a project-relative `.env`; process environment variables take precedence. Validation rejects unknown file keys, blank names, and invalid environment/log-level values.
- Configuration is loaded on demand, avoiding import-time side effects. Invalid configuration produces a nonzero exit and an error naming fields without exposing their values.
- Standard-library logging is initialized by the entry point. No external logging framework is needed.
- pytest configuration lives in pyproject.toml. Tests cover defaults, file loading, environment precedence, invalid configuration, and CLI success/failure.
- app/database contains only a minimal Phase 2 connection helper. AI agents, Pandas, visualizations, API and UI remain unimplemented.
- `.env`, `.venv`, caches, logs, and generated data are ignored by Git.
- Added requirements-lock.txt to record the resolved environment alongside the direct dependency list.

## Installed technologies
- Python 3.12.10 (pre-existing)
- Git 2.55.0.windows.5 (pre-existing)
- pydantic 2.14.4
- pydantic-settings 2.16.4
- python-dotenv 1.2.4
- pytest 9.2.0
- Supporting packages: annotated-types 0.8.0, colorama 0.4.6, iniconfig 2.3.1, packaging 26.4, pluggy 1.7.0, pydantic-core 2.50.5, pygments 2.21.0, typing_extensions 4.16.0, typing-inspection 0.4.5.

## Verification performed
- Python and Git versions queried successfully.
- Created `.venv` and installed the Phase 1 dependencies successfully.
- `python -m app.main` (using the virtual environment interpreter): expected three INFO logs, exit 0.
- `python -m pytest`: 7 passed, including actual subprocess success and invalid-configuration failure.
- `python -m pip check`: no broken requirements.
- Local Git repository initialized on branch main.

## Known problems
- Initial pip attempt failed because DNS resolution was blocked in the restricted execution environment. Retrying with approved network access succeeded; no dependency installation remains blocked.
- The `py` launcher does not discover the installed interpreter. The working `python` command is used and documented.
- Future libraries are not installed or tested; their integration and version compatibility will be verified phase by phase.
- Automated Psycopg binary loading hit Windows Application Control restrictions; supported pure-Python Psycopg with installed PostgreSQL libpq worked. README documents the process-local settings. No security policy was changed.
- Cross-table invoice totals and signup chronology are audited by the loader/verifier, not protected against arbitrary future writes by SQL triggers.
- December 2026 contains one day; electronics-heavy synthetic baskets produce high AOV. Tax, refunds/partial returns, historical addresses/segments and inventory movements are not modeled.

## Future phases
3. Python database access, SQL analytics, and Pandas integration.
4. Plotly analytics and manual dashboard.
5. Natural-language-to-SQL LLM engine.
6. SQL safety, schema intelligence, and LangGraph workflow.
7. FastAPI backend and Streamlit application.
8. Evaluations, automated tests, Docker, deployment, README polish, demo preparation, and resume metrics.

## Next phase
Phase 3 — Python database access, SQL analytics, and Pandas integration.
Await explicit user instruction before starting.

## Git checkpoint
Phase 1 has been committed and pushed to the `main` branch.

GitHub repository: [https://github.com/tanishaturairao/ai-data-analyst-agent](https://github.com/tanishaturairao/ai-data-analyst-agent)

Commit: `c4c92cb` — `chore: initialize AI data analyst project foundation`


## Phase 2 database and dataset
- PostgreSQL 18.7, installed at C:\Program Files\PostgreSQL\18; running service postgresql-x64-18; localhost:5432.
- Database: ai_data_analyst. Owner/development login: ai_analyst_dev. Role has no superuser, createdb, createrole or replication privileges.
- Actual credentials are only in ignored local .env. Administrator password was entered by the user at a hidden local prompt and was not saved or changed.
- Five normalized tables with identity keys, four foreign keys, NOT NULL, uniqueness, enum checks, numeric checks and line-total reconciliation.
- Six explicit indexes; eight automatic primary/unique indexes. A view allocates order discounts in paise to reconcile product/category revenue exactly.
- Revenue is delivered merchandise after line and order discounts, excluding shipping. AOV uses the same definition.
- Actual database counts: categories 10; products 400; customers 4,000; orders 24,000; order_items 63,579.
- Seed 42; order dates 2025-01-01 through 2026-12-01; 10 cities and 9 states/territories.
- Delivered orders 21,180; revenue INR 837,060,300.13; delivered merchandise AOV INR 39,521.26.
- Deterministic generator uses standard-library random and Decimal. No Faker dependency was needed for explicitly fictional identities.
- New direct dependency: psycopg[binary] 3.3.10; supporting packages psycopg-binary 3.3.10 and tzdata 2026.6. Exact environment captured in requirements-lock.txt.
- CSVs, manifest and detailed verification JSON are local ignored artifacts under data/generated/.
- Loader validates SHA-256 hashes and columns, refuses nonempty tables, COPY-loads in foreign-key order, audits before commit, advances identity sequences and runs ANALYZE.

## Phase 2 verification performed
- Connected to PostgreSQL 18.7 as ai_analyst_dev in ai_data_analyst.
- Three schema SQL files executed and committed successfully.
- Actual COPY load committed all five tables and nine quality audits returned zero violations.
- All 15 verification queries executed, all database constraints validated, and role privileges checked.
- Revenue by city, state, month, category and payment reconciled exactly with total revenue in integration tests.
- Live PostgreSQL rejected invalid foreign keys, duplicate emails and zero quantities; attempted test writes were rolled back.
- Normal suite: 23 passed, 4 skipped in 2.70s. Complete suite with RUN_DB_TESTS=1: 27 passed in 5.72s.
- Phase 1 entry point still returns success with the expected logs. pip check: no broken requirements.
- psql --version: psql (PostgreSQL) 18.7.
- Initial tests failed because the bundled DLL was blocked; pure-Python Psycopg fixed execution without disabling security. Restricted localhost connections needed approved execution access.

## Phase 2 Git checkpoint
Local changes only; no commit or push performed. Phase 1's pushed checkpoint remains documented above.
Suggested commit: `feat: add PostgreSQL ecommerce database and synthetic dataset`
