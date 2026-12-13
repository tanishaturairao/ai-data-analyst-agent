"""Minimal connection helper for Phase 2 setup, loading, and verification only."""

import psycopg

from app.core.config import load_settings


def connect() -> psycopg.Connection:
    """Open a development-user connection on demand; never connect during import."""
    settings = load_settings()
    password = settings.db_password.get_secret_value() if settings.db_password else ""
    if not password or password == "change_me":
        raise ValueError("Set a real DB_PASSWORD in your local .env using the setup script.")
    if settings.db_user == "postgres":
        raise ValueError("Use the dedicated development user, not postgres.")
    return psycopg.connect(host=settings.db_host, port=settings.db_port,
                          dbname=settings.db_name, user=settings.db_user, password=password,
                          connect_timeout=10, application_name="ai_analyst_phase2",
                          options="-c timezone=Asia/Kolkata -c statement_timeout=120000")
