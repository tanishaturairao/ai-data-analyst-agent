"""No-server tests for analytics arguments, SQL binding, and typed contracts."""

from datetime import date, datetime
from decimal import Decimal

import pandas as pd
import pytest

from app.analytics import customers, products, revenue, summary
from app.analytics._validation import order_filters, validate_id, validate_limit
from app.analytics.models import BusinessSummary
from app.core.errors import AnalyticsValidationError, EntityNotFoundError


@pytest.mark.parametrize("value", [0, -1, 101, 1.5, "5", True, None])
def test_invalid_limits(value):
    with pytest.raises(AnalyticsValidationError):
        validate_limit(value)


def test_limit_boundaries():
    validate_limit(1)
    validate_limit(100)
    validate_limit(None, allow_none=True)


@pytest.mark.parametrize("value", [0, -1, 1.5, "1", True, None])
def test_invalid_ids(value):
    with pytest.raises(AnalyticsValidationError):
        validate_id(value, "product_id")


@pytest.mark.parametrize("start,end", [
    ("2025-01-01", None), (None, "2026-01-01"),
    (datetime(2025,1,1), None), (date(2026,1,1), date(2025,1,1)),
])
def test_invalid_dates(start, end):
    with pytest.raises(AnalyticsValidationError):
        order_filters(start, end)


def test_date_filter_and_city_values_are_parameters(monkeypatch):
    calls = []
    def capture(sql, params):
        calls.append((sql, params))
        return pd.DataFrame(columns=["month", "revenue", "order_count", "average_order_value"])
    monkeypatch.setattr(revenue, "query_dataframe", capture)
    city = "Hyderabad' OR TRUE --"
    result = revenue.get_monthly_revenue(date(2025,1,1), date(2026,1,1), city)
    sql, params = calls[0]
    assert city not in sql
    assert params == (date(2025,1,1), date(2026,1,1), city)
    assert "o.order_date >= %s" in sql and "o.order_date < %s" in sql
    assert result.empty and list(result) == ["month", "revenue", "order_count", "average_order_value"]
    assert pd.api.types.is_datetime64_any_dtype(result["month"])


@pytest.mark.parametrize("value", ["", " ", "x" * 81, 123])
def test_invalid_city(value):
    with pytest.raises(AnalyticsValidationError):
        order_filters(city=value)


def test_equal_dates_mean_empty_interval():
    day = date(2025,1,1)
    _, params = order_filters(day, day)
    assert params == (day, day)


def test_summary_contract(monkeypatch):
    data = dict(total_customers=2, total_orders=3, delivered_orders=2,
                delivered_revenue=Decimal("101.10"), average_order_value=Decimal("50.55"),
                active_products=4, city_count=1, start_date=date(2025,1,1), end_date=date(2026,1,1))
    monkeypatch.setattr(summary, "execute_query", lambda sql: [data])
    result = summary.get_business_summary()
    assert isinstance(result, BusinessSummary)
    assert result.delivered_revenue == Decimal("101.10")
    assert isinstance(result.start_date, date)


@pytest.mark.parametrize("module,function", [(products, "get_product_performance"), (customers, "get_customer_activity")])
def test_missing_entity_contract(monkeypatch, module, function):
    monkeypatch.setattr(module, "query_dataframe", lambda sql, params: pd.DataFrame())
    with pytest.raises(EntityNotFoundError):
        getattr(module, function)(999999)


def test_invalid_input_does_not_query(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("Invalid input reached the database")
    monkeypatch.setattr(products, "query_dataframe", forbidden)
    with pytest.raises(AnalyticsValidationError):
        products.get_top_products_by_revenue(0)
    with pytest.raises(AnalyticsValidationError):
        products.get_product_performance(-1)
