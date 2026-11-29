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
    assert warehouse.get_items() == []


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


def test_add_named_item_increases_balance(store):
    store.create("Main", 10)

    added, requested = store.add(1, "Apples", "4")

    assert (added, requested) == (4, 4)
    warehouse = store.get(1)
    assert warehouse.balance == 4
    assert warehouse.free_space == 6
    assert warehouse.get_items() == [("Apples", 4)]


def test_add_named_item_stops_at_capacity(store):
    store.create("Main", 10)

    added, requested = store.add(1, "Apples", "12")

    assert (added, requested) == (10, 12)
    assert store.get(1).balance == 10
    assert store.get(1).get_items() == [("Apples", 10)]


def test_more_of_existing_item_is_merged(store):
    store.create("Main", 10)
    store.add(1, "apples", "2")

    added, requested = store.add(1, "Apples", "3")

    assert (added, requested) == (3, 3)
    assert store.get(1).get_items() == [("apples", 5)]
    assert store.get(1).balance == 5


def test_items_are_sorted_by_name(store):
    store.create("Main", 10)
    store.add(1, "Oranges", "2")
    store.add(1, "Apples", "3")

    assert store.get(1).get_items() == [("Apples", 3), ("Oranges", 2)]


def test_take_named_item_decreases_quantity(store):
    store.create("Main", 10)
    store.add(1, "Apples", "6")

    taken, requested = store.take(1, "apples", "2.5")

    assert (taken, requested) == (2.5, 2.5)
    warehouse = store.get(1)
    assert warehouse.get_items() == [("Apples", 3.5)]
    assert warehouse.balance == 3.5
    assert warehouse.free_space == 6.5


def test_take_named_item_stops_at_available(store):
    store.create("Main", 10)
    store.add(1, "Apples", "3")

    taken, requested = store.take(1, "Apples", "8")

    assert (taken, requested) == (3, 8)
    assert store.get(1).get_items() == []
    assert store.get(1).balance == 0


def test_take_missing_item_raises(store):
    store.create("Main", 10)

    with pytest.raises(WarehouseError, match="not in warehouse"):
        store.take(1, "Apples", 1)


@pytest.mark.parametrize("item_name", ["", "   ", None])
def test_item_name_is_required(store, item_name):
    store.create("Main", 10)

    with pytest.raises(WarehouseError, match="Item name is required"):
        store.add(1, item_name, 1)


@pytest.mark.parametrize("amount", ["0", "-2", "abc", "nan", "inf"])
def test_invalid_amount_is_rejected(store, amount):
    store.create("Main", 10)

    with pytest.raises(WarehouseError, match="must be a"):
        store.add(1, "Apples", amount)
    with pytest.raises(WarehouseError, match="must be a"):
        store.take(1, "Apples", amount)


def test_missing_warehouse_raises(store):
    with pytest.raises(WarehouseNotFoundError):
        store.add(999, "Apples", 1)
    with pytest.raises(WarehouseNotFoundError):
        store.take(999, "Apples", 1)
