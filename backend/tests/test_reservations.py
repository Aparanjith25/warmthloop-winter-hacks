"""Automated tests for WarmthLoop reservation and item tracking endpoints."""

from concurrent.futures import ThreadPoolExecutor
import threading

from fastapi.testclient import TestClient
import pytest

from app.db.item_repository import get_item_repository
from app.db.reservation_repository import get_reservation_repository
from app.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_stores() -> None:
    """Ensure every test starts with clean in-memory repositories."""
    get_reservation_repository().clear()
    get_item_repository().clear()


def _create_item(item_type: str = "DONATION", name: str = "Winter Jacket") -> dict:
    response = client.post(
        "/items",
        json={
            "name": name,
            "description": "Warm and clean winter essential ready for pickup.",
            "category": "jacket",
            "type": item_type,
            "condition": "good",
            "owner_name": "Priya",
        },
    )
    assert response.status_code == 201
    return response.json()


def test_reserve_item_success_and_updates_item_status() -> None:
    item = _create_item(item_type="DONATION", name="Blue Puffer Jacket")

    response = client.post(
        f"/items/{item['item_id']}/reserve",
        json={"requester_name": "Aarav"},
    )

    assert response.status_code == 201
    reservation = response.json()
    assert reservation["reservation_id"]
    assert reservation["item_id"] == item["item_id"]
    assert reservation["item_name"] == "Blue Puffer Jacket"
    assert reservation["owner_name"] == "Priya"
    assert reservation["requester_name"] == "Aarav"
    assert reservation["item_type"] == "DONATION"
    assert reservation["status"] == "RESERVED"
    assert reservation["created_at"]
    assert reservation["collected_at"] is None
    assert reservation["completed_at"] is None

    updated_item = client.get(f"/items/{item['item_id']}").json()
    assert updated_item["status"] == "RESERVED"


def test_reserve_nonexistent_item_returns_404() -> None:
    response = client.post(
        "/items/does-not-exist/reserve",
        json={"requester_name": "Aarav"},
    )

    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_reserve_already_reserved_item_returns_409() -> None:
    item = _create_item()
    first = client.post(
        f"/items/{item['item_id']}/reserve",
        json={"requester_name": "Aarav"},
    )
    assert first.status_code == 201

    second = client.post(
        f"/items/{item['item_id']}/reserve",
        json={"requester_name": "Meera"},
    )
    assert second.status_code == 409
    assert "reserved" in second.json()["detail"].lower()


def test_reserve_validation_rejects_blank_requester() -> None:
    item = _create_item()
    response = client.post(
        f"/items/{item['item_id']}/reserve",
        json={"requester_name": "   "},
    )
    assert response.status_code == 422


def test_concurrent_reservations_allow_only_one_winner() -> None:
    """Two simultaneous requests for the same item must yield exactly one 201 and one 409."""
    item = _create_item(name="Thermal Parka")
    barrier = threading.Barrier(2)

    def attempt_reserve(requester: str) -> int:
        with TestClient(app) as local_client:
            barrier.wait()
            resp = local_client.post(
                f"/items/{item['item_id']}/reserve",
                json={"requester_name": requester},
            )
            return resp.status_code

    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = [
            executor.submit(attempt_reserve, "Student One"),
            executor.submit(attempt_reserve, "Student Two"),
        ]
        statuses = sorted(future.result() for future in futures)

    assert statuses == [201, 409]
    assert len(client.get("/reservations").json()) == 1
    assert client.get(f"/items/{item['item_id']}").json()["status"] == "RESERVED"


def test_delete_reserved_item_returns_409() -> None:
    item = _create_item()
    client.post(
        f"/items/{item['item_id']}/reserve",
        json={"requester_name": "Aarav"},
    )

    response = client.delete(f"/items/{item['item_id']}")
    assert response.status_code == 409


def test_list_and_filter_reservations() -> None:
    first_item = _create_item(item_type="DONATION", name="Blanket")
    second_item = _create_item(item_type="LENDING", name="Sweater")

    res_a = client.post(
        f"/items/{first_item['item_id']}/reserve",
        json={"requester_name": "Aarav Verma"},
    ).json()
    res_b = client.post(
        f"/items/{second_item['item_id']}/reserve",
        json={"requester_name": "Riya Singh"},
    ).json()

    client.post(f"/reservations/{res_b['reservation_id']}/collect")

    all_res = client.get("/reservations").json()
    assert len(all_res) == 2

    by_requester = client.get(
        "/reservations", params={"requester_name": "aarav"}
    ).json()
    assert len(by_requester) == 1
    assert by_requester[0]["reservation_id"] == res_a["reservation_id"]

    by_status = client.get("/reservations", params={"status": "COLLECTED"}).json()
    assert len(by_status) == 1
    assert by_status[0]["reservation_id"] == res_b["reservation_id"]


