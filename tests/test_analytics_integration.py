"""Opt-in PostgreSQL analytics acceptance tests against the Phase 2 fixture dataset."""

from datetime import date
from decimal import Decimal
import os

import pandas as pd
import pytest

from app import analytics as a
from app.core.errors import EntityNotFoundError, QueryExecutionError
from app.database.executor import execute_query, query_dataframe

pytestmark = [pytest.mark.integration, pytest.mark.skipif(
    os.environ.get("RUN_DB_TESTS") != "1", reason="Set RUN_DB_TESTS=1 for live database checks")]


@pytest.fixture(scope="module")
def summary():
    return a.get_business_summary()


def test_summary_matches_phase2(summary):
    assert summary.total_customers == 4000
    assert summary.total_orders == 24000
    assert summary.delivered_orders == 21180
    assert summary.delivered_revenue == Decimal("837060300.13")
    assert summary.average_order_value == Decimal("39521.26")
    assert summary.active_products == 383
    assert summary.city_count == 10
    assert (summary.start_date, summary.end_date) == (date(2025,1,1), date(2026,12,1))


@pytest.mark.parametrize("function", [a.get_monthly_revenue, a.get_revenue_by_city, a.get_revenue_by_state,
                                     a.get_revenue_by_category, a.get_revenue_by_payment_method,
                                     a.get_category_performance, a.get_customer_segment_summary])
def test_exact_revenue_reconciliation(summary, function):
    frame = function()
    assert all(isinstance(value, Decimal) for value in frame["revenue"])
    assert sum(frame["revenue"], Decimal(0)) == summary.delivered_revenue


@pytest.mark.parametrize("function,column", [
    (a.get_top_products_by_revenue, "revenue"), (a.get_top_products_by_quantity, "quantity"),
    (a.get_top_customers_by_lifetime_value, "lifetime_value"),
])
def test_rankings(function, column):
    frame = function(limit=5)
    assert len(frame) == 5
    assert frame[column].is_monotonic_decreasing


def test_order_and_customer_counts(summary):
    assert a.get_order_status_summary()["order_count"].sum() == summary.total_orders
    months = a.get_orders_by_month()
    assert months["order_count"].sum() == summary.total_orders
    assert months["delivered_orders"].sum() == summary.delivered_orders
    segments = a.get_customer_segment_summary()
    assert segments["customer_count"].sum() == summary.total_customers
    assert segments["total_orders"].sum() == summary.total_orders
    assert segments["delivered_orders"].sum() == summary.delivered_orders
    aov = a.get_average_order_value_by_segment().set_index("customer_segment")
    assert aov.loc["premium", "average_order_value"] > aov.loc["regular", "average_order_value"]


def test_date_and_city_filters(summary):
    start, end = date(2025,1,1), date(2026,1,1)
    frame = a.get_monthly_revenue(start, end, "Hyderabad")
    expected = execute_query("""
        SELECT sum(o.total_amount-o.shipping_amount) AS revenue, count(*) AS count
        FROM public.orders o JOIN public.customers c USING (customer_id)
        WHERE o.order_status='delivered' AND o.order_date >= %s AND o.order_date < %s AND c.city=%s
    """, (start, end, "Hyderabad"))[0]
    assert 0 < sum(frame["revenue"]) < summary.delivered_revenue
    assert sum(frame["revenue"]) == expected["revenue"]
    assert frame["order_count"].sum() == expected["count"]
    assert frame["month"].min() >= pd.Timestamp(start)
    assert frame["month"].max() < pd.Timestamp(end)
    assert a.get_monthly_revenue(start, start).empty
    assert a.get_monthly_revenue(city="Hyderabad' OR TRUE --").empty
    cities = a.get_revenue_by_city(start_date=start, end_date=end)
    states = a.get_revenue_by_state(start_date=start, end_date=end)
    monthly = a.get_monthly_revenue(start, end)
    assert sum(cities["revenue"]) == sum(states["revenue"]) == sum(monthly["revenue"])


def test_existing_entity_reports():
    product = a.get_product_performance(1)
    customer = a.get_customer_activity(1)
    assert len(product) == len(customer) == 1
    assert product.loc[0, "product_id"] == customer.loc[0, "customer_id"] == 1
    assert isinstance(product.loc[0, "revenue"], Decimal)
    assert customer.loc[0, "total_orders"] >= customer.loc[0, "delivered_orders"]


@pytest.mark.parametrize("function", [a.get_product_performance, a.get_customer_activity])
def test_nonexistent_entity(function):
    with pytest.raises(EntityNotFoundError):
        function(999999999)


def test_read_only_transaction_and_write_cte_rejection():
    assert execute_query("SELECT current_setting('transaction_read_only') AS mode")[0]["mode"] == "on"
    with pytest.raises(QueryExecutionError, match="25006"):
        execute_query("WITH attempted_write AS (UPDATE public.products SET stock_quantity=stock_quantity WHERE product_id=1 RETURNING product_id) SELECT * FROM attempted_write")
    # A failed query must not poison a later connection.
    assert execute_query("SELECT 1 AS healthy")[0]["healthy"] == 1


def test_multiple_commands_rejected():
    with pytest.raises(QueryExecutionError):
        execute_query("SELECT 1; SELECT 2")


def test_dataframe_empty_schema_and_numeric_types():
    frame = query_dataframe("SELECT order_id, total_amount FROM public.orders WHERE order_id=%s", (-1,))
    assert frame.empty and list(frame) == ["order_id", "total_amount"]
    value = query_dataframe("SELECT 1.10::numeric AS amount").loc[0, "amount"]
    assert isinstance(value, Decimal) and value == Decimal("1.10")
