class ApplicationError(RuntimeError):
    """Base exception for application-specific failures."""


class ConfigurationError(ApplicationError):
    """Raised when application configuration is invalid."""


class CrawlerError(ApplicationError):
    """Base exception for crawler-related failures."""


class PageFetchError(CrawlerError):
    """Raised when a page cannot be fetched."""


class RetryableFetchError(PageFetchError):
    """Raised when a transient fetch failure may be retried."""


class ExtractionError(CrawlerError):
    """Raised when required property data cannot be extracted."""
