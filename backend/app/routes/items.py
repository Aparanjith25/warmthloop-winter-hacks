"""API routes for winter essential item management and item reservation."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from app.db.item_repository import ItemRepository, get_item_repository
from app.db.reservation_repository import (
    ReservationRepository,
    get_reservation_repository,
)
from app.models.item import ItemCategory, ItemCreate, ItemResponse, ItemStatus, ItemType
from app.models.reservation import ReservationCreate, ReservationResponse
from app.services.errors import ItemNotFoundError, ItemUnavailableError
from app.services.item_service import ItemService
from app.services.reservation_service import ReservationService

router = APIRouter(prefix="/items", tags=["Items"])


def get_item_service(
    repository: ItemRepository = Depends(get_item_repository),
) -> ItemService:
    """Dependency provider that wires the active repository into ItemService."""
    return ItemService(repository)


def get_reservation_service(
    repository: ReservationRepository = Depends(get_reservation_repository),
) -> ReservationService:
    """Dependency provider that wires the active repository into ReservationService."""
    return ReservationService(repository)


@router.get("", response_model=list[ItemResponse], summary="List winter items")
def list_items(
    search: Optional[str] = Query(default=None, description="Case-insensitive item name search."),
    category: Optional[ItemCategory] = Query(default=None, description="Filter by category."),
    item_type: Optional[ItemType] = Query(
        default=None,
        alias="type",
        description="Filter by listing type (DONATION or LENDING).",
    ),
    item_status: Optional[ItemStatus] = Query(
        default=None,
        alias="status",
        description="Filter by item status (AVAILABLE, RESERVED, or COMPLETED).",
    ),
    service: ItemService = Depends(get_item_service),
) -> list[ItemResponse]:
    """Retrieve all items, optionally filtered by name, category, type, and status."""
    return service.list_items(
        search=search,
        category=category,
        item_type=item_type,
        status=item_status,
    )


@router.get("/{item_id}", response_model=ItemResponse, summary="Get one winter item")
def get_item(
    item_id: str,
    service: ItemService = Depends(get_item_service),
) -> ItemResponse:
    """Retrieve a single winter item by its unique ID."""
    try:
        return service.get_item(item_id)
    except ItemNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


@router.post(
    "",
    response_model=ItemResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new winter item listing",
)
def create_item(
    payload: ItemCreate,
    service: ItemService = Depends(get_item_service),
) -> ItemResponse:
    """Validate and save a new winter essential listing."""
    return service.create_item(payload)


@router.post(
    "/{item_id}/reserve",
    response_model=ReservationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Reserve an available winter item",
)
def reserve_item(
    item_id: str,
    payload: ReservationCreate,
    service: ReservationService = Depends(get_reservation_service),
) -> ReservationResponse:
    """Atomically reserve an AVAILABLE item for the requester."""
    try:
        return service.reserve_item(item_id, payload)
    except ItemNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except ItemUnavailableError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc


@router.delete(
    "/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a winter item listing",
)
def delete_item(
    item_id: str,
    service: ItemService = Depends(get_item_service),
) -> Response:
    """Delete an existing winter item listing by ID."""
    try:
        service.delete_item(item_id)
    except ItemNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except ItemUnavailableError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)
