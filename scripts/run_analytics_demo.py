"""Print a small read-only analytics report; no UI or charts."""

from dataclasses import asdict
import logging

from app.analytics.customers import get_customer_segment_summary
from app.analytics.products import get_top_products_by_revenue
from app.analytics.revenue import get_monthly_revenue, get_revenue_by_city
from app.analytics.summary import get_business_summary
from app.core.errors import DatabaseConnectionError, QueryExecutionError
from app.core.logging_config import configure_logging


def main() -> int:
    configure_logging("INFO")
    logging.info("Phase 3 analytics demo starting")
    try:
        print("\nBusiness summary")
        for name, value in asdict(get_business_summary()).items():
            print(f"{name}: {value}")
        reports = [
            ("Top 5 cities by revenue (INR)", get_revenue_by_city(limit=5)),
            ("Top 5 products by revenue (INR)", get_top_products_by_revenue(limit=5)),
            ("Monthly revenue tail (INR; December 2026 is partial)", get_monthly_revenue().tail(6)),
            ("Customer segment summary (INR)", get_customer_segment_summary()),
        ]
        for title, frame in reports:
            print(f"\n{title}\n{frame.to_string(index=False)}")
    except (DatabaseConnectionError, QueryExecutionError) as exc:
        logging.error("Analytics demo failed: %s", exc)
        return 1
    logging.info("Phase 3 analytics demo complete")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
