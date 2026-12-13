"""Central console logging setup for the application entry point."""

import logging


def configure_logging(level: str) -> None:
    """Configure one console handler; repeated startup calls do not duplicate it."""
    logging.basicConfig(
        level=level,
        format="%(levelname)s | %(name)s | %(message)s",
        force=True,
    )
