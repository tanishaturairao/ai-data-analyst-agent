"""Run the Phase 1 foundation check with python -m app.main."""

import logging

from pydantic import ValidationError

from app.core.config import load_settings
from app.core.logging_config import configure_logging

logger = logging.getLogger(__name__)


def main() -> int:
    """Initialize configuration and logging, returning a process exit code."""
    try:
        settings = load_settings()
    except ValidationError as exc:
        configure_logging("ERROR")
        # Show invalid field names without exposing their potentially sensitive values.
        fields = ", ".join(
            ".".join(str(part) for part in error["loc"])
            for error in exc.errors(include_input=False, include_url=False)
        )
        logger.error("Invalid configuration for: %s. Check .env and environment variables.", fields)
        return 1

    configure_logging(settings.log_level)
    logger.info("%s starting", settings.app_name)
    logger.info("Environment: %s", settings.app_env)
    logger.info("Phase 1 environment check successful")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
