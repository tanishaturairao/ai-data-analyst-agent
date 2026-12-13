# AI Data Analyst Agent

## Project Overview
A portfolio project that will answer business questions using a PostgreSQL database. **Phases 1 and 2:** Python foundation plus a PostgreSQL ecommerce schema and reproducible synthetic dataset. Both phases are completed and verified; see PROJECT_PROGRESS.md for results.

## Problem Statement
Business users need understandable answers from data without writing SQL. The planned application will translate questions into validated, read-only queries and explain results with charts.

## Planned Features
- Natural-language questions and structured SQL generation.
- Database permissions, SQL validation, approved tables, and query limits.
- Pandas analysis, trusted Plotly chart generation, and explanations.
- LangGraph orchestration, FastAPI backend, and Streamlit frontend.
- Evaluation cases, Docker packaging, and portfolio documentation.

AI-generated queries, analysis, charts, APIs, and UI remain planned. Phase 2 provides the database and hand-written SQL examples. Model-generated SQL will be untrusted; arbitrary model-generated Python will never be executed.

## Planned Architecture
User → Streamlit → FastAPI → LangGraph → schema inspection → SQL generation → validation → read-only PostgreSQL → Pandas analysis → Plotly charts → explanation.

Phase 1 provides configuration and logging. Phase 2 supplies the PostgreSQL database, sample data, and trusted verification SQL. The AI and application layers remain future work.

## Technology Stack
**Installed now:** Python 3.12.10, PostgreSQL 18.7, Psycopg 3.3.10, Pydantic, Pydantic Settings, python-dotenv, pytest. Python provides logging and virtual environments without extra packages. Git is available for version control; the repository is hosted on GitHub.

**Planned:** Pandas, Plotly, an LLM API, LangGraph, FastAPI, Streamlit, and Docker.

## Development Phases
1. Project foundation and Python environment — completed.
2. PostgreSQL database design and realistic sample dataset — completed.
3. Python database access, SQL analytics, and Pandas integration — pending.
4. Plotly analytics and manual dashboard — pending.
5. Natural-language-to-SQL LLM engine — pending.
6. SQL safety, schema intelligence, and LangGraph workflow — pending.
7. FastAPI backend and Streamlit application — pending.
8. Evaluations, tests, Docker, deployment, documentation, and demo — pending.

## Current Status
Phases 1 and 2 are completed. The PostgreSQL database is created, populated, and verified. No AI integrations, Pandas pipeline, charts, API, or UI exist yet. See PROJECT_PROGRESS.md for verification and decisions.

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

`requirements.txt` pins the five direct dependencies actually installed. `requirements-lock.txt` records their full resolved dependency set; use `python -m pip install -r requirements-lock.txt` to reproduce the verified Windows environment more precisely. Review and refresh dependencies deliberately as the project develops.

### Configuration and code layout
- `app/core/config.py`: Pydantic Settings reads environment variables and `.env`, then validates types and allowed values. Pydantic supplies field validation; python-dotenv parses the file through Pydantic Settings.
- Precedence: explicit constructor values → process environment → project `.env` → defaults. The `.env` path is anchored to the project, independent of the current working directory.
- `APP_NAME` must be nonblank. `APP_ENV` accepts `development`, `testing`, or `production`. `LOG_LEVEL` accepts `DEBUG`, `INFO`, `WARNING`, `ERROR`, or `CRITICAL` (uppercase).
- Unknown `.env` keys are rejected to catch typos. Add future settings explicitly when needed. Secrets belong in the ignored `.env`, never `.env.example` or source code.
- `app/core/logging_config.py`: reusable console logging. Logs go to stderr and respect the configured threshold; INFO startup messages are intentionally hidden at WARNING or higher.
- `app/main.py`: loads settings, configures logging, reports startup, and exits. Invalid settings produce an error naming the affected fields and exit code 1 without printing their values.
- `tests/test_smoke.py`: pytest checks defaults, precedence, invalid settings, and real subprocess startup.
- `app/database/connection.py` is a minimal Phase 2 connection helper; `agents/`, `analytics/`, and `visualization/` remain empty package placeholders under `app/`. `__init__.py` marks a Python package.
- `data/` and `scripts/` contain `.gitkeep` placeholders so Git retains the directories. Generated CSVs, manifests, and verification reports are ignored and reproducible.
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

