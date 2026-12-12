import logging
from logging.handlers import RotatingFileHandler

from real_estate_intelligence_platform.core.config import (
    LoggingConfig,
)

APP_LOGGER_NAME = "real_estate_intelligence_platform"


def configure_logging(config: LoggingConfig) -> None:
    """Configure console and rotating file logging.

    Args:
        config: Validated application logging settings.

    Raises:
        OSError: If the log directory or file cannot be created.
    """

    config.file.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    formatter = logging.Formatter(
        fmt=("%(asctime)s | %(levelname)s | %(name)s | %(message)s"),
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.setLevel(config.level)

    file_handler = RotatingFileHandler(
        filename=config.file,
        maxBytes=config.max_bytes,
        backupCount=config.backup_count,
        encoding="utf-8",
    )

    file_handler.setFormatter(formatter)
    file_handler.setLevel(config.level)

    app_logger = logging.getLogger(APP_LOGGER_NAME)

    for handler in app_logger.handlers[:]:
        app_logger.removeHandler(handler)
        handler.close()

    app_logger.setLevel(config.level)
    app_logger.propagate = False

    app_logger.addHandler(console_handler)
    app_logger.addHandler(file_handler)
