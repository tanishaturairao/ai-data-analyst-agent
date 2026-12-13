"""One typed summary contract; tabular analytics remain DataFrames."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class BusinessSummary:
    total_customers: int
    total_orders: int
    delivered_orders: int
    delivered_revenue: Decimal
    average_order_value: Decimal | None
    active_products: int
    city_count: int
    start_date: date | None
    end_date: date | None
