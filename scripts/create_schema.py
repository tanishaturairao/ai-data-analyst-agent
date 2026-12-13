"""Create Phase 2 objects once in an empty project schema; never drop existing data."""

import logging

from app.core.config import PROJECT_ROOT
from app.core.logging_config import configure_logging
from app.database.connection import connect


def main() -> None:
    configure_logging("INFO")
    with connect() as conn:
        existing = conn.execute("SELECT tablename FROM pg_tables WHERE schemaname = 'public'").fetchall()
        if existing:
            raise RuntimeError("Public schema is not empty. Refusing to recreate tables or overwrite data.")
        for path in sorted((PROJECT_ROOT / "database" / "schema").glob("*.sql")):
            conn.execute(path.read_text(encoding="utf-8"))
            logging.info("Applied %s", path.name)
    logging.info("Schema committed successfully.")


if __name__ == "__main__":
    main()