def test_get_reservation_by_id_and_404() -> None:
    item = _create_item()
    created = client.post(
        f"/items/{item['item_id']}/reserve",
        json={"requester_name": "Aarav"},
    ).json()

    found = client.get(f"/reservations/{created['reservation_id']}")
    assert found.status_code == 200
    assert found.json() == created

    missing = client.get("/reservations/unknown-id")
    assert missing.status_code == 404


def test_donation_collect_and_complete_lifecycle() -> None:
    item = _create_item(item_type="DONATION", name="Wool Gloves")
    reservation = client.post(
        f"/items/{item['item_id']}/reserve",
        json={"requester_name": "Neha"},
    ).json()
    res_id = reservation["reservation_id"]

    collected = client.post(f"/reservations/{res_id}/collect")
    assert collected.status_code == 200
    collected_data = collected.json()
    assert collected_data["status"] == "COLLECTED"
    assert collected_data["collected_at"] is not None

    completed = client.post(f"/reservations/{res_id}/complete")
    assert completed.status_code == 200
    completed_data = completed.json()
    assert completed_data["status"] == "COMPLETED"
    assert completed_data["completed_at"] is not None

    # Donated item stays unavailable (COMPLETED) after receipt confirmation.
    final_item = client.get(f"/items/{item['item_id']}").json()
    assert final_item["status"] == "COMPLETED"

    # Completed donation cannot be reserved again.
    retry = client.post(
        f"/items/{item['item_id']}/reserve",
        json={"requester_name": "Kabir"},
    )
    assert retry.status_code == 409


def test_lending_complete_requires_return_confirmation_and_restores_availability() -> None:
    item = _create_item(item_type="LENDING", name="Fleece Sweater")
    reservation = client.post(
        f"/items/{item['item_id']}/reserve",
        json={"requester_name": "Kabir"},
    ).json()
    res_id = reservation["reservation_id"]

    client.post(f"/reservations/{res_id}/collect")

    missing_confirm = client.post(f"/reservations/{res_id}/complete", json={})
    assert missing_confirm.status_code == 400
    assert "returned" in missing_confirm.json()["detail"].lower()

    false_confirm = client.post(
        f"/reservations/{res_id}/complete",
        json={"returned_confirmed": False},
    )
    assert false_confirm.status_code == 400

    completed = client.post(
        f"/reservations/{res_id}/complete",
        json={"returned_confirmed": True},
    )
    assert completed.status_code == 200
    assert completed.json()["status"] == "COMPLETED"
    assert completed.json()["completed_at"] is not None

    # Lent item returns to AVAILABLE so another student can borrow it.
    final_item = client.get(f"/items/{item['item_id']}").json()
    assert final_item["status"] == "AVAILABLE"


def test_invalid_state_transitions_rejected() -> None:
    item = _create_item(item_type="DONATION")
    reservation = client.post(
        f"/items/{item['item_id']}/reserve",
        json={"requester_name": "Aarav"},
    ).json()
    res_id = reservation["reservation_id"]

    # Cannot complete before collecting.
    assert client.post(f"/reservations/{res_id}/complete").status_code == 409

    # Collect once succeeds; collecting twice fails.
    assert client.post(f"/reservations/{res_id}/collect").status_code == 200
    assert client.post(f"/reservations/{res_id}/collect").status_code == 409

    # Cannot cancel after collecting.
    assert client.post(f"/reservations/{res_id}/cancel").status_code == 409

    # Complete succeeds; repeating complete, collect, or cancel fails.
    assert client.post(f"/reservations/{res_id}/complete").status_code == 200
    assert client.post(f"/reservations/{res_id}/complete").status_code == 409
    assert client.post(f"/reservations/{res_id}/collect").status_code == 409
    assert client.post(f"/reservations/{res_id}/cancel").status_code == 409


def test_cancel_reservation_restores_item_availability() -> None:
    item = _create_item(item_type="LENDING", name="Warm Blanket")
    reservation = client.post(
        f"/items/{item['item_id']}/reserve",
        json={"requester_name": "Neha"},
    ).json()
    res_id = reservation["reservation_id"]

    cancelled = client.post(f"/reservations/{res_id}/cancel")
    assert cancelled.status_code == 200
    assert cancelled.json()["status"] == "CANCELLED"

    # Item is AVAILABLE again and can be reserved by someone else.
    assert client.get(f"/items/{item['item_id']}").json()["status"] == "AVAILABLE"
    assert client.post(f"/reservations/{res_id}/cancel").status_code == 409
    assert client.post(f"/reservations/{res_id}/collect").status_code == 409

    new_res = client.post(
        f"/items/{item['item_id']}/reserve",
        json={"requester_name": "Rohan"},
    )
    assert new_res.status_code == 201
