import math

from warehouse import Warehouse


class WarehouseError(ValueError):
    """Raised when warehouse input is invalid."""


class WarehouseNotFoundError(WarehouseError):
    """Raised when no warehouse matches the given id."""


def parse_name(value, field_name="Name"):
    name = (value or "").strip()
    if not name:
        raise WarehouseError(f"{field_name} is required.")
    if len(name) > 100:
        raise WarehouseError(
            f"{field_name} must be at most 100 characters."
        )
    return name


def parse_item_name(value):
    return parse_name(value, "Item name")


def parse_amount(value, field_name):
    try:
        amount = float(value)
    except (TypeError, ValueError) as exc:
        raise WarehouseError(f"{field_name} must be a number.") from exc
    if not math.isfinite(amount) or amount <= 0:
        raise WarehouseError(f"{field_name} must be a positive number.")
    return amount


class WarehouseStore:
    """In-memory collection of warehouses for the web application."""

    def __init__(self):
        self._warehouses = []
        self._next_id = 1

    def get_all(self):
        return list(self._warehouses)

    def get(self, warehouse_id):
        for warehouse in self._warehouses:
            if warehouse.id == warehouse_id:
                return warehouse
        return None

    def create(self, name, capacity):
        name = parse_name(name)
        capacity = parse_amount(capacity, "Capacity")
        if self._has_name(name):
            raise WarehouseError(
                f"A warehouse named {name} already exists."
            )
        warehouse = Warehouse(self._next_id, name, capacity)
        self._next_id += 1
        self._warehouses.append(warehouse)
        return warehouse

    def add(self, warehouse_id, item_name, value):
        warehouse = self._get_required(warehouse_id)
        item_name = parse_item_name(item_name)
        amount = parse_amount(value, "Amount")
        added = warehouse.add_item(item_name, amount)
        return added, amount

    def take(self, warehouse_id, item_name, value):
        warehouse = self._get_required(warehouse_id)
        item_name = parse_item_name(item_name)
        amount = parse_amount(value, "Amount")
        if warehouse.item_quantity(item_name) == 0:
            raise WarehouseError(
                f"Item {item_name} is not in warehouse {warehouse.name}."
            )
        taken = warehouse.take_item(item_name, amount)
        return taken, amount

    def _has_name(self, name):
        return any(
            warehouse.name.casefold() == name.casefold()
            for warehouse in self._warehouses
        )

    def _get_required(self, warehouse_id):
        warehouse = self.get(warehouse_id)
        if warehouse is None:
            raise WarehouseNotFoundError("Warehouse not found.")
        return warehouse
