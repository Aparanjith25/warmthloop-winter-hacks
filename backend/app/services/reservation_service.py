"""Business logic for WarmthLoop reservation lifecycle and tracking."""

from datetime import datetime, timezone
from typing import Optional
from uuid import uuid4

from app.db.reservation_repository import ReservationRepository
from app.models.item import ItemResponse, ItemStatus, ItemType
from app.models.reservation import (
    ReservationCompleteRequest,
    ReservationCreate,
    ReservationResponse,
    ReservationStatus,
)
from app.services.errors import (
    InvalidReservationStateError,
    ReservationNotFoundError,
    ReturnConfirmationRequiredError,
)


class ReservationService:
    """Enforces reservation lifecycle rules and delegates atomic storage calls."""

    def __init__(self, repository: ReservationRepository) -> None:
        self._repository = repository

    def reserve_item(
        self,
        item_id: str,
        payload: ReservationCreate,
    ) -> ReservationResponse:
        """Atomically reserve an AVAILABLE item and snapshot its listing metadata."""

        def build_reservation(item: ItemResponse) -> ReservationResponse:
            return ReservationResponse(
                reservation_id=str(uuid4()),
                item_id=item.item_id,
                item_name=item.name,
                owner_name=item.owner_name,
                requester_name=payload.requester_name,
                item_type=item.type,
                status=ReservationStatus.RESERVED,
                created_at=datetime.now(timezone.utc),
                collected_at=None,
                completed_at=None,
            )

        return self._repository.reserve_item_atomically(item_id, build_reservation)

    def list_reservations(
        self,
        *,
        requester_name: Optional[str] = None,
        status: Optional[ReservationStatus] = None,
    ) -> list[ReservationResponse]:
        """Return reservations optionally filtered by requester name and status."""
        reservations = self._repository.list_reservations()

        if status is not None:
            reservations = [res for res in reservations if res.status == status]

        if requester_name and requester_name.strip():
            query = requester_name.strip().lower()
            reservations = [
                res for res in reservations if query in res.requester_name.lower()
            ]

        return reservations

    def get_reservation(self, reservation_id: str) -> ReservationResponse:
        """Return a single reservation by ID or raise ReservationNotFoundError."""
        reservation = self._repository.get_by_id(reservation_id)
        if reservation is None:
            raise ReservationNotFoundError(reservation_id)
        return reservation

    def collect_reservation(self, reservation_id: str) -> ReservationResponse:
        """Transition a RESERVED reservation to COLLECTED."""

        def transition(
            current: ReservationResponse,
        ) -> tuple[ReservationResponse, Optional[ItemStatus]]:
            if current.status != ReservationStatus.RESERVED:
                raise InvalidReservationStateError(
                    f"Cannot mark reservation as collected while status is {current.status.value}."
                )
            updated = current.model_copy(
                update={
                    "status": ReservationStatus.COLLECTED,
                    "collected_at": datetime.now(timezone.utc),
                }
            )
            return updated, None

        return self._repository.transition_reservation_atomically(reservation_id, transition)

    def complete_reservation(
        self,
        reservation_id: str,
        payload: ReservationCompleteRequest,
    ) -> ReservationResponse:
        """Transition a COLLECTED reservation to COMPLETED.

        - DONATION: completes after collection and marks item COMPLETED.
        - LENDING: requires ``returned_confirmed=True`` and restores item to AVAILABLE.
        """

        def transition(
            current: ReservationResponse,
        ) -> tuple[ReservationResponse, Optional[ItemStatus]]:
            if current.status != ReservationStatus.COLLECTED:
                raise InvalidReservationStateError(
                    f"Cannot complete reservation while status is {current.status.value}. "
                    "It must be COLLECTED first."
                )

            if current.item_type == ItemType.LENDING and not payload.returned_confirmed:
                raise ReturnConfirmationRequiredError()

            next_item_status = (
                ItemStatus.AVAILABLE
                if current.item_type == ItemType.LENDING
                else ItemStatus.COMPLETED
            )

            updated = current.model_copy(
                update={
                    "status": ReservationStatus.COMPLETED,
                    "completed_at": datetime.now(timezone.utc),
                }
            )
            return updated, next_item_status

        return self._repository.transition_reservation_atomically(reservation_id, transition)

    def cancel_reservation(self, reservation_id: str) -> ReservationResponse:
        """Cancel a RESERVED reservation and restore its item to AVAILABLE."""

        def transition(
            current: ReservationResponse,
        ) -> tuple[ReservationResponse, Optional[ItemStatus]]:
            if current.status == ReservationStatus.COMPLETED:
                raise InvalidReservationStateError(
                    "Completed reservations cannot be cancelled."
                )
            if current.status != ReservationStatus.RESERVED:
                raise InvalidReservationStateError(
                    f"Cannot cancel reservation while status is {current.status.value}."
                )

            updated = current.model_copy(
                update={"status": ReservationStatus.CANCELLED}
            )
            return updated, ItemStatus.AVAILABLE

        return self._repository.transition_reservation_atomically(reservation_id, transition)
