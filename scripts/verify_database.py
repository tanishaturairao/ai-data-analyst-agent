"""Run trusted Phase 2 SQL in a read-only transaction and save actual results."""

import json
import logging
import re

from psycopg.rows import dict_row

from app.core.config import PROJECT_ROOT
from app.core.logging_config import configure_logging
from app.database.connection import connect


def verify() -> dict:
    with connect() as conn:
        conn.execute("SET TRANSACTION READ ONLY")
        conn.row_factory = dict_row
        report = {"server": conn.execute("SELECT version() AS version, current_database() AS database, current_user AS user").fetchone()}
        report["role"] = conn.execute("SELECT rolsuper, rolcreatedb, rolcreaterole, rolreplication FROM pg_roles WHERE rolname=current_user").fetchone()
        if any(report["role"].values()):
            raise ValueError("Project user unexpectedly has elevated role privileges")
        text = (PROJECT_ROOT / "database/queries/verification_queries.sql").read_text(encoding="utf-8")
        report["queries"] = {}
        for name, query in re.findall(r"-- name: (\w+)\n(.*?;)", text, flags=re.DOTALL):
            report["queries"][name] = conn.execute(query).fetchall()
        if len(report["queries"]) != 15:
            raise ValueError("Expected all 15 verification queries")
        report["quality"] = conn.execute((PROJECT_ROOT / "database/queries/data_quality.sql").read_text(encoding="utf-8")).fetchall()
        if any(row["violations"] for row in report["quality"]):
            raise ValueError("Database quality audit failed")
        report["indexes"] = conn.execute("SELECT tablename, indexname, indexdef FROM pg_indexes WHERE schemaname='public' ORDER BY tablename,indexname").fetchall()
        report["constraints"] = conn.execute("SELECT conname, contype, convalidated FROM pg_constraint WHERE connamespace='public'::regnamespace ORDER BY conname").fetchall()
        if not all(row["convalidated"] for row in report["constraints"]):
            raise ValueError("Unvalidated database constraint found")
    output = PROJECT_ROOT / "data/generated/verification_report.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, default=str, indent=2) + "\n", encoding="utf-8")
    logging.info("Verified 15 analytics queries and %s quality checks; report: %s", len(report["quality"]), output)
    logging.info("Counts: %s", report["queries"]["dataset_summary"][0])
    logging.info("Revenue: %s; AOV: %s", report["queries"]["total_revenue"][0], report["queries"]["average_order_value"][0])
    return report


if __name__ == "__main__":
    configure_logging("INFO")
    verify()
