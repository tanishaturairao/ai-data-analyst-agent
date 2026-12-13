"""Central connection creation for setup utilities and read-only analytics."""

import logging

import psycopg
from pydantic import ValidationError

from app.core.config import load_settings
from app.core.errors import DatabaseConnectionError

logger = logging.getLogger(__name__)


def connect(*, read_only: bool = False) -> psycopg.Connection:
    """Create a context-manageable connection on demand, never during import.

    Setup utilities retain write access. Analytics explicitly request read_only=True.
    The connection context commits/rolls back and closes on exit.
    """
    try:
        settings = load_settings()
    except ValidationError:
        raise DatabaseConnectionError("Invalid database configuration; check local environment settings.") from None
    password = settings.db_password.get_secret_value() if settings.db_password else ""
    if not password or password == "change_me":
        raise DatabaseConnectionError("Set a real DB_PASSWORD in local .env using the setup script.")
    if settings.db_user == "postgres":
        raise DatabaseConnectionError("Use the dedicated development user, not postgres.")
    try:
        conn = psycopg.connect(
            host=settings.db_host, port=settings.db_port, dbname=settings.db_name,
            user=settings.db_user, password=password, connect_timeout=10,
            application_name="ai_analyst_analytics" if read_only else "ai_analyst_setup",
            options="-c timezone=Asia/Kolkata -c statement_timeout=" + ("30000" if read_only else "120000"),
        )
    except psycopg.Error as exc:
        logger.error("Database connection failed (%s).", type(exc).__name__)
        raise DatabaseConnectionError("Cannot connect to PostgreSQL; check service, host, port and local credentials.") from None
    try:
        conn.read_only = read_only
    except psycopg.Error:
        conn.close()
        raise DatabaseConnectionError("Could not configure the database transaction mode.") from None
    return conn
