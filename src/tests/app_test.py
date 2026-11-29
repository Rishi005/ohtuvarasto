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


def change_item(client, warehouse_id, action, item_name, amount):
    return client.post(
        f"/warehouses/{warehouse_id}/{action}",
        data={"item_name": item_name, "amount": amount},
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
    assert b"This warehouse is empty." in response.data


def test_several_warehouses_are_listed(client):
    create_warehouse(client, "Main", "10")
    response = create_warehouse(client, "Backup", "5.5")

    assert b"Main" in response.data
    assert b"Backup" in response.data
    assert b"5.5" in response.data


def test_named_items_are_listed(client):
    create_warehouse(client, "Main", "10")

    response = change_item(client, 1, "add", "Apples", "3")

    assert b"Apples" in response.data
    assert b"3 / 10" in response.data
    assert b"Free space: 7" in response.data


def test_several_named_items_are_listed(client):
    create_warehouse(client, "Main", "10")
    change_item(client, 1, "add", "Apples", "3")

    response = change_item(client, 1, "add", "Oranges", "2")

    assert b"Apples" in response.data
    assert b"Oranges" in response.data
    assert b"5 / 10" in response.data


def test_add_and_take_named_items_update_the_listing(client):
    create_warehouse(client, "Main", "10")
    change_item(client, 1, "add", "Apples", "3")

    response = change_item(client, 1, "take", "apples", "1.5")

    assert b"Apples" in response.data
    assert b"1.5 / 10" in response.data
    assert b"Free space: 8.5" in response.data


def test_add_requires_an_item_name(client):
    create_warehouse(client, "Main", "10")

    response = change_item(client, 1, "add", "", "3")

    assert b"Item name is required." in response.data
    assert b"0 / 10" in response.data


def test_take_missing_item_shows_error(client):
    create_warehouse(client, "Main", "10")

    response = change_item(client, 1, "take", "Apples", "1")

    assert b"Item Apples is not in warehouse Main." in response.data
    assert b"0 / 10" in response.data


def test_invalid_amount_shows_error_without_changing_stock(client):
    create_warehouse(client, "Main", "10")

    response = change_item(client, 1, "add", "Apples", "-2")

    assert b"Amount must be a positive number." in response.data
    assert b"0 / 10" in response.data


def test_unknown_warehouse_returns_not_found(client):
    response = client.post(
        "/warehouses/999/add",
        data={"item_name": "Apples", "amount": "1"},
    )

    assert response.status_code == 404
