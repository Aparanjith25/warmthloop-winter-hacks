"""Reservation repository interface and thread-safe in-memory implementation.

Atomic methods on this contract are intentionally shaped to mirror DynamoDB's
``TransactWriteItems`` + ``ConditionExpression`` model:

- ``reserve_item_atomically`` corresponds to a DynamoDB transaction that:
    1. Updates the item ONLY IF ``#status = :available``.
    2. Inserts the new reservation record ONLY IF ``attribute_not_exists(reservation_id)``.
  If another Lambda instance reserves the item first, DynamoDB rejects the
  conditional write and the repository raises ``ItemUnavailableError``.

- ``transition_reservation_atomically`` corresponds to updating a reservation
  status (with a condition on the expected current status) and optionally
  updating the linked item's status in the same transaction.

Locally, ``threading.RLock`` provides atomic execution across threads inside
one Python process only — it is NOT a distributed lock.
"""

import threading
from typing import Callable, Optional, Protocol

from app.db.item_repository import InMemoryItemRepository, get_item_repository, get_store_lock
from app.models.item import ItemResponse, ItemStatus
from app.models.reservation import ReservationResponse
from app.services.errors import (
    ItemNotFoundError,
    ItemUnavailableError,
    ReservationNotFoundError,
)


class ReservationRepository(Protocol):
    """Storage contract for WarmthLoop reservations."""

    def list_reservations(self) -> list[ReservationResponse]:
        """Return all stored reservations."""

    def get_by_id(self, reservation_id: str) -> Optional[ReservationResponse]:
        """Return a reservation by ID, or None if missing."""

    def reserve_item_atomically(
        self,
        item_id: str,
        reservation_factory: Callable[[ItemResponse], ReservationResponse],
    ) -> ReservationResponse:
        """Atomically verify an item is AVAILABLE, mark it RESERVED, and save a reservation."""

    def transition_reservation_atomically(
        self,
        reservation_id: str,
        transition_fn: Callable[
            [ReservationResponse],
            tuple[ReservationResponse, Optional[ItemStatus]],
        ],
    ) -> ReservationResponse:
        """Atomically validate/update a reservation and optionally update its item's status."""


class InMemoryReservationRepository:
    """Thread-safe in-memory reservation store for local development and testing."""

    def __init__(
        self,
        item_repository: InMemoryItemRepository,
        lock: threading.RLock,
    ) -> None:
        self._reservations: dict[str, ReservationResponse] = {}
        self._item_repository = item_repository
        self._lock = lock

    def list_reservations(self) -> list[ReservationResponse]:
        with self._lock:
            return [
                reservation.model_copy(deep=True)
                for reservation in sorted(
                    self._reservations.values(),
                    key=lambda entry: entry.created_at,
                    reverse=True,
                )
            ]

    def get_by_id(self, reservation_id: str) -> Optional[ReservationResponse]:
        with self._lock:
            reservation = self._reservations.get(reservation_id)
            return reservation.model_copy(deep=True) if reservation is not None else None

    def reserve_item_atomically(
        self,
        item_id: str,
        reservation_factory: Callable[[ItemResponse], ReservationResponse],
    ) -> ReservationResponse:
        with self._lock:
            item = self._item_repository.get_by_id(item_id)
            if item is None:
                raise ItemNotFoundError(item_id)

            if item.status != ItemStatus.AVAILABLE:
                raise ItemUnavailableError(
                    f"Item '{item.name}' is currently {item.status.value} and cannot be reserved."
                )

            reservation = reservation_factory(item)
            self._item_repository.update_status(item_id, ItemStatus.RESERVED)
            self._reservations[reservation.reservation_id] = reservation.model_copy(deep=True)
            return reservation.model_copy(deep=True)

    def transition_reservation_atomically(
        self,
        reservation_id: str,
        transition_fn: Callable[
            [ReservationResponse],
            tuple[ReservationResponse, Optional[ItemStatus]],
        ],
    ) -> ReservationResponse:
        with self._lock:
            current = self._reservations.get(reservation_id)
            if current is None:
                raise ReservationNotFoundError(reservation_id)

            updated, next_item_status = transition_fn(current.model_copy(deep=True))

            if next_item_status is not None:
                # If the item was somehow removed, keep reservation update safe only if present.
                if self._item_repository.get_by_id(current.item_id) is not None:
                    self._item_repository.update_status(current.item_id, next_item_status)

            self._reservations[reservation_id] = updated.model_copy(deep=True)
            return updated.model_copy(deep=True)

    def clear(self) -> None:
        """Remove all reservations (used to isolate automated tests)."""
        with self._lock:
            self._reservations.clear()


_reservation_repository = InMemoryReservationRepository(
    item_repository=get_item_repository(),
    lock=get_store_lock(),
)


def get_reservation_repository() -> InMemoryReservationRepository:
    """Return the active reservation repository instance."""
    return _reservation_repository
