"""Business logic for managing WarmthLoop winter essential items."""

from datetime import datetime, timezone
from typing import Optional
from uuid import uuid4

from app.db.item_repository import ItemRepository
from app.models.item import (
    ItemCategory,
    ItemCreate,
    ItemResponse,
    ItemStatus,
    ItemType,
)
from app.services.errors import ItemNotFoundError


class ItemService:
    """Coordinates item rules and delegates persistence to a repository."""

    def __init__(self, repository: ItemRepository) -> None:
        self._repository = repository

    def list_items(
        self,
        *,
        search: Optional[str] = None,
        category: Optional[ItemCategory] = None,
        item_type: Optional[ItemType] = None,
        status: Optional[ItemStatus] = None,
    ) -> list[ItemResponse]:
        """Return stored items optionally filtered by name, category, type, and status."""
        items = self._repository.list_items()

        if category is not None:
            items = [item for item in items if item.category == category]

        if item_type is not None:
            items = [item for item in items if item.type == item_type]

        if status is not None:
            items = [item for item in items if item.status == status]

        if search and search.strip():
            query = search.strip().lower()
            items = [item for item in items if query in item.name.lower()]

        return items

    def get_item(self, item_id: str) -> ItemResponse:
        """Retrieve a single item by ID or raise ItemNotFoundError."""
        item = self._repository.get_by_id(item_id)
        if item is None:
            raise ItemNotFoundError(item_id)
        return item

    def create_item(self, payload: ItemCreate) -> ItemResponse:
        """Create a new AVAILABLE item with a generated ID and UTC timestamp."""
        new_item = ItemResponse(
            item_id=str(uuid4()),
            name=payload.name,
            description=payload.description,
            category=payload.category,
            type=payload.type,
            condition=payload.condition,
            owner_name=payload.owner_name,
            status=ItemStatus.AVAILABLE,
            created_at=datetime.now(timezone.utc),
        )
        return self._repository.create(new_item)

    def delete_item(self, item_id: str) -> None:
        """Delete an item by ID or raise ItemNotFoundError."""
        deleted = self._repository.delete(item_id)
        if not deleted:
            raise ItemNotFoundError(item_id)


__all__ = ["ItemNotFoundError", "ItemService"]
