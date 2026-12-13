# AI Data Analyst Agent

## Project Overview
A portfolio project that will answer business questions using a PostgreSQL database. **Phases 1–3:** Python foundation, a PostgreSQL ecommerce dataset, and reusable SQL/Pandas analytics. All three phases are completed and verified; see PROJECT_PROGRESS.md for results.

## Problem Statement
Business users need understandable answers from data without writing SQL. The planned application will translate questions into validated, read-only queries and explain results with charts.

## Planned Features
- Natural-language questions and structured SQL generation.
- Database permissions, SQL validation, approved tables, and query limits.
- Plotly charts and AI explanations built on the implemented Pandas analytics.
- LangGraph orchestration, FastAPI backend, and Streamlit frontend.
- Evaluation cases, Docker packaging, and portfolio documentation.

AI-generated queries, charts, APIs, and UI remain planned. Phases 2–3 provide the database, trusted SQL examples, and reusable Python/Pandas analytics. Model-generated SQL will be untrusted; arbitrary model-generated Python will never be executed.

## Planned Architecture
User → Streamlit → FastAPI → LangGraph → schema inspection → SQL generation → validation → read-only PostgreSQL → Pandas analysis → Plotly charts → explanation.

Phase 1 provides configuration and logging. Phase 2 supplies the PostgreSQL database, sample data, and trusted verification SQL. Phase 3 adds the read-only query executor and Python/Pandas analytics. AI orchestration, charts, API and UI remain future work.

## Technology Stack
**Installed now:** Python 3.12.10, PostgreSQL 18.7, Psycopg 3.3.10, Pandas 3.1.2, Pydantic, Pydantic Settings, python-dotenv, pytest. Python provides logging and virtual environments without extra packages. Git is available for version control; the repository is hosted on GitHub.

**Planned:** Plotly, an LLM API, LangGraph, FastAPI, Streamlit, and Docker.

## Development Phases
1. Project foundation and Python environment — completed.
2. PostgreSQL database design and realistic sample dataset — completed.
3. Python database access, SQL analytics, and Pandas integration — completed.
4. Plotly analytics and manual dashboard — pending.
5. Natural-language-to-SQL LLM engine — pending.
6. SQL safety, schema intelligence, and LangGraph workflow — pending.
7. FastAPI backend and Streamlit application — pending.
8. Evaluations, tests, Docker, deployment, documentation, and demo — pending.

## Current Status
Phases 1–3 are completed. The database is populated and verified, and the Python analytics API returns typed summaries and Pandas DataFrames. No AI integrations, charts, API server, or UI exist yet. See PROJECT_PROGRESS.md for verification and decisions.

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

`requirements.txt` pins the six direct dependencies actually installed. `requirements-lock.txt` records their full resolved dependency set; use `python -m pip install -r requirements-lock.txt` to reproduce the verified Windows environment more precisely. Review and refresh dependencies deliberately as the project develops.

### Configuration and code layout
- `app/core/config.py`: Pydantic Settings reads environment variables and `.env`, then validates types and allowed values. Pydantic supplies field validation; python-dotenv parses the file through Pydantic Settings.
- Precedence: explicit constructor values → process environment → project `.env` → defaults. The `.env` path is anchored to the project, independent of the current working directory.
- `APP_NAME` must be nonblank. `APP_ENV` accepts `development`, `testing`, or `production`. `LOG_LEVEL` accepts `DEBUG`, `INFO`, `WARNING`, `ERROR`, or `CRITICAL` (uppercase).
- Unknown `.env` keys are rejected to catch typos. Add future settings explicitly when needed. Secrets belong in the ignored `.env`, never `.env.example` or source code.
- `app/core/logging_config.py`: reusable console logging. Logs go to stderr and respect the configured threshold; INFO startup messages are intentionally hidden at WARNING or higher.
- `app/main.py`: loads settings, configures logging, reports startup, and exits. Invalid settings produce an error naming the affected fields and exit code 1 without printing their values.
- `tests/test_smoke.py`: pytest checks defaults, precedence, invalid settings, and real subprocess startup.
- `app/database/connection.py` centralizes connections; `executor.py` runs read-only analytics. `app/analytics/` contains modular business reports. `agents/` and `visualization/` remain placeholders. `__init__.py` marks a Python package.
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

Phase 1 and Phase 2 tests are preserved. Phase 3 tests additionally check argument validation, read-only execution, parameter binding, safe errors, DataFrame contracts, real analytics results and exact revenue reconciliation. Live database tests are opt-in (see below); normal tests require no running server.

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

Historical Phase 2 verification: normal suite **23 passed, 4 skipped** (2.70s); with RUN_DB_TESTS=1, **27 passed** (5.72s). Current Phase 3 results appear below. Phase 1 startup still succeeds; `pip check` reports no broken requirements.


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


