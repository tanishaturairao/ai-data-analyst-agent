"""Delivered product/category quantities and allocated net merchandise revenue."""

import pandas as pd

from app.analytics._validation import validate_id, validate_limit
from app.core.errors import EntityNotFoundError
from app.database.executor import query_dataframe


def _top_products(metric: str, limit: int) -> pd.DataFrame:
    validate_limit(limit)
    sort = {"revenue": "revenue", "quantity": "quantity"}[metric]
    return query_dataframe("""
        SELECT p.product_id, p.product_name, sum(r.quantity)::bigint AS quantity,
               sum(r.net_revenue) AS revenue, count(DISTINCT r.order_id) AS order_count
        FROM public.delivered_item_revenue r JOIN public.products p USING (product_id)
        GROUP BY p.product_id, p.product_name
    """ + f" ORDER BY {sort} DESC, p.product_id LIMIT %s", (limit,))


def get_top_products_by_revenue(limit: int = 10) -> pd.DataFrame:
    return _top_products("revenue", limit)


def get_top_products_by_quantity(limit: int = 10) -> pd.DataFrame:
    return _top_products("quantity", limit)


def get_category_performance() -> pd.DataFrame:
    """Include categories with no delivered sales; order counts are distinct per category."""
    return query_dataframe("""
        SELECT c.category_id, c.category_name, count(DISTINCT p.product_id) AS product_count,
               count(DISTINCT r.order_id) AS order_count,
               coalesce(sum(r.quantity),0)::bigint AS quantity,
               coalesce(sum(r.net_revenue),0)::numeric(18,2) AS revenue
        FROM public.categories c LEFT JOIN public.products p USING (category_id)
        LEFT JOIN public.delivered_item_revenue r USING (product_id)
        GROUP BY c.category_id, c.category_name ORDER BY revenue DESC, c.category_id
    """)


def get_product_performance(product_id: int) -> pd.DataFrame:
    """One row for an existing product (zero sales allowed); missing ID raises an error."""
    validate_id(product_id, "product_id")
    frame = query_dataframe("""
        SELECT p.product_id, p.product_name, p.category_id, p.active,
               p.unit_price AS current_unit_price, p.stock_quantity,
               count(DISTINCT r.order_id) AS order_count,
               coalesce(sum(r.quantity),0)::bigint AS quantity,
               coalesce(sum(r.net_revenue),0)::numeric(18,2) AS revenue
        FROM public.products p LEFT JOIN public.delivered_item_revenue r USING (product_id)
        WHERE p.product_id=%s
        GROUP BY p.product_id ORDER BY p.product_id
    """, (product_id,))
    if frame.empty:
        raise EntityNotFoundError(f"Product {product_id} does not exist.")
    return frame
