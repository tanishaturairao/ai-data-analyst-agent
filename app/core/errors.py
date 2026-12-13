"""Application errors with safe, stable messages for callers and future tools."""


class DatabaseConnectionError(RuntimeError):
    """The database connection could not be established or configured."""


class QueryExecutionError(RuntimeError):
    """A trusted analytics query failed or exceeded the result limit."""


class AnalyticsValidationError(ValueError):
    """An analytics argument is invalid."""


class EntityNotFoundError(LookupError):
    """The requested product or customer does not exist."""
