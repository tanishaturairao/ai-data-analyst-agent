"""All-status order counts, plus explicitly delivered-only segment AOV."""

from datetime import date

import pandas as pd

from app.analytics._validation import order_filters
from app.analytics.customers import get_customer_segment_summary
from app.database.executor import query_dataframe


def get_order_status_summary() -> pd.DataFrame:
    """Counts include every status; percentages are presentation floats, not money."""
    frame = query_dataframe("""
        SELECT order_status, count(*) AS order_count
        FROM public.orders GROUP BY order_status ORDER BY order_count DESC, order_status
    """)
    frame["order_count"] = frame["order_count"].astype("int64")
    total = frame["order_count"].sum()
    frame["percentage"] = (frame["order_count"] / total * 100).round(2) if total else pd.Series(dtype="float64")
    return frame


def get_average_order_value_by_segment() -> pd.DataFrame:
    """Reuse segment metrics; AOV excludes shipping and non-delivered orders."""
    frame = get_customer_segment_summary()[["customer_segment", "delivered_orders", "average_order_value"]]
    return frame.sort_values(["average_order_value", "customer_segment"], ascending=[False, True], na_position="last").reset_index(drop=True)


def get_orders_by_month(start_date: date | None = None, end_date: date | None = None,
                        city: str | None = None) -> pd.DataFrame:
    """All order statuses, with inclusive start and exclusive end dates."""
    filters, params = order_filters(start_date, end_date, city)
    frame = query_dataframe("""
        SELECT date_trunc('month', o.order_date)::date AS month, count(*) AS order_count,
               count(*) FILTER (WHERE o.order_status='delivered') AS delivered_orders
        FROM public.orders o JOIN public.customers c USING (customer_id) WHERE TRUE
    """ + filters + " GROUP BY month ORDER BY month", params)
    frame["month"] = pd.to_datetime(frame["month"])
    for column in ("order_count", "delivered_orders"):
        frame[column] = frame[column].astype("int64")
    return frame
