"""API routes for tracking and updating WarmthLoop reservations."""

from typing import Optional

from fastapi import APIRouter, Body, Depends, HTTPException, Query, status

from app.db.reservation_repository import (
    ReservationRepository,
    get_reservation_repository,
)
from app.models.reservation import (
    ReservationCompleteRequest,
    ReservationResponse,
    ReservationStatus,
)
from app.services.errors import (
    InvalidReservationStateError,
    ReservationNotFoundError,
    ReturnConfirmationRequiredError,
)
from app.services.reservation_service import ReservationService

router = APIRouter(prefix="/reservations", tags=["Reservations"])


def get_reservation_service(
    repository: ReservationRepository = Depends(get_reservation_repository),
) -> ReservationService:
    """Dependency provider that wires the active repository into ReservationService."""
    return ReservationService(repository)


@router.get("", response_model=list[ReservationResponse], summary="List reservations")
def list_reservations(
    requester_name: Optional[str] = Query(
        default=None,
        description="Case-insensitive filter by requester name.",
    ),
    reservation_status: Optional[ReservationStatus] = Query(
        default=None,
        alias="status",
        description="Filter by reservation status.",
    ),
    service: ReservationService = Depends(get_reservation_service),
) -> list[ReservationResponse]:
    """Retrieve all reservations with optional requester name and status filters."""
    return service.list_reservations(
        requester_name=requester_name,
        status=reservation_status,
    )


@router.get(
    "/{reservation_id}",
    response_model=ReservationResponse,
    summary="Get one reservation",
)
def get_reservation(
    reservation_id: str,
    service: ReservationService = Depends(get_reservation_service),
) -> ReservationResponse:
    """Retrieve a single reservation by its unique ID."""
    try:
        return service.get_reservation(reservation_id)
    except ReservationNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


@router.post(
    "/{reservation_id}/collect",
    response_model=ReservationResponse,
    summary="Mark a reservation as collected",
)
def collect_reservation(
    reservation_id: str,
    service: ReservationService = Depends(get_reservation_service),
) -> ReservationResponse:
    """Mark a RESERVED item as collected and record collected_at."""
    try:
        return service.collect_reservation(reservation_id)
    except ReservationNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except InvalidReservationStateError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc


@router.post(
    "/{reservation_id}/complete",
    response_model=ReservationResponse,
    summary="Complete a collected reservation",
)
def complete_reservation(
    reservation_id: str,
    payload: Optional[ReservationCompleteRequest] = Body(default=None),
    service: ReservationService = Depends(get_reservation_service),
) -> ReservationResponse:
    """Complete a collected reservation (requires returned_confirmed=true for LENDING)."""
    effective_payload = payload or ReservationCompleteRequest()
    try:
        return service.complete_reservation(reservation_id, effective_payload)
    except ReservationNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except ReturnConfirmationRequiredError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    except InvalidReservationStateError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc


@router.post(
    "/{reservation_id}/cancel",
    response_model=ReservationResponse,
    summary="Cancel a reservation",
)
def cancel_reservation(
    reservation_id: str,
    service: ReservationService = Depends(get_reservation_service),
) -> ReservationResponse:
    """Cancel an eligible RESERVED reservation and restore item availability."""
    try:
        return service.cancel_reservation(reservation_id)
    except ReservationNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except InvalidReservationStateError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc
