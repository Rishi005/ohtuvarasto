import pytest

from app import create_app
from warehouse_store import WarehouseStore


@pytest.fixture
def client():
    app = create_app(store=WarehouseStore())
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def create_warehouse(client, name, capacity):
    return client.post(
        "/warehouses",
        data={"name": name, "capacity": capacity},
        follow_redirects=True,
    )


def test_index_shows_empty_state(client):
    response = client.get("/")

    assert response.status_code == 200
    assert b"No warehouses yet" in response.data


def test_created_warehouse_is_listed(client):
    response = create_warehouse(client, "Main", "10")

    assert response.status_code == 200
    assert b"Main" in response.data
    assert b"0 / 10" in response.data
    assert b"Free space: 10" in response.data


def test_several_warehouses_are_listed(client):
    create_warehouse(client, "Main", "10")
    response = create_warehouse(client, "Backup", "5.5")

    assert b"Main" in response.data
    assert b"Backup" in response.data
    assert b"5.5" in response.data


def test_add_and_take_items_update_the_listing(client):
    create_warehouse(client, "Main", "10")
    client.post(
        "/warehouses/1/add",
        data={"amount": "3"},
        follow_redirects=True,
    )
    response = client.post(
        "/warehouses/1/take",
        data={"amount": "1.5"},
        follow_redirects=True,
    )

    assert b"1.5 / 10" in response.data
    assert b"Free space: 8.5" in response.data


def test_invalid_warehouse_shows_error(client):
    response = create_warehouse(client, "", "10")

    assert b"Name is required." in response.data
    assert b"No warehouses yet" in response.data


def test_invalid_amount_shows_error_without_changing_stock(client):
    create_warehouse(client, "Main", "10")

    response = client.post(
        "/warehouses/1/add",
        data={"amount": "-2"},
        follow_redirects=True,
    )

    assert b"Amount must be a positive number." in response.data
    assert b"0 / 10" in response.data


def test_unknown_warehouse_returns_not_found(client):
    response = client.post(
        "/warehouses/999/add",
        data={"amount": "1"},
    )

    assert response.status_code == 404
