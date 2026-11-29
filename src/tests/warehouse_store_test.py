import pytest

from warehouse_store import (
    WarehouseError,
    WarehouseNotFoundError,
    WarehouseStore,
)


@pytest.fixture
def store():
    return WarehouseStore()


def test_create_warehouse(store):
    warehouse = store.create("Main", 10)

    assert warehouse.id == 1
    assert warehouse.name == "Main"
    assert warehouse.capacity == 10
    assert warehouse.balance == 0
    assert warehouse.free_space == 10


def test_create_several_warehouses(store):
    first = store.create("Main", 10)
    second = store.create("Backup", 5.5)

    assert [item.name for item in store.get_all()] == ["Main", "Backup"]
    assert (first.id, second.id) == (1, 2)


@pytest.mark.parametrize("name", ["", "   ", None])
def test_create_rejects_empty_name(store, name):
    with pytest.raises(WarehouseError, match="Name is required"):
        store.create(name, 10)


@pytest.mark.parametrize("capacity", ["0", "-1", "abc", "nan", "inf"])
def test_create_rejects_invalid_capacity(store, capacity):
    with pytest.raises(WarehouseError, match="must be a"):
        store.create("Main", capacity)


def test_create_rejects_duplicate_name(store):
    store.create("Main", 10)

    with pytest.raises(WarehouseError, match="already exists"):
        store.create("main", 5)


def test_add_items_increases_balance(store):
    store.create("Main", 10)

    added, requested = store.add(1, "4")

    assert (added, requested) == (4, 4)
    assert store.get(1).balance == 4
    assert store.get(1).free_space == 6


def test_add_items_stops_at_capacity(store):
    store.create("Main", 10)

    added, requested = store.add(1, "12")

    assert (added, requested) == (10, 12)
    assert store.get(1).balance == 10


def test_take_items_decreases_balance(store):
    store.create("Main", 10)
    store.add(1, 6)

    taken, requested = store.take(1, "2.5")

    assert (taken, requested) == (2.5, 2.5)
    assert store.get(1).balance == 3.5
    assert store.get(1).free_space == 6.5


def test_take_items_stops_at_zero(store):
    store.create("Main", 10)
    store.add(1, 3)

    taken, requested = store.take(1, "8")

    assert (taken, requested) == (3, 8)
    assert store.get(1).balance == 0


@pytest.mark.parametrize("amount", ["0", "-2", "abc", "nan", "inf"])
def test_invalid_amount_is_rejected(store, amount):
    store.create("Main", 10)

    with pytest.raises(WarehouseError, match="must be a"):
        store.add(1, amount)
    with pytest.raises(WarehouseError, match="must be a"):
        store.take(1, amount)


def test_missing_warehouse_raises(store):
    with pytest.raises(WarehouseNotFoundError):
        store.add(999, 1)
    with pytest.raises(WarehouseNotFoundError):
        store.take(999, 1)
