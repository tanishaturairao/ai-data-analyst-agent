"""Delivered merchandise revenue: after both discounts, excluding shipping."""

from datetime import date

import pandas as pd

from app.analytics._validation import order_filters, validate_limit
from app.database.executor import query_dataframe


def get_monthly_revenue(start_date: date | None = None, end_date: date | None = None,
                        city: str | None = None) -> pd.DataFrame:
    """Delivered months with activity; dates use [start_date, end_date). No gap filling."""
    filters, params = order_filters(start_date, end_date, city)
    frame = query_dataframe("""
        SELECT date_trunc('month', o.order_date)::date AS month,
               sum(o.total_amount-o.shipping_amount) AS revenue,
               count(*) AS order_count,
               round(avg(o.total_amount-o.shipping_amount), 2) AS average_order_value
        FROM public.orders o JOIN public.customers c USING (customer_id)
        WHERE o.order_status='delivered'
    """ + filters + " GROUP BY month ORDER BY month", params)
    frame["month"] = pd.to_datetime(frame["month"])
    frame["order_count"] = frame["order_count"].astype("int64")
    return frame


def _geographic_revenue(dimension: str, limit: int | None,
                       start_date: date | None, end_date: date | None) -> pd.DataFrame:
    validate_limit(limit, allow_none=True)
    filters, params = order_filters(start_date, end_date)
    # Only private fixed identifiers enter SQL text. No caller-supplied identifier is accepted.
    column = {"city": "c.city", "state": "c.state"}[dimension]
    return query_dataframe(f"""
        SELECT {column} AS {dimension}, sum(o.total_amount-o.shipping_amount) AS revenue,
               count(*) AS order_count
        FROM public.orders o JOIN public.customers c USING (customer_id)
        WHERE o.order_status='delivered'
    """ + filters + f" GROUP BY {column} ORDER BY revenue DESC, {column} LIMIT %s", params + (limit,))


def get_revenue_by_city(limit: int | None = None, *, start_date: date | None = None,
                        end_date: date | None = None) -> pd.DataFrame:
    """Rank cities by delivered revenue; limit=None returns all cities."""
    return _geographic_revenue("city", limit, start_date, end_date)


def get_revenue_by_state(limit: int | None = None, *, start_date: date | None = None,
                         end_date: date | None = None) -> pd.DataFrame:
    """Rank states by delivered revenue; limits apply after aggregation."""
    return _geographic_revenue("state", limit, start_date, end_date)


def get_revenue_by_category(limit: int | None = None) -> pd.DataFrame:
    """Use the existing allocation view, never repeat order totals per item."""
    validate_limit(limit, allow_none=True)
    return query_dataframe("""
        SELECT c.category_id, c.category_name, sum(r.net_revenue) AS revenue
        FROM public.delivered_item_revenue r JOIN public.products p USING (product_id)
        JOIN public.categories c USING (category_id)
        GROUP BY c.category_id, c.category_name ORDER BY revenue DESC, c.category_id LIMIT %s
    """, (limit,))


def get_revenue_by_payment_method() -> pd.DataFrame:
    return query_dataframe("""
        SELECT payment_method, sum(total_amount-shipping_amount) AS revenue, count(*) AS order_count
        FROM public.orders WHERE order_status='delivered'
        GROUP BY payment_method ORDER BY revenue DESC, payment_method
    """)
