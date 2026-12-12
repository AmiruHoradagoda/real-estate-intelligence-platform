import logging

import pytest

from real_estate_intelligence_platform.core.config import (
    LoggingConfig,
)
from real_estate_intelligence_platform.core.logging import (
    APP_LOGGER_NAME,
    configure_logging,
)


@pytest.fixture
def logging_config(tmp_path):
    """Provide isolated logging configuration for tests."""

    return LoggingConfig(
        level="INFO",
        file=tmp_path / "logs" / "application.log",
        max_bytes=1024,
        backup_count=2,
    )


@pytest.fixture(autouse=True)
def cleanup_logging():
    """Close application log handlers after each test."""

    yield

    logger = logging.getLogger(APP_LOGGER_NAME)

    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
        handler.close()

    logger.setLevel(logging.NOTSET)
    logger.propagate = True


def test_log_file_created(logging_config):
    """Verify that logging initializes its output file."""

    configure_logging(logging_config)

    assert logging_config.file.exists()


def test_message_written_to_file(logging_config):
    """Verify that application messages reach the log file."""

    configure_logging(logging_config)

    logger = logging.getLogger(f"{APP_LOGGER_NAME}.test")

    logger.info("Sample log message")

    content = logging_config.file.read_text(encoding="utf-8")

    assert "Sample log message" in content
    assert "INFO" in content


def test_debug_messages_filtered(logging_config):
    """Verify that DEBUG messages are filtered at INFO level."""

    configure_logging(logging_config)

    logger = logging.getLogger(f"{APP_LOGGER_NAME}.test")

    logger.debug("Hidden debug message")
    logger.info("Visible info message")

    content = logging_config.file.read_text(encoding="utf-8")

    assert "Hidden debug message" not in content
    assert "Visible info message" in content


def test_no_duplicate_handlers(logging_config):
    """Verify that repeated configuration replaces handlers."""

    configure_logging(logging_config)
    configure_logging(logging_config)

    logger = logging.getLogger(APP_LOGGER_NAME)

    assert len(logger.handlers) == 2


def test_exception_traceback_logged(logging_config):
    """Verify that exception logging includes traceback data."""

    configure_logging(logging_config)

    logger = logging.getLogger(f"{APP_LOGGER_NAME}.test")

    try:
        raise ValueError("Sample failure")

    except ValueError:
        logger.exception("Operation failed")

    content = logging_config.file.read_text(encoding="utf-8")

    assert "Operation failed" in content
    assert "Traceback" in content
    assert "ValueError: Sample failure" in content


def test_log_rotation(tmp_path):
    """Verify rotation respects configured retention limits."""

    config = LoggingConfig(
        level="INFO",
        file=tmp_path / "application.log",
        max_bytes=256,
        backup_count=2,
    )

    configure_logging(config)

    logger = logging.getLogger(f"{APP_LOGGER_NAME}.rotation_test")

    for index in range(50):
        logger.info("Rotation test message %d: %s", index, "x" * 100)

    # TODO: Assert active log file exists.
    assert config.file.exists()

    # TODO: Assert first backup exists.
    assert config.file.with_name(f"{config.file.name}.1").exists()

    # TODO: Assert second backup exists.
    assert config.file.with_name(f"{config.file.name}.2").exists()

    # TODO: Assert third backup does not exist.
    assert not config.file.with_name(f"{config.file.name}.3").exists()
