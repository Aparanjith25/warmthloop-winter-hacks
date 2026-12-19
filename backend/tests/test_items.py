"""Automated tests for the /items endpoints."""

from fastapi.testclient import TestClient
import pytest

from app.db.item_repository import get_item_repository
from app.db.reservation_repository import get_reservation_repository
from app.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_item_store() -> None:
    """Ensure every test starts with empty in-memory repositories."""
    get_reservation_repository().clear()
    get_item_repository().clear()


def _sample_item_payload(**overrides: str) -> dict[str, str]:
    payload = {
        "name": "Puffer Jacket (Size L)",
        "description": "Warm navy winter jacket, freshly washed.",
        "category": "jacket",
        "type": "DONATION",
        "condition": "good",
        "owner_name": "Aarav",
    }
    payload.update(overrides)
    return payload


def test_list_items_empty() -> None:
    response = client.get("/items")

    assert response.status_code == 200
    assert response.json() == []


def test_create_item_and_defaults() -> None:
    payload = _sample_item_payload()
    response = client.post("/items", json=payload)

    assert response.status_code == 201
    created = response.json()
    assert created["item_id"]
    assert created["name"] == payload["name"]
    assert created["description"] == payload["description"]
    assert created["category"] == "jacket"
    assert created["type"] == "DONATION"
    assert created["condition"] == "good"
    assert created["owner_name"] == "Aarav"
    assert created["status"] == "AVAILABLE"
    assert created["created_at"]


def test_create_items_generate_unique_ids() -> None:
    first = client.post("/items", json=_sample_item_payload(name="Blue Jacket")).json()
    second = client.post("/items", json=_sample_item_payload(name="Black Jacket")).json()

    assert first["item_id"] != second["item_id"]


def test_get_item_by_id_success() -> None:
    created = client.post("/items", json=_sample_item_payload()).json()

    response = client.get(f"/items/{created['item_id']}")

    assert response.status_code == 200
    assert response.json() == created


def test_get_item_by_id_not_found() -> None:
    response = client.get("/items/non-existent-id")

    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_list_items_with_search_and_filters() -> None:
    client.post(
        "/items",
        json=_sample_item_payload(name="Heavy Fleece Blanket", category="blanket", type="LENDING"),
    )
    client.post(
        "/items",
        json=_sample_item_payload(name="Wool Gloves", category="gloves", type="DONATION"),
    )
    client.post(
        "/items",
        json=_sample_item_payload(name="Hooded Down Jacket", category="jacket", type="LENDING"),
    )

    by_category = client.get("/items", params={"category": "blanket"}).json()
    assert len(by_category) == 1
    assert by_category[0]["name"] == "Heavy Fleece Blanket"

    by_type = client.get("/items", params={"type": "LENDING"}).json()
    assert len(by_type) == 2

    by_search = client.get("/items", params={"search": "wool"}).json()
    assert len(by_search) == 1
    assert by_search[0]["category"] == "gloves"

    combined = client.get(
        "/items", params={"category": "jacket", "type": "LENDING", "search": "down"}
    ).json()
    assert len(combined) == 1
    assert combined[0]["name"] == "Hooded Down Jacket"


def test_delete_item_success_and_repeat_returns_404() -> None:
    created = client.post("/items", json=_sample_item_payload()).json()
    item_id = created["item_id"]

    delete_response = client.delete(f"/items/{item_id}")
    assert delete_response.status_code == 204
    assert client.get(f"/items/{item_id}").status_code == 404
    assert client.delete(f"/items/{item_id}").status_code == 404


@pytest.mark.parametrize(
    "bad_overrides",
    [
        {"category": "scarf"},
        {"type": "SALE"},
        {"condition": "broken"},
        {"name": "   "},
        {"description": "hi"},
        {"owner_name": ""},
    ],
)
def test_create_item_validation_errors(bad_overrides: dict[str, str]) -> None:
    payload = _sample_item_payload(**bad_overrides)

    response = client.post("/items", json=payload)

    assert response.status_code == 422


def test_create_item_missing_required_field() -> None:
    payload = _sample_item_payload()
    del payload["owner_name"]

    response = client.post("/items", json=payload)

    assert response.status_code == 422
