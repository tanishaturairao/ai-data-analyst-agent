"""Opt-in tests of the populated database; transactions leave data unchanged."""

import os

import psycopg
import pytest

from app.database.connection import connect
from scripts.verify_database import verify

pytestmark = [pytest.mark.integration, pytest.mark.skipif(
    os.environ.get("RUN_DB_TESTS") != "1", reason="Set RUN_DB_TESTS=1 for live database checks")]


def test_database_reports_and_constraints():
    report = verify()
    assert all(row["violations"] == 0 for row in report["quality"])
    queries = report["queries"]
    revenue = queries["total_revenue"][0]["revenue_inr"]
    for name in ("revenue_by_city", "revenue_by_state", "monthly_revenue_trend",
                 "revenue_by_category", "revenue_by_payment_method"):
        assert sum(row["revenue_inr"] for row in queries[name]) == revenue
    assert sum(row["orders"] for row in queries["orders_by_status"]) == queries["total_orders"][0]["total_orders"]
    assert not any(report["role"].values())


@pytest.mark.parametrize("statement,error", [
    ("UPDATE public.order_items SET quantity=0 WHERE order_item_id=(SELECT min(order_item_id) FROM public.order_items)", psycopg.errors.CheckViolation),
    ("UPDATE public.products SET category_id=-1 WHERE product_id=(SELECT min(product_id) FROM public.products)", psycopg.errors.ForeignKeyViolation),
    ("UPDATE public.customers SET email=(SELECT email FROM public.customers ORDER BY customer_id LIMIT 1) WHERE customer_id=(SELECT customer_id FROM public.customers ORDER BY customer_id OFFSET 1 LIMIT 1)", psycopg.errors.UniqueViolation),
])
def test_database_rejects_invalid_writes(statement, error):
    with connect() as conn:
        try:
            with pytest.raises(error):
                conn.execute(statement)
        finally:
            conn.rollback()
