from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

from real_estate_intelligence_platform.core.config import (
    AppConfig,
    ConfigurationError,
    ParentChildChunkingConfig,
    SlidingChunkingConfig,
    load_config,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def raw_config():
    """Load a fresh configuration dictionary for each test."""

    path = PROJECT_ROOT / "config.yaml"

    return yaml.safe_load(path.read_text(encoding="utf-8"))


def test_load_valid_configuration(raw_config):
    """Verify that valid configuration can be loaded."""

    config = load_config(PROJECT_ROOT / "config.yaml")

    assert isinstance(config, AppConfig)
    assert config.crawler.max_pages > 0
    assert config.retrieval.top_k > 0
    assert config.logging.max_bytes == raw_config["logging"]["max_bytes"]
    assert config.logging.backup_count == raw_config["logging"]["backup_count"]


def test_paths_are_absolute():
    """Verify that configured paths are absolute."""

    config = load_config(PROJECT_ROOT / "config.yaml")

    assert config.paths.corpus.is_absolute()
    assert config.paths.qdrant.is_absolute()
    assert config.logging.file.is_absolute()


def test_invalid_max_pages(raw_config):
    """Reject a negative page limit."""

    raw_config["crawler"]["max_pages"] = -10

    with pytest.raises(ValidationError):
        AppConfig.model_validate(raw_config)


def test_invalid_sliding_overlap():
    """Reject overlap greater than or equal to chunk size."""

    with pytest.raises(ValidationError):
        SlidingChunkingConfig(
            chunk_size=256,
            overlap=300,
        )


def test_invalid_parent_child_sizes():
    """Reject a child chunk larger than its parent."""

    with pytest.raises(ValidationError):
        ParentChildChunkingConfig(
            parent_size=128,
            child_size=256,
            child_overlap=32,
        )


def test_unknown_configuration_field(raw_config):
    """Reject unknown configuration settings."""

    raw_config["crawler"]["unknown_setting"] = True

    with pytest.raises(ValidationError):
        AppConfig.model_validate(raw_config)


def test_missing_configuration_file(tmp_path):
    """Handle a missing configuration file."""

    missing_file = tmp_path / "missing.yaml"

    with pytest.raises(ConfigurationError):
        load_config(missing_file)


def test_invalid_yaml(tmp_path):
    """Handle malformed YAML content."""

    path = tmp_path / "config.yaml"

    path.write_text(
        "crawler: [invalid",
        encoding="utf-8",
    )

    with pytest.raises(ConfigurationError):
        load_config(path)


def test_load_from_nested_directory(monkeypatch):
    """Discover configuration from the notebooks directory."""

    monkeypatch.chdir(PROJECT_ROOT / "notebooks")

    config = load_config()

    assert config.paths.corpus.is_absolute()
