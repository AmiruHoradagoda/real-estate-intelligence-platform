# =============Imports =============
# Standard library utilities, YAML parsing, and Pydantic validation.

from pathlib import Path
from typing import Literal, Self

import yaml
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
    ValidationError,
    model_validator,
)

from real_estate_intelligence_platform.core.exceptions import ConfigurationError

# =============Shared Configuration Base =============
# Common validation rules inherited by all configuration models.


class BaseConfig(BaseModel):
    """Base configuration model shared by all settings."""

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
    )


# =============Project Settings =============
# Project name and version from the YAML configuration.


class ProjectConfig(BaseConfig):
    """Project identification settings."""

    name: str = Field(min_length=1)
    version: str = Field(min_length=1)


# =============Crawler Settings =============
# Crawl limits, request timing, retries, and browser options.


class CrawlerConfig(BaseConfig):
    """Web crawler execution settings."""

    base_url: HttpUrl
    max_pages: int = Field(gt=0)
    max_depth: int = Field(ge=0)
    max_concurrency: int = Field(gt=0)
    request_delay_seconds: float = Field(ge=0)
    timeout_ms: int = Field(gt=0)
    max_retries: int = Field(ge=0)
    headless: bool
    respect_robots_txt: bool


# =============Data and Storage Paths =============
# Application paths and their resolution relative to the project root.


class PathsConfig(BaseConfig):
    """Application data and storage paths."""

    raw_data: Path
    markdown: Path
    corpus: Path
    chunks: Path
    evaluation: Path
    qdrant: Path
    cache: Path
    prompts: Path
    results: Path
    reports: Path
    logs: Path

    def resolve_relative_to(
        self,
        project_root: Path,
    ) -> Self:
        """Return paths resolved relative to the project root."""

        resolved_paths = {
            name: (project_root / path).resolve()
            for name, path in self.model_dump().items()
        }

        return type(self)(**resolved_paths)


# =============Chunking Strategies =============
# Settings and validation for fixed, sliding, semantic, parent-child, and late chunking.


class FixedChunkingConfig(BaseConfig):
    """Fixed-size token chunking settings."""

    chunk_size: int = Field(gt=0)


class SlidingChunkingConfig(BaseConfig):
    """Sliding-window chunking settings."""

    chunk_size: int = Field(gt=0)
    overlap: int = Field(ge=0)

    @model_validator(mode="after")
    def validate_overlap(self) -> Self:
        """Ensure overlap is smaller than the chunk size."""

        if self.overlap >= self.chunk_size:
            raise ValueError("Overlap must be smaller than chunk size")

        return self


class SemanticChunkingConfig(BaseConfig):
    """Semantic chunking settings."""

    max_chunk_size: int = Field(gt=0)

    similarity_threshold: float = Field(
        ge=0.0,
        le=1.0,
    )


class ParentChildChunkingConfig(BaseConfig):
    """Hierarchical parent-child chunking settings."""

    parent_size: int = Field(gt=0)
    child_size: int = Field(gt=0)
    child_overlap: int = Field(ge=0)

    @model_validator(mode="after")
    def validate_sizes(self) -> Self:
        """Validate relationships between parent and child sizes."""

        if self.child_size >= self.parent_size:
            raise ValueError("Child size must be smaller than parent size")

        if self.child_overlap >= self.child_size:
            raise ValueError("Child overlap must be smaller than child size")

        return self


class LateChunkingConfig(BaseConfig):
    """Late chunking settings."""

    chunk_size: int = Field(gt=0)


# =============Combined Chunking Settings =============
# Group all chunking strategy models into one configuration section.


class ChunkingConfig(BaseConfig):
    """Configuration for all supported chunking strategies."""

    fixed: FixedChunkingConfig
    sliding: SlidingChunkingConfig
    semantic: SemanticChunkingConfig
    parent_child: ParentChildChunkingConfig
    late: LateChunkingConfig


# =============Retrieval Settings =============
# Number of results returned by vector retrieval.


class RetrievalConfig(BaseConfig):
    """Vector retrieval settings."""

    top_k: int = Field(gt=0)


# =============Semantic Cache Settings =============
# Cache similarity threshold and FAQ prewarming options.


class CAGConfig(BaseConfig):
    """Semantic caching settings."""

    similarity_threshold: float = Field(
        ge=0.0,
        le=1.0,
    )

    faq_prewarming: bool


# =============Corrective Retrieval Settings =============
# Confidence threshold and maximum retrieval corrections.


class CRAGConfig(BaseConfig):
    """Corrective retrieval settings."""

    confidence_threshold: float = Field(
        ge=0.0,
        le=1.0,
    )

    max_corrections: int = Field(ge=0)


# =============Logging Settings =============
# Allowed logging levels and the log file path.


class LoggingConfig(BaseConfig):
    """Application logging settings."""

    level: Literal[
        "DEBUG",
        "INFO",
        "WARNING",
        "ERROR",
        "CRITICAL",
    ]

    file: Path
    max_bytes: int = Field(gt=0)
    backup_count: int = Field(ge=1)


# =============Application Configuration =============
# Root model combining every application configuration section.


class AppConfig(BaseConfig):
    """Root configuration for the application."""

    project: ProjectConfig
    crawler: CrawlerConfig
    paths: PathsConfig
    chunking: ChunkingConfig
    retrieval: RetrievalConfig
    cag: CAGConfig
    crag: CRAGConfig
    logging: LoggingConfig


# =============Project Root Discovery =============
# Locate the project directory containing config.yaml and pyproject.toml.


def find_project_root(
    start: Path | None = None,
) -> Path:
    """Find the project root by searching parent directories.

    Args:
        start: Directory from which to begin searching.
            Defaults to the current working directory.

    Returns:
        Absolute path to the project root.

    Raises:
        FileNotFoundError: If no project root is found.
    """

    current = (start or Path.cwd()).resolve()

    for directory in (current, *current.parents):
        has_config = (directory / "config.yaml").is_file()

        has_project = (directory / "pyproject.toml").is_file()

        if has_config and has_project:
            return directory

    raise FileNotFoundError(
        "Could not find project root containing config.yaml and pyproject.toml"
    )


# =============Configuration Loading =============
# Read YAML, validate settings, and resolve data and logging paths.


def load_config(
    config_path: str | Path | None = None,
) -> AppConfig:
    """Load and validate the application configuration.

    Args:
        config_path: Optional path to a YAML configuration file.
            If omitted, discover config.yaml from the project root.

    Returns:
        Validated application configuration with absolute paths.

    Raises:
        ConfigurationError: If the configuration cannot be
            read, parsed, or validated.
    """

    try:
        if config_path is None:
            project_root = find_project_root()
            path = project_root / "config.yaml"

        else:
            path = Path(config_path).resolve()
            project_root = path.parent

        with path.open(
            mode="r",
            encoding="utf-8",
        ) as file:
            raw_config = yaml.safe_load(file)

        config = AppConfig.model_validate(raw_config)

        resolved_paths = config.paths.resolve_relative_to(project_root)

        resolved_logging = LoggingConfig(
            level=config.logging.level,
            file=(project_root / config.logging.file).resolve(),
            max_bytes=config.logging.max_bytes,
            backup_count=config.logging.backup_count,
        )

        return config.model_copy(
            update={
                "paths": resolved_paths,
                "logging": resolved_logging,
            }
        )

    except (OSError, yaml.YAMLError, ValidationError) as exc:
        raise ConfigurationError(
            f"Failed to load application configuration: {exc}"
        ) from exc


# =============Configuration Errors =============
# Custom exception used when configuration loading fails.