Phase 1 tests are preserved. Phase 2 tests check deterministic data, references, amounts, CSV integrity, and configuration. Live database tests are opt-in (see below); normal tests require no running server.

## Git Checkpoint
GitHub repository: [https://github.com/tanishaturairao/ai-data-analyst-agent](https://github.com/tanishaturairao/ai-data-analyst-agent)

Phase 1 has been committed and pushed to the `main` branch.


## PostgreSQL Setup
PostgreSQL 18.7 is installed at `C:\Program Files\PostgreSQL\18`; service `postgresql-x64-18` is running and accepts connections on localhost:5432. User PATH includes its `bin` folder. No reinstallation or administrator password change was performed.

On a new Windows machine, use the [official Windows installer](https://www.postgresql.org/download/windows/) for a supported PostgreSQL 18 release. Select Server and Command Line Tools; pgAdmin is optional. Keep the administrator password private. Add the actual installation's `bin` directory to User PATH using **Edit environment variables for your account → Path → Edit → New**; preserve other entries and reopen your terminal.

- The PostgreSQL **server** stores data and executes SQL.
- **psql** is a terminal client for running SQL; **pgAdmin** is an optional graphical client.

```powershell
psql --version
Get-Service postgresql-x64-18
& "C:\Program Files\PostgreSQL\18\bin\pg_isready.exe" -h localhost -p 5432
```

## Database Environment Variables
| Variable | Local value / purpose |
|---|---|
| DB_HOST | localhost |
| DB_PORT | 5432; validated between 1 and 65535 |
| DB_NAME | ai_data_analyst |
| DB_USER | ai_analyst_dev (development owner, not the administrator) |
| DB_PASSWORD | Generated secret stored only in the ignored local .env |

`.env.example` contains placeholders only. Pydantic `SecretStr` masks passwords in object representations. The entry point can still run without database credentials or connectivity. Only database utilities require a real password. Process environment variables override `.env`; remove stale DB_* overrides if connecting to the wrong target.

## Creating the Database
From the project root in your own interactive PowerShell terminal:

```powershell
.\.venv\Scripts\python.exe -m scripts.setup_database
```

Enter the postgres administrator password at the hidden local prompt, never in chat or a command argument. The script generates a development password, saves it in `.env`, creates `ai_analyst_dev` without superuser/role-creation/database-creation/replication privileges, and creates `ai_data_analyst` owned by that role. It then verifies a connection as that role. Existing passwords are never reset. Repeated setup reuses the local credential and checks existing ownership; it does not drop objects. Keep `.env` private and do not overwrite it with `.env.example` after setup.

Normal project access uses the development owner. This role intentionally can create/load tables; it is **not** the final AI read-only role. Layered read-only enforcement is reserved for Phase 6.

## Database Design
Five tables in PostgreSQL's `public` schema:

| Table | Purpose | Key constraints |
|---|---|---|
| categories | 10 merchandise categories | identity PK, unique category name |
| products | Product catalogue/current prices and stock | identity PK, category FK, nonnegative prices/stock, cost <= price |
| customers | Explicitly synthetic identities and locations | identity PK, unique email, constrained segment |
| orders | Order header, payment, status, discounts, shipping and total | identity PK, customer FK, constrained status/payment, nonnegative amounts |
| order_items | Products and prices recorded at purchase | identity PK, order/product FKs, unique order-product pair, positive quantity, exact line formula |

`NUMERIC` stores exact INR/paise amounts. Python uses `Decimal`, never binary floating point, for money. `DATE` represents business order dates; `TIMESTAMPTZ` stores creation instants with explicit India timezone offsets. IDs are identity columns; CSV import supplies deterministic IDs and the loader advances their sequences. Required fields are NOT NULL. Foreign keys use RESTRICT to prevent accidental deletion of referenced data.

`database/schema/001_create_tables.sql` contains all table constraints, so a separate constraints file would duplicate them. `002_create_indexes.sql` adds six targeted indexes. `003_create_revenue_view.sql` adds one non-materialized view, `delivered_item_revenue`, to centralize discount allocation without storing duplicate totals.

Order headers retain `total_amount` as a useful invoice snapshot. Its cross-table reconciliation and order-after-signup rule are enforced by generator/loader audits, not a row CHECK or database trigger. Arbitrary later writes could violate these cross-table rules; rerun the quality audit after changes.

## ER Relationships
```text
categories (1) ──< products (many)
customers  (1) ──< orders (many)
orders     (1) ──< order_items (many)
products   (1) ──< order_items (many)
```

A customer can place many orders; each order has one customer. Each order has many items; each item points to one product. Categories organize products without repeating category descriptions on every product. Order items resolve the many-to-many relationship between orders and products.

### Index choices
- `orders(order_date)`: date filtering and monthly analytics.
- `orders(customer_id)`: customer joins and lifetime value.
- `customers(city)` and `customers(state)`: geographic filtering.
- `products(category_id)`: category joins/filtering.
- `order_items(product_id)`: product sales joins.
- The existing UNIQUE `(order_id, product_id)` index also supports `order_id` lookup; no redundant order-only index is added.

Primary/unique keys already create indexes. Indexes can speed selective reads but consume disk and add work to inserts/updates. PostgreSQL may choose sequential scans for whole-table aggregates, which is appropriate.

## Dataset Description
Fictional **Bharat Bazaar Demo**, with no real identities: names such as `Synthetic Customer 00001`, addresses at the reserved `example.invalid` domain, fictional catalogue labels and brands. No Faker dependency is needed.

Defaults: seed 42; 10 categories, 400 products, 4,000 customers, 24,000 orders; item count varies with basket size. Fixed order range: 2025-01-01 through 2026-12-01. Customer signups always precede their orders. Hyderabad/Bengaluru have greater demand, product prices and demand vary by category, premium/business customers buy larger and more expensive baskets, September-November has a fictional festival uplift, and stationery demand falls in year two. These are deliberately designed teaching signals, not claims about real markets or exact festival dates.

Most historical orders are delivered, with smaller cancelled/returned shares. Pending/confirmed/shipped statuses appear only among recent orders. UPI is most common, with cards, net banking, cash on delivery and wallet also represented. Item discounts are 0–15%, extra order discounts 0–5%, and shipping is INR 49 below INR 999 after discount, otherwise free.

Products include current inactive flags and stock snapshots; these do not reconstruct historical stock or product availability. Segments and customer addresses are current attributes, not historical dimensions. Taxes, partial returns, refunds, multiple currencies and real payment settlement are outside this dataset.

### Monetary and revenue definitions
- Item gross = `quantity × order_items.unit_price` (the historical purchase price).
- `order_items.discount_amount` is the **whole line** discount, not a per-unit discount.
- `line_total = quantity × unit_price − item discount_amount`.
- Order subtotal = sum of its `line_total` values.
- `orders.discount_amount` is an **additional order-level** discount.
- `total_amount = subtotal − order discount_amount + shipping_amount`.
- **Revenue = sum(total_amount − shipping_amount) for delivered orders only.** This is net merchandise revenue after both discounts, excluding shipping. Cancelled, returned and unfinished orders contribute zero. AOV uses the same delivered merchandise amount divided by delivered order count.

Product/category revenue uses `delivered_item_revenue`. It apportions the order discount proportionally to item line totals, floors shares to paise and distributes remaining paise by largest fractional remainder (ties by item ID). This guarantees exact reconciliation across product, category, city, state, month, and payment totals; it avoids double-counting order totals after joining items. Shipping is not allocated to products.

## Data Generation
```powershell
.\.venv\Scripts\python.exe scripts\generate_sample_data.py --customers 4000 --orders 24000 --products 400 --seed 42
```

The standard-library generator uses an isolated seeded random number generator and a fixed date range. CSVs and `manifest.json` go to `data/generated/`, which Git ignores. The manifest records columns, counts, seed and SHA-256 hashes. Repeating the same arguments with the same Python/code produces identical CSVs. The generator validates references, IDs, enums, dates and financial reconciliation before saving. A different basket draw changes item count; the default is within the 50,000–80,000 target.

## Loading Sample Data
Run after creating the database and generating CSVs:

```powershell
.\.venv\Scripts\python.exe -m scripts.create_schema
.\.venv\Scripts\python.exe -m scripts.load_sample_data
.\.venv\Scripts\python.exe -m scripts.verify_database
```

Schema creation is transactional and refuses a nonempty public schema. The loader checks CSV hashes/headers, locks tables to avoid concurrent setup writes, refuses nonempty target tables, and uses client-side PostgreSQL `COPY FROM STDIN` in dependency order: categories → products → customers → orders → order_items. No server filesystem access or administrator privileges are needed. Counts, relationships and totals are audited before commit. Failure rolls back the load; successful loading advances identity sequences and updates planner statistics with ANALYZE.

**Recreation:** On a fresh database, run setup → generation → schema → load → verify. To replace an existing disposable dataset, first back up anything needed; explicitly drop/recreate `ai_data_analyst` locally as an administrator, then rerun that sequence. The scripts deliberately contain no automatic drop, truncate, or destructive reset operation.

## Running Verification Queries
```powershell
.\.venv\Scripts\python.exe -m scripts.verify_database
```

Or use psql, entering the **development** password locally when prompted (retrieve it privately from `.env`, never paste it into chat):

```powershell
psql -h localhost -p 5432 -U ai_analyst_dev -d ai_data_analyst -W -v ON_ERROR_STOP=1 -f database/queries/verification_queries.sql
psql -h localhost -p 5432 -U ai_analyst_dev -d ai_data_analyst -W -v ON_ERROR_STOP=1 -f database/queries/data_quality.sql
```

The verifier runs 15 named analytics queries in a read-only transaction: customers, orders, revenue, top products, city/state/month/category revenue, AOV, status distribution, payment revenue, customer lifetime value, dataset summary, segment spending, and category/year trends. It also runs nine integrity audits and checks role privileges and validated database constraints. Detailed actual results are saved to ignored `data/generated/verification_report.json`.

### Live database tests (explicit opt-in)
```powershell
$env:RUN_DB_TESTS = '1'
.\.venv\Scripts\python.exe -m pytest -m integration
Remove-Item Env:RUN_DB_TESTS
```

Integration tests verify aggregate reconciliation and actual rejection of invalid foreign keys, duplicate emails and zero quantities. All attempted writes are rolled back.

## Current Dataset Statistics
Measured from the populated PostgreSQL database as `ai_analyst_dev`:

| Metric | Actual result |
|---|---:|
| Categories | 10 |
| Products | 400 |
| Customers | 4,000 |
| Orders | 24,000 |
| Order items | 63,579 |
| Cities / states (including Delhi) | 10 / 9 |
| Delivered orders | 21,180 |
| Net delivered merchandise revenue (INR) | 837,060,300.13 |
| Delivered merchandise AOV (INR) | 39,521.26 |

Order dates span **2025-01-01 to 2026-12-01**; seed **42**. December 2026 is partial; do not interpret its drop as a full-month business decline. Status counts: delivered 21,180; cancelled 1,475; returned 927; shipped 251; confirmed 93; pending 74.

Premium AOV is INR 62,031.69 versus regular INR 20,643.01; Hyderabad has the highest city revenue (INR 206,686,097.08). Electronics and larger premium/business baskets deliberately dominate value, so overall AOV is high for a general ecommerce store. This is a synthetic teaching dataset, not a calibrated real-world retail benchmark.

All 15 analytics queries ran; all nine quality audits returned zero violations. All database constraints are validated. Six explicit indexes plus eight primary/unique indexes exist (14 total). Development role has no superuser, createdb, createrole, or replication privileges.

Tests: normal suite **23 passed, 4 skipped** (2.70s); with RUN_DB_TESTS=1, **27 passed** (5.72s). Phase 1 startup still succeeds; `pip check` reports no broken requirements.


### Windows DLL troubleshooting
The automated execution environment blocked the bundled Psycopg DLL with an Application Control error. Psycopg's supported pure-Python implementation worked with the existing PostgreSQL `libpq` library. No security setting was disabled. If you see the same error, use these process-local settings before Python commands:

```powershell
$env:PATH = "C:\Program Files\PostgreSQL\18\bin;" + $env:PATH
$env:PSYCOPG_IMPL = "python"
```

This changes only the current terminal; use the actual installed bin path. It is not a reinstall or permanent PATH modification. The verified automated runs used these settings. Local database verification additionally required permission to connect to localhost from the restricted execution environment; ordinary local terminals do not have that restriction.

### Explicit reset of this disposable database
Only if you intentionally want to discard **all data in ai_data_analyst**, close its connections and run the following locally. These destructive commands were **not** run during Phase 2:

```powershell
psql -h localhost -p 5432 -U postgres -d postgres -W -v ON_ERROR_STOP=1 -c "DROP DATABASE ai_data_analyst;"
.\.venv\Scripts\python.exe -m scripts.setup_database
.\.venv\Scripts\python.exe scripts\generate_sample_data.py --seed 42
.\.venv\Scripts\python.exe -m scripts.create_schema
.\.venv\Scripts\python.exe -m scripts.load_sample_data
.\.venv\Scripts\python.exe -m scripts.verify_database
```

Keep the existing `.env` so setup can reuse the development role password. The drop is intentionally not forced; if active sessions prevent it, close those connections before retrying.

## Phase 2 Learning Notes
1. **PostgreSQL:** a database server that reliably stores related data and runs SQL.
2. **Relational database:** data organized into tables connected by keys.
3. **Table:** a structured collection, such as all orders.
4. **Row:** one record, such as one order.
5. **Column:** one attribute, such as order_date, with a declared type.
6. **Primary key:** a unique, non-null identifier for each row.
7. **Foreign key:** a value constrained to reference a key in another table.
8. **One-to-many:** one customer may have many orders, but each order belongs to one customer.
9. **Normalization:** separating distinct entities reduces duplicated facts and inconsistent updates. Historical item prices are intentionally stored as purchase-time facts.
10. **Index:** an extra lookup structure that can reduce the rows PostgreSQL needs to search.
11. **Index cost:** faster selective reads trade off against disk usage and insert/update overhead; not every query benefits.
12. **Referential integrity:** referenced customers, orders, products and categories must exist; foreign keys enforce this.
13. **Synthetic data:** invented records provide reproducible analytics exercises without using real customer identities.
14. **Schema versus data:** schema defines tables, relationships and rules; data is the records stored under those rules.
15. **Database user versus database:** a user/role is an identity with permissions; a database is the container holding schemas and data.
16. **Credentials in .env:** secrets stay out of tracked code and vary by environment. `.env` is plaintext, not a vault, and must remain private and ignored.
17. **Transaction:** a group of database changes either commits together or rolls back together; a failed load leaves no partial dataset.
18. **Future text-to-SQL:** table definitions, relationships and verified example queries will help the model construct joins and aggregates. Generated SQL must still pass later validation and read-only permission checks before execution.