## Python Analytics Layer
Phase 3 provides a reusable API for trusted business analytics. It has no AI, charts, web server, or UI. Future tools can call the public functions from `app.analytics` without handling credentials or repeating SQL.

### Database access and safety boundary
- `app/database/connection.py`: creates context-managed Psycopg connections from validated settings. Connections open only on demand. Phase 2 setup utilities retain write access; analytics request `read_only=True`. Connection timeout is 10 seconds; analytics statement timeout is 30 seconds (setup remains 120 seconds).
- `app/database/executor.py`: `execute_query(sql, params=None)` returns dictionaries; `query_dataframe(sql, params=None)` returns a DataFrame. Both use the same read-only execution path and close connections after success/failure.
- SQL must begin with SELECT or WITH. Psycopg's prepared extended protocol rejects multiple commands. PostgreSQL rejects permanent-table writes even inside a WITH query. Results beyond 10,000 rows raise an error rather than silently truncating.
- Queries are **trusted application code only**. This lightweight guard is not a complete SQL parser, malicious-query sandbox, allowlist, or final AI permission boundary. The development role still owns the database. Phase 6 must add a restricted role and full validation before model-generated SQL is accepted.
- `app/core/errors.py` defines DatabaseConnectionError, QueryExecutionError, AnalyticsValidationError and EntityNotFoundError. Query failures expose SQLSTATE codes, not raw SQL/parameters/connection strings. DEBUG logs include elapsed query time and row count; failures log safe error types/codes.

### Why PostgreSQL aggregates before Pandas
SQL performs JOIN, WHERE, GROUP BY, SUM and COUNT where the data lives. Python receives compact analytical results instead of entire order/item tables. Pandas then handles labelled columns, date conversion, sorting, percentage calculations and CLI presentation. This avoids unnecessary transfer and memory use. No SQLAlchemy or separate direct NumPy dependency was added: Pandas is the only new direct package, while NumPy and python-dateutil are its dependencies.

### Public analytics functions
All functions except `get_business_summary` return Pandas DataFrames. They are exported from `app.analytics`.

| Module | Function | Result/filters |
|---|---|---|
| summary | `get_business_summary()` | Frozen BusinessSummary dataclass: all customers/orders, delivered count/revenue/AOV, active products, city count, actual first/last order dates |
| revenue | `get_monthly_revenue(start_date=None, end_date=None, city=None)` | month, revenue, order_count, average_order_value; delivered only |
| revenue | `get_revenue_by_city(limit=None, *, start_date=None, end_date=None)` | city, revenue, delivered order_count |
| revenue | `get_revenue_by_state(limit=None, *, start_date=None, end_date=None)` | state, revenue, delivered order_count |
| revenue | `get_revenue_by_category(limit=None)` | category_id, category_name, allocated revenue |
| revenue | `get_revenue_by_payment_method()` | payment_method, revenue, delivered order_count |
| products | `get_top_products_by_revenue(limit=10)` | product ID/name, delivered quantity, allocated revenue, distinct delivered order_count |
| products | `get_top_products_by_quantity(limit=10)` | Same columns, ranked by delivered quantity |
| products | `get_category_performance()` | All categories, product_count, distinct delivered order_count, quantity, revenue |
| products | `get_product_performance(product_id)` | One row including current catalogue attributes and delivered sales; missing ID raises EntityNotFoundError |
| customers | `get_top_customers_by_lifetime_value(limit=10)` | Delivered buyers ranked by net delivered merchandise lifetime_value |
| customers | `get_customer_segment_summary()` | Customer count including nonbuyers, total_orders across statuses, delivered_orders, revenue, delivered AOV |
| customers | `get_customer_activity(customer_id)` | One-row profile, all-order activity dates/count, delivered count/LTV; missing ID raises EntityNotFoundError |
| orders | `get_order_status_summary()` | All-status order_count and derived percentage |
| orders | `get_average_order_value_by_segment()` | Segment, delivered_orders, delivered merchandise AOV |
| orders | `get_orders_by_month(start_date=None, end_date=None, city=None)` | month, all-status order_count and delivered_orders |

Optional limits on geographic/category reports allow None for all groups; other limits must be integers 1–100. IDs must be positive integers; booleans are rejected as IDs/limits. Ranking ties are resolved by stable IDs/names.

Date filters require Python `datetime.date` (not arbitrary strings or datetime objects). The start is inclusive and end is exclusive: `[start_date, end_date)`. Equal bounds produce an empty interval; a reversed range raises AnalyticsValidationError. Summary `start_date`/`end_date` are instead actual observed minimum/maximum dates. City matching is exact and case-sensitive; use `Bengaluru` for this dataset. Only relevant functions accept filters; no arbitrary identifier or SQL-expression parameters are exposed.

