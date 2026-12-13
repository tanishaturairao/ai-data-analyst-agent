"""All-time business snapshot, evaluated in one SQL statement."""

from app.analytics.models import BusinessSummary
from app.database.executor import execute_query


def get_business_summary() -> BusinessSummary:
    """Return all-order counts/date range and delivered-only merchandise revenue/AOV."""
    rows = execute_query("""
        SELECT (SELECT count(*) FROM public.customers) AS total_customers,
               count(*) AS total_orders,
               count(*) FILTER (WHERE order_status='delivered') AS delivered_orders,
               coalesce(sum(total_amount-shipping_amount) FILTER (WHERE order_status='delivered'), 0)::numeric(18,2) AS delivered_revenue,
               round(avg(total_amount-shipping_amount) FILTER (WHERE order_status='delivered'), 2) AS average_order_value,
               (SELECT count(*) FROM public.products WHERE active) AS active_products,
               (SELECT count(DISTINCT city) FROM public.customers) AS city_count,
               min(order_date) AS start_date, max(order_date) AS end_date
        FROM public.orders
    """)
    return BusinessSummary(**rows[0])
