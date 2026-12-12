import pytest

from real_estate_intelligence_platform.core.exceptions import (
    ApplicationError,
    ConfigurationError,
    CrawlerError,
    ExtractionError,
    PageFetchError,
    RetryableFetchError,
)


def test_configuration_error_hierarchy():
    """Verify configuration errors belong to application errors."""

    assert issubclass(
        ConfigurationError,
        ApplicationError,
    )


def test_crawler_error_hierarchy():
    """Verify crawler exceptions follow the expected hierarchy."""

    assert issubclass(
        PageFetchError,
        CrawlerError,
    )

    assert issubclass(
        ExtractionError,
        CrawlerError,
    )


def test_retryable_error_hierarchy():
    """Verify retryable errors can be caught as fetch errors."""

    with pytest.raises(PageFetchError):
        raise RetryableFetchError("Temporary failure")


def test_exception_chaining():
    """Verify that translated exceptions preserve their cause."""

    original_error = TimeoutError("Connection timed out")

    with pytest.raises(RetryableFetchError) as captured:
        raise RetryableFetchError("Page navigation failed") from original_error

    assert captured.value.__cause__ is original_error