### DataFrame contracts and money
- Raw rows preserve Python Decimal/date values. DataFrame money also remains Decimal (`object` dtype) for exact reconciliation; no automatic float conversion is performed.
- Monthly columns and customer activity dates become Pandas datetime columns; missing activity dates become NaT. Monthly counts are integer columns. Other nonempty count/ID columns are inferred as integers.
- Empty generic results retain their SQL column names; pandas may infer object dtypes for empty columns. Missing groups/months are not fabricated as zeros.
- AOV is rounded to two decimal places in SQL; undefined AOV is None. Existing products/customers with no sales return zero counts/revenue, not a not-found error.
- Money is INR. Revenue excludes shipping and all non-delivered statuses, after both item and order-level discounts. Product/category queries reuse `delivered_item_revenue`; order-level queries use delivered `total_amount - shipping_amount`.
- Quantity means units on delivered order items. `current_unit_price` in a product profile is catalogue metadata, not its historical sales price. Category order counts are distinct within each category and are **not additive across categories** because an order may contain several categories.
- Percentage columns use presentation floats rounded to two decimals and may sum to 99.99/100.01. Currency remains exact.

Example:

```python
from datetime import date
from app.analytics import get_business_summary, get_monthly_revenue, get_revenue_by_city

summary = get_business_summary()
cities = get_revenue_by_city(limit=3)
monthly = get_monthly_revenue(date(2025, 1, 1), date(2026, 1, 1), city="Hyderabad")
assert sum(get_monthly_revenue()["revenue"]) == summary.delivered_revenue
```

Actual top-city DataFrame:

```text
     city      revenue  order_count
Hyderabad 206686097.08         5066
Bengaluru 186659176.30         4580
   Mumbai 105893618.58         2885
```

### Run the analytics demo
From the project root, with the existing `.env`:

```powershell
.\.venv\Scripts\python.exe -m scripts.run_analytics_demo
```

The demo prints the summary, top five cities/products, last six revenue months and customer segments. Printing is intentional for this CLI; operational events use logging. If Psycopg's bundled DLL is blocked, apply the process-local Windows settings documented above before running commands.

### Phase 3 verification
```powershell
.\.venv\Scripts\python.exe -m app.main
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m pip check
$env:RUN_DB_TESTS = '1'
.\.venv\Scripts\python.exe -m pytest
Remove-Item Env:RUN_DB_TESTS
```

Actual results: **63 passed, 23 skipped in 1.91s** without live tests; **86 passed in 22.46s** with live tests enabled (including all earlier-phase tests). Startup and demo succeed; pip check reports no broken requirements.

The demo reports 4,000 customers, 24,000 orders, 21,180 delivered orders, 383 active products, 10 cities, INR 837,060,300.13 delivered revenue and INR 39,521.26 AOV. Monthly, city, state, category, payment, category-performance and customer-segment revenue each reconcile exactly to the same total. Filters, ranking order, missing IDs, read-only CTE rejection and multi-command rejection were verified against PostgreSQL.

Integration tests assume the default Phase 2 seed-42 dataset; regenerate a separate test database or update fixture expectations intentionally if replacing it. Each query opens its own connection/snapshot; a multi-report demo is not an atomic snapshot under concurrent writes. No connection pool is needed for this local phase. Monthly results omit months without sales, and December 2026 remains partial.

### Phase 3 Learning Notes
1. **Separate database layer:** puts connection settings, cleanup and error behavior in one place.
2. **No scattered connections:** reports share the same timeouts and transaction rules instead of duplicating them.
3. **Connection:** a session between Python and PostgreSQL.
4. **Cursor:** executes a statement and retrieves its result metadata/rows within that connection.
5. **Parameterized SQL:** sends SQL structure and values separately, using placeholders such as `%s`.
6. **Why parameters matter:** quotes and SQL-looking text remain data; they cannot rewrite the intended query structure.
7. **SQL versus Pandas aggregation:** SQL groups data in the server; Pandas groups data already loaded into Python memory.
8. **Heavy work first in PostgreSQL:** reduces transferred rows and Python memory use and lets the database plan joins/filtering.
9. **DataFrame:** a labelled two-dimensional table with typed columns.
10. **Why DataFrames help:** convenient filtering, derived columns, comparisons and future chart inputs.
11. **Rows versus DataFrame:** raw rows are Python records; a DataFrame adds column-oriented operations and indexing.
12. **Separation of concerns:** database mechanics, business definitions and presentation have different modules.
13. **Future AI tools:** named functions with validated arguments give tools predictable operations and outputs; no AI is implemented now.
14. **Revenue consistency:** differing discount/shipping/status rules would produce contradictory reports.
15. **Reconciliation tests:** verify independently grouped totals equal the authoritative total and expose missing rows or double counting.
