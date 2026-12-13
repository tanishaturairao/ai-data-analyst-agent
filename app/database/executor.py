"""Execute trusted, parameterized analytics SQL in read-only transactions.

This is an accidental-write guard, not the Phase 6 validator for untrusted model SQL.
"""

import logging
import re
from time import perf_counter
from typing import Any

import pandas as pd
import psycopg

from app.core.errors import QueryExecutionError
from app.database.connection import connect

logger = logging.getLogger(__name__)
Parameters = tuple[Any, ...] | dict[str, Any] | None
MAX_ROWS = 10_000


def _fetch(query: str, params: Parameters = None) -> tuple[list[str], list[tuple]]:
    if not isinstance(query, str) or not re.match(r"^\s*(SELECT|WITH)\b", query, flags=re.IGNORECASE):
        raise QueryExecutionError("Analytics queries must start with SELECT or WITH.")
    started = perf_counter()
    try:
        with connect(read_only=True) as conn, conn.cursor() as cursor:
            # Extended-query preparation rejects multiple SQL commands in one call.
            cursor.execute(query, params, prepare=True)
            if cursor.description is None:
                raise QueryExecutionError("Analytics query must return tabular results.")
            columns = [column.name for column in cursor.description]
            if len(columns) != len(set(columns)):
                raise QueryExecutionError("Use unique aliases for query result columns.")
            rows = cursor.fetchmany(MAX_ROWS + 1)
            if len(rows) > MAX_ROWS:
                raise QueryExecutionError("Analytics result exceeds 10,000 rows; aggregate or limit the query.")
        logger.debug("Analytics query completed in %.3fs; %s rows.", perf_counter() - started, len(rows))
        return columns, rows
    except psycopg.Error as exc:
        code = exc.sqlstate or "unknown"
        logger.error("Analytics query failed (%s; SQLSTATE=%s).", type(exc).__name__, code)
        # Neither SQL text nor parameter values nor raw server error text escapes this boundary.
        raise QueryExecutionError(f"Analytics query failed (SQLSTATE={code}); check SQL, permissions and timeout.") from None


def execute_query(sql: str, params: Parameters = None) -> list[dict[str, Any]]:
    """Return raw Python values (including Decimal and date), with explicit column names."""
    columns, rows = _fetch(sql, params)
    return [dict(zip(columns, row, strict=True)) for row in rows]


def query_dataframe(sql: str, params: Parameters = None) -> pd.DataFrame:
    """Return a DataFrame, preserving Decimal money and columns for empty results."""
    columns, rows = _fetch(sql, params)
    return pd.DataFrame.from_records(rows, columns=columns, coerce_float=False)
