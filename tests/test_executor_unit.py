"""Executor and connection behavior tested without connecting to PostgreSQL."""

from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import MagicMock

import psycopg
import pytest

from app.core.config import Settings
from app.core.errors import DatabaseConnectionError, QueryExecutionError
from app.database import connection, executor


@pytest.fixture
def cursor(monkeypatch):
    cur = MagicMock()
    cur.__enter__.return_value = cur
    cur.description = [SimpleNamespace(name="revenue")]
    cur.fetchmany.return_value = [(Decimal("1.10"),)]
    conn = MagicMock()
    conn.__enter__.return_value = conn
    conn.cursor.return_value = cur
    factory = MagicMock(return_value=conn)
    monkeypatch.setattr(executor, "connect", factory)
    return cur, conn, factory


def test_parameterized_read_only_executor(cursor):
    cur, conn, factory = cursor
    params = {"city": "O'Reilly"}
    assert executor.execute_query("SELECT %(city)s AS revenue", params) == [{"revenue": Decimal("1.10")}]
    factory.assert_called_once_with(read_only=True)
    cur.execute.assert_called_once_with("SELECT %(city)s AS revenue", params, prepare=True)
    conn.__exit__.assert_called_once()


def test_decimal_dataframe_and_empty_columns(cursor):
    cur, _, _ = cursor
    frame = executor.query_dataframe("SELECT 1.10 AS revenue")
    assert isinstance(frame.loc[0, "revenue"], Decimal)
    cur.fetchmany.return_value = []
    empty = executor.query_dataframe("SELECT 1 AS revenue WHERE FALSE")
    assert empty.empty and list(empty.columns) == ["revenue"]


@pytest.mark.parametrize("sql", ["DELETE FROM orders", "UPDATE orders SET total_amount=0", "SET transaction_read_only=off", "", None])
def test_non_select_statements_rejected_before_connection(monkeypatch, sql):
    factory = MagicMock()
    monkeypatch.setattr(executor, "connect", factory)
    with pytest.raises(QueryExecutionError):
        executor.execute_query(sql)
    factory.assert_not_called()


def test_query_error_is_sanitized_and_connection_closes(cursor, caplog):
    cur, conn, _ = cursor
    cur.execute.side_effect = psycopg.errors.SyntaxError("sensitive-password-and-parameter")
    with pytest.raises(QueryExecutionError, match="42601") as error:
        executor.execute_query("SELECT invalid", ("sensitive-password-and-parameter",))
    assert "sensitive-password" not in str(error.value) + caplog.text
    conn.__exit__.assert_called_once()


def test_result_limit_does_not_silently_truncate(cursor):
    cur, _, _ = cursor
    cur.fetchmany.return_value = [(1,)] * (executor.MAX_ROWS + 1)
    with pytest.raises(QueryExecutionError, match="10,000"):
        executor.execute_query("SELECT 1")


def test_duplicate_columns_rejected(cursor):
    cur, _, _ = cursor
    cur.description = [SimpleNamespace(name="id"), SimpleNamespace(name="id")]
    with pytest.raises(QueryExecutionError, match="unique aliases"):
        executor.execute_query("SELECT 1 AS id, 2 AS id")


def test_connection_failure_is_sanitized(monkeypatch, caplog):
    settings = Settings(_env_file=None, db_password="sensitive-password")
    monkeypatch.setattr(connection, "load_settings", lambda: settings)
    def fail(**kwargs):
        raise psycopg.OperationalError("sensitive-password")
    monkeypatch.setattr(connection.psycopg, "connect", fail)
    with pytest.raises(DatabaseConnectionError) as error:
        connection.connect(read_only=True)
    assert "sensitive-password" not in str(error.value) + caplog.text


def test_connection_sets_read_only_before_use(monkeypatch):
    settings = Settings(_env_file=None, db_password="test-only-password")
    monkeypatch.setattr(connection, "load_settings", lambda: settings)
    conn = MagicMock()
    monkeypatch.setattr(connection.psycopg, "connect", lambda **kwargs: conn)
    assert connection.connect(read_only=True) is conn
    assert conn.read_only is True
