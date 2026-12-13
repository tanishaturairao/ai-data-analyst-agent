"""Run locally with python -m scripts.setup_database; password entry is hidden."""

import getpass
import logging
import secrets
import sys

import psycopg
from psycopg import sql
from dotenv import dotenv_values, set_key

from app.core.config import PROJECT_ROOT
from app.core.logging_config import configure_logging

logger = logging.getLogger(__name__)


def main() -> int:
    configure_logging("INFO")
    if not sys.stdin.isatty():
        logger.error("Run this command in your own interactive terminal for secure password entry.")
        return 1
    env_path = PROJECT_ROOT / ".env"
    values = dotenv_values(env_path)
    password = values.get("DB_PASSWORD")
    if not password or password == "change_me":
        password = secrets.token_urlsafe(32)
    # Persist before DDL so a failed CREATE DATABASE can be retried without losing the role password.
    for key, value in {"DB_HOST": "localhost", "DB_PORT": "5432",
                       "DB_NAME": "ai_data_analyst", "DB_USER": "ai_analyst_dev",
                       "DB_PASSWORD": password}.items():
        set_key(str(env_path), key, value)
    admin_password = getpass.getpass("Local postgres administrator password (hidden): ")
    try:
        with psycopg.connect(host="localhost", port=5432, dbname="postgres", user="postgres",
                             password=admin_password, connect_timeout=10, autocommit=True) as conn:
            role = conn.execute("SELECT rolsuper, rolcreatedb, rolcreaterole FROM pg_roles WHERE rolname = %s",
                                ("ai_analyst_dev",)).fetchone()
            if role is None:
                conn.execute(sql.SQL("CREATE ROLE ai_analyst_dev LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION PASSWORD {}")
                             .format(sql.Literal(password)))
            elif any(role):
                raise RuntimeError("Existing project role has elevated privileges; review it locally before proceeding.")
            owner = conn.execute("SELECT pg_get_userbyid(datdba) FROM pg_database WHERE datname = %s",
                                 ("ai_data_analyst",)).fetchone()
            if owner is None:
                conn.execute("CREATE DATABASE ai_data_analyst OWNER ai_analyst_dev")
            elif owner[0] != "ai_analyst_dev":
                raise RuntimeError("Existing database has a different owner; no ownership changes were made.")
            conn.execute("REVOKE ALL ON DATABASE ai_data_analyst FROM PUBLIC")
        with psycopg.connect(host="localhost", port=5432, dbname="ai_data_analyst", user="ai_analyst_dev",
                             password=password, connect_timeout=10) as conn:
            conn.execute("REVOKE CREATE ON SCHEMA public FROM PUBLIC")
            user, database = conn.execute("SELECT current_user, current_database()").fetchone()
        logger.info("Database ready: %s; connected as %s. Development password saved only in local .env.", database, user)
        return 0
    except (psycopg.Error, RuntimeError) as exc:
        # Do not print SQL statements or password-bearing connection objects.
        logger.error("Setup failed (%s, SQLSTATE=%s). Check the local server, administrator login, and existing role/database ownership. Existing role passwords are never reset.",
                     type(exc).__name__, getattr(exc, "sqlstate", None))
        return 1
    finally:
        admin_password = None


if __name__ == "__main__":
    raise SystemExit(main())
