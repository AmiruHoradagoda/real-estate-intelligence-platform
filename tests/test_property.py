from datetime import UTC, datetime
from decimal import Decimal

import pytest
from pydantic import ValidationError

from real_estate_intelligence_platform.schemas.property import (
    PropertyDocument,
    PropertyMetadata,
    PropertyType,
)


@pytest.fixture
def metadata():
    """Provide sample property metadata."""

    return {
        "property_id": "land:sample",
        "property_type": "land",
        "title": "Sample Land",
        "price": Decimal(5000000),
    }


def test_valid_property(metadata):
    """Accept valid property metadata."""

    property_data = PropertyMetadata(**metadata)

    assert property_data.property_type == PropertyType.LAND


def test_missing_optional_fields(metadata):
    """Preserve missing information as None."""

    property_data = PropertyMetadata(**metadata)

    assert property_data.bedrooms is None
    assert property_data.bathrooms is None
    assert property_data.agent is None


def test_negative_price(metadata):
    """Reject negative monetary values."""

    metadata["price"] = -100

    with pytest.raises(ValidationError):
        PropertyMetadata(**metadata)


def test_invalid_property_type(metadata):
    """Reject unsupported property types."""

    metadata["property_type"] = "vehicle"

    with pytest.raises(ValidationError):
        PropertyMetadata(**metadata)


def test_empty_title(metadata):
    """Reject empty property titles."""

    metadata["title"] = " "

    with pytest.raises(ValidationError):
        PropertyMetadata(**metadata)


def test_invalid_bedroom_count(metadata):
    """Reject negative bedroom counts."""

    metadata["bedrooms"] = [-2]

    with pytest.raises(ValidationError):
        PropertyMetadata(**metadata)


def test_document_serialization(metadata):
    """Verify JSON serialization and deserialization."""

    document = PropertyDocument(
        metadata=PropertyMetadata(**metadata),
        source_url="https://example.com/property",
        crawled_at=datetime.now(UTC),
        content="Sample property description",
    )

    json_data = document.model_dump_json()

    restored = PropertyDocument.model_validate_json(json_data)

    assert restored == document
