"""Small validators and parameterized date/location filters shared by analytics."""

from datetime import date

from app.core.errors import AnalyticsValidationError


def validate_limit(limit: int | None, *, allow_none: bool = False) -> None:
    if limit is None and allow_none:
        return
    if type(limit) is not int or not 1 <= limit <= 100:
        raise AnalyticsValidationError("limit must be an integer between 1 and 100.")


def validate_id(value: int, name: str) -> None:
    if type(value) is not int or value <= 0:
        raise AnalyticsValidationError(f"{name} must be a positive integer.")


def order_filters(start_date: date | None = None, end_date: date | None = None,
                  city: str | None = None) -> tuple[str, tuple]:
    """Return trusted SQL fragments using o/c aliases; values are bound separately.

    start_date is inclusive; end_date is exclusive. Equal bounds give an empty range.
    datetime and arbitrary strings are rejected: business filters are calendar dates.
    """
    for name, value in (("start_date", start_date), ("end_date", end_date)):
        if value is not None and type(value) is not date:
            raise AnalyticsValidationError(f"{name} must be a datetime.date or None.")
    if start_date is not None and end_date is not None and end_date < start_date:
        raise AnalyticsValidationError("end_date must not precede start_date.")
    if city is not None and (not isinstance(city, str) or not city.strip() or len(city) > 80):
        raise AnalyticsValidationError("city must be a nonblank string of at most 80 characters.")
    clauses, values = [], []
    if start_date is not None:
        clauses.append("o.order_date >= %s")
        values.append(start_date)
    if end_date is not None:
        clauses.append("o.order_date < %s")
        values.append(end_date)
    if city is not None:
        clauses.append("c.city = %s")
        values.append(city)
    return (" AND " + " AND ".join(clauses) if clauses else ""), tuple(values)
