from decimal import Decimal
from enum import StrEnum

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
    NonNegativeInt,
)


class PropertyType(StrEnum):
    """Supported real estate property types."""

    LAND = "land"
    HOUSE = "house"
    APARTMENT = "apartment"


class PriceBasis(StrEnum):
    """Basis on which a property price is quoted."""

    TOTAL = "total"
    PER_PERCH = "per_perch"
    PER_UNIT = "per_unit"


class PropertyMetadata(BaseModel):
    """Structured metadata extracted from a property page."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    property_id: str = Field(min_length=1)
    property_type: PropertyType
    title: str = Field(min_length=1)

    address: str | None = None

    price: Decimal | None = Field(
        default=None,
        gt=0,
        allow_inf_nan=False,
    )

    currency: str | None = None
    price_basis: PriceBasis | None = None
    price_is_starting_from: bool | None = None

    bedrooms: list[NonNegativeInt] | None = Field(
        default=None,
        min_length=1,
    )

    bathrooms: list[NonNegativeInt] | None = Field(
        default=None,
        min_length=1,
    )

    sqft: float | None = Field(
        default=None,
        gt=0,
        allow_inf_nan=False,
    )

    land_perches: float | None = Field(
        default=None,
        gt=0,
        allow_inf_nan=False,
    )

    amenities: list[str] | None = None
    agent: str | None = None


class PropertyDocument(BaseModel):
    """Source-grounded property document for RAG ingestion."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    metadata: PropertyMetadata

    source_url: HttpUrl

    crawled_at: AwareDatetime

    content: str = Field(min_length=1)
