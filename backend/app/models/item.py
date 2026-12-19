"""Pydantic models and enums for WarmthLoop winter essentials."""

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class ItemCategory(str, Enum):
    """Allowed categories for winter essential listings."""

    JACKET = "jacket"
    BLANKET = "blanket"
    SWEATER = "sweater"
    GLOVES = "gloves"
    OTHER = "other"


class ItemType(str, Enum):
    """Whether an item is permanently given away or temporarily lent."""

    DONATION = "DONATION"
    LENDING = "LENDING"


class ItemCondition(str, Enum):
    """Physical condition of a listed item."""

    NEW = "new"
    GOOD = "good"
    USABLE = "usable"


class ItemStatus(str, Enum):
    """Availability state of a listed item."""

    AVAILABLE = "AVAILABLE"
    RESERVED = "RESERVED"
    COMPLETED = "COMPLETED"


class ItemCreate(BaseModel):
    """Request body accepted by POST /items."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(..., min_length=2, max_length=100, description="Short item title.")
    description: str = Field(
        ...,
        min_length=5,
        max_length=500,
        description="Details such as size, warmth, or pickup note.",
    )
    category: ItemCategory
    type: ItemType
    condition: ItemCondition
    owner_name: str = Field(
        ..., min_length=2, max_length=80, description="Name of the student sharing the item."
    )


class ItemResponse(BaseModel):
    """Response body representing a stored winter essential item."""

    item_id: str
    name: str
    description: str
    category: ItemCategory
    type: ItemType
    condition: ItemCondition
    owner_name: str
    status: ItemStatus
    created_at: datetime
