"""Pydantic models and enums for WarmthLoop reservations."""

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from app.models.item import ItemType


class ReservationStatus(str, Enum):
    """Lifecycle states for an item reservation."""

    RESERVED = "RESERVED"
    COLLECTED = "COLLECTED"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


class ReservationCreate(BaseModel):
    """Request body accepted by POST /items/{item_id}/reserve."""

    model_config = ConfigDict(str_strip_whitespace=True)

    requester_name: str = Field(
        ...,
        min_length=2,
        max_length=80,
        description="Name of the student requesting the item.",
    )


class ReservationCompleteRequest(BaseModel):
    """Optional request body accepted by POST /reservations/{reservation_id}/complete.

    For LENDING items, ``returned_confirmed`` must be true to confirm the item
    has been physically returned before marking the reservation completed.
    """

    returned_confirmed: bool = Field(
        default=False,
        description="Required to be true when completing a LENDING reservation.",
    )


class ReservationResponse(BaseModel):
    """Response body representing a tracked reservation."""

    reservation_id: str
    item_id: str
    item_name: str
    owner_name: str
    requester_name: str
    item_type: ItemType
    status: ReservationStatus
    created_at: datetime
    collected_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
