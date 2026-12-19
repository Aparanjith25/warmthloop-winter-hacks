"""Item repository interface and thread-safe in-memory implementation.

Using a clean repository contract keeps the service layer unaware of where items
are stored. In the AWS phase, we can add a ``DynamoDBItemRepository`` that
implements the same ``ItemRepository`` methods and swap it in
``get_item_repository()`` without rewriting routes or business logic.

Note on concurrency: ``threading.RLock`` only coordinates threads inside a
single Python process. It does NOT protect across multiple servers or AWS Lambda
instances — that requires DynamoDB atomic conditional writes in the cloud phase.
"""

import threading
from typing import Optional, Protocol

from app.models.item import ItemResponse, ItemStatus
from app.services.errors import ItemNotFoundError, ItemUnavailableError

# Shared process-local lock coordinating atomic updates across the in-memory
# item and reservation repositories during local development and testing.
_STORE_LOCK = threading.RLock()


class ItemRepository(Protocol):
    """Storage contract for winter essential items."""

    def list_items(self) -> list[ItemResponse]:
        """Return all stored items."""

    def get_by_id(self, item_id: str) -> Optional[ItemResponse]:
        """Return the item matching item_id, or None if not found."""

    def create(self, item: ItemResponse) -> ItemResponse:
        """Persist a new item and return it."""

    def delete(self, item_id: str) -> bool:
        """Delete an item by ID if it is not actively reserved.

        Implementations should enforce that an actively reserved item cannot be
        deleted (using a conditional delete in DynamoDB later).
        """

    def update_status(self, item_id: str, status: ItemStatus) -> ItemResponse:
        """Update an item's availability status and return the updated item."""


class InMemoryItemRepository:
    """Thread-safe in-memory store for local development and testing."""

    def __init__(self, lock: threading.RLock) -> None:
        self._items: dict[str, ItemResponse] = {}
        self._lock = lock

    @property
    def lock(self) -> threading.RLock:
        return self._lock

    def list_items(self) -> list[ItemResponse]:
        with self._lock:
            return [
                item.model_copy(deep=True)
                for item in sorted(
                    self._items.values(),
                    key=lambda entry: entry.created_at,
                    reverse=True,
                )
            ]

    def get_by_id(self, item_id: str) -> Optional[ItemResponse]:
        with self._lock:
            item = self._items.get(item_id)
            return item.model_copy(deep=True) if item is not None else None

    def create(self, item: ItemResponse) -> ItemResponse:
        with self._lock:
            stored = item.model_copy(deep=True)
            self._items[stored.item_id] = stored
            return stored.model_copy(deep=True)

    def delete(self, item_id: str) -> bool:
        with self._lock:
            item = self._items.get(item_id)
            if item is None:
                return False
            if item.status == ItemStatus.RESERVED:
                raise ItemUnavailableError(
                    "Cannot delete an item while it has an active reservation."
                )
            del self._items[item_id]
            return True

    def update_status(self, item_id: str, status: ItemStatus) -> ItemResponse:
        with self._lock:
            item = self._items.get(item_id)
            if item is None:
                raise ItemNotFoundError(item_id)
            updated = item.model_copy(update={"status": status})
            self._items[item_id] = updated
            return updated.model_copy(deep=True)

    def clear(self) -> None:
        """Remove all items (used to isolate automated tests)."""
        with self._lock:
            self._items.clear()


_item_repository = InMemoryItemRepository(lock=_STORE_LOCK)


def get_store_lock() -> threading.RLock:
    """Return the shared process-local lock for atomic in-memory operations."""
    return _STORE_LOCK


def get_item_repository() -> InMemoryItemRepository:
    """Return the active item repository instance."""
    return _item_repository
