"""Public Phase 3 analytics API: trusted functions returning DataFrames or a summary."""

from app.analytics.customers import (
    get_customer_activity, get_customer_segment_summary, get_top_customers_by_lifetime_value,
)
from app.analytics.models import BusinessSummary
from app.analytics.orders import (
    get_average_order_value_by_segment, get_orders_by_month, get_order_status_summary,
)
from app.analytics.products import (
    get_category_performance, get_product_performance,
    get_top_products_by_quantity, get_top_products_by_revenue,
)
from app.analytics.revenue import (
    get_monthly_revenue, get_revenue_by_category, get_revenue_by_city,
    get_revenue_by_payment_method, get_revenue_by_state,
)
from app.analytics.summary import get_business_summary

__all__ = [
    "BusinessSummary", "get_business_summary", "get_monthly_revenue",
    "get_revenue_by_city", "get_revenue_by_state", "get_revenue_by_category",
    "get_revenue_by_payment_method", "get_top_products_by_revenue", "get_top_products_by_quantity",
    "get_category_performance", "get_product_performance", "get_top_customers_by_lifetime_value",
    "get_customer_segment_summary", "get_customer_activity", "get_order_status_summary",
    "get_average_order_value_by_segment", "get_orders_by_month",
]
