"""Domain errors for item and reservation operations.

Keeping these separate from HTTPException lets services and repositories stay
independent of FastAPI while routes map each error to the right HTTP status.
"""


class ItemNotFoundError(Exception):
    """Raised when a requested winter item does not exist."""

    def __init__(self, item_id: str) -> None:
        self.item_id = item_id
        super().__init__(f"Item '{item_id}' was not found.")


class ItemUnavailableError(Exception):
    """Raised when an item cannot be reserved or deleted due to its current status."""

    def __init__(self, message: str) -> None:
        super().__init__(message)


class ReservationNotFoundError(Exception):
    """Raised when a requested reservation does not exist."""

    def __init__(self, reservation_id: str) -> None:
        self.reservation_id = reservation_id
        super().__init__(f"Reservation '{reservation_id}' was not found.")


class InvalidReservationStateError(Exception):
    """Raised when an action violates the reservation lifecycle state machine."""

    def __init__(self, message: str) -> None:
        super().__init__(message)


class ReturnConfirmationRequiredError(Exception):
    """Raised when trying to complete a LENDING reservation without return confirmation."""

    def __init__(self) -> None:
        super().__init__(
            "Lending reservations can only be completed after confirming the item has been returned."
        )
