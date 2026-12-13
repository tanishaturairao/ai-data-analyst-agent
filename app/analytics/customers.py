"""Customer lifetime value and activity with explicit delivered-only money."""

import pandas as pd

from app.analytics._validation import validate_id, validate_limit
from app.core.errors import EntityNotFoundError
from app.database.executor import query_dataframe


def get_top_customers_by_lifetime_value(limit: int = 10) -> pd.DataFrame:
    validate_limit(limit)
    return query_dataframe("""
        SELECT c.customer_id, c.customer_name, c.city, c.customer_segment,
               count(*) AS delivered_orders, sum(o.total_amount-o.shipping_amount) AS lifetime_value
        FROM public.customers c JOIN public.orders o USING (customer_id)
        WHERE o.order_status='delivered'
        GROUP BY c.customer_id ORDER BY lifetime_value DESC, c.customer_id LIMIT %s
    """, (limit,))


def get_customer_segment_summary() -> pd.DataFrame:
    """Customer count includes nonbuyers; all orders counted, revenue/AOV delivered only."""
    return query_dataframe("""
        SELECT c.customer_segment, count(DISTINCT c.customer_id) AS customer_count,
               count(o.order_id) AS total_orders,
               count(o.order_id) FILTER (WHERE o.order_status='delivered') AS delivered_orders,
               coalesce(sum(o.total_amount-o.shipping_amount) FILTER (WHERE o.order_status='delivered'),0)::numeric(18,2) AS revenue,
               round(avg(o.total_amount-o.shipping_amount) FILTER (WHERE o.order_status='delivered'),2) AS average_order_value
        FROM public.customers c LEFT JOIN public.orders o USING (customer_id)
        GROUP BY c.customer_segment ORDER BY revenue DESC, c.customer_segment
    """)


def get_customer_activity(customer_id: int) -> pd.DataFrame:
    """One-row all-order activity summary; money is delivered-only. Missing ID raises."""
    validate_id(customer_id, "customer_id")
    frame = query_dataframe("""
        SELECT c.customer_id, c.customer_name, c.city, c.customer_segment, c.signup_date,
               count(o.order_id) AS total_orders,
               count(o.order_id) FILTER (WHERE o.order_status='delivered') AS delivered_orders,
               coalesce(sum(o.total_amount-o.shipping_amount) FILTER (WHERE o.order_status='delivered'),0)::numeric(18,2) AS lifetime_value,
               min(o.order_date) AS first_order_date, max(o.order_date) AS last_order_date
        FROM public.customers c LEFT JOIN public.orders o USING (customer_id)
        WHERE c.customer_id=%s GROUP BY c.customer_id ORDER BY c.customer_id
    """, (customer_id,))
    if frame.empty:
        raise EntityNotFoundError(f"Customer {customer_id} does not exist.")
    for column in ("signup_date", "first_order_date", "last_order_date"):
        frame[column] = pd.to_datetime(frame[column])
    return frame
