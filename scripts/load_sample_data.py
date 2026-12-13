"""Validate CSV hashes, COPY into empty tables, audit and commit as one transaction."""

import argparse
import csv
import hashlib
import json
import logging
from pathlib import Path

from psycopg import sql

from app.core.config import PROJECT_ROOT
from app.core.logging_config import configure_logging
from app.database.connection import connect
from scripts.generate_sample_data import TABLES


def read_manifest(folder: Path) -> dict:
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("generator_version") != 1 or set(manifest["tables"]) != set(TABLES):
        raise ValueError("Unsupported or incomplete dataset manifest")
    for table in TABLES:
        path = folder / f"{table}.csv"
        if hashlib.sha256(path.read_bytes()).hexdigest() != manifest["tables"][table]["sha256"]:
            raise ValueError(f"CSV integrity check failed: {table}")
        with path.open(newline="", encoding="utf-8") as handle:
            if next(csv.reader(handle)) != manifest["tables"][table]["columns"]:
                raise ValueError(f"CSV header mismatch: {table}")
    return manifest


def load(folder: Path) -> dict:
    manifest = read_manifest(folder)
    with connect() as conn:
        # This local setup job is exclusive: concurrent inserts must not race the empty-table check.
        conn.execute(sql.SQL("LOCK TABLE {} IN EXCLUSIVE MODE").format(
            sql.SQL(", ").join(sql.Identifier("public", t) for t in TABLES)))
        for table in TABLES:
            if conn.execute(sql.SQL("SELECT EXISTS (SELECT 1 FROM {})").format(sql.Identifier("public", table))).fetchone()[0]:
                raise RuntimeError(f"Table {table} is not empty; refusing duplicate or destructive reload.")
        counts = {}
        for table in TABLES:
            columns = manifest["tables"][table]["columns"]
            actual_columns = [r[0] for r in conn.execute(
                "SELECT column_name FROM information_schema.columns WHERE table_schema='public' AND table_name=%s ORDER BY ordinal_position", (table,))]
            if columns != actual_columns:
                raise ValueError(f"Manifest/schema column mismatch: {table}")
            command = sql.SQL("COPY {} ({}) FROM STDIN WITH (FORMAT CSV, HEADER TRUE)").format(
                sql.Identifier("public", table), sql.SQL(", ").join(map(sql.Identifier, columns)))
            with conn.cursor() as cur, cur.copy(command) as copy, (folder / f"{table}.csv").open("rb") as handle:
                while block := handle.read(1024 * 1024):
                    copy.write(block)
            count = conn.execute(sql.SQL("SELECT count(*) FROM {}").format(sql.Identifier("public", table))).fetchone()[0]
            if count != manifest["tables"][table]["rows"]:
                raise ValueError(f"Loaded row count mismatch: {table}")
            counts[table] = count
        audits = conn.execute((PROJECT_ROOT / "database/queries/data_quality.sql").read_text(encoding="utf-8")).fetchall()
        if any(violations for _, violations in audits):
            raise ValueError(f"Data quality checks failed: {audits}")
        # COPY supplies explicit IDs. Restart identity sequences beyond those IDs for future inserts.
        for table in TABLES:
            pk = manifest["tables"][table]["columns"][0]
            sequence = conn.execute("SELECT pg_get_serial_sequence(%s, %s)", (f"public.{table}", pk)).fetchone()[0]
            maximum = conn.execute(sql.SQL("SELECT max({}) FROM {}").format(sql.Identifier(pk), sql.Identifier("public", table))).fetchone()[0]
            schema, name = sequence.split(".", 1)
            conn.execute(sql.SQL("ALTER SEQUENCE {} RESTART WITH {}").format(sql.Identifier(schema, name), sql.Literal(maximum + 1)))
        conn.execute("ANALYZE")
    logging.info("COPY transaction committed: %s; all %s quality checks passed.", counts, len(audits))
    return counts


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=PROJECT_ROOT / "data/generated")
    args = parser.parse_args()
    configure_logging("INFO")
    load(args.input)


if __name__ == "__main__":
    main()
