from varasto import Varasto


class Warehouse(Varasto):
    """A named warehouse with named items, built on Varasto."""

    def __init__(self, warehouse_id, name, capacity):
        super().__init__(capacity)
        self.id = warehouse_id
        self.name = name
        self._items = {}

    @property
    def capacity(self):
        return self.tilavuus

    @property
    def balance(self):
        return self.saldo

    @property
    def free_space(self):
        return self.paljonko_mahtuu()

    def get_items(self):
        return sorted(
            self._items.values(),
            key=lambda item: item[0].casefold(),
        )

    def item_quantity(self, name):
        item = self._items.get(name.casefold())
        return item[1] if item else 0

    def add_item(self, name, quantity):
        added = min(quantity, self.free_space)
        if added <= 0:
            return 0
        self._store_item(name.casefold(), name, added)
        self.lisaa_varastoon(added)
        return added

    def take_item(self, name, quantity):
        key = name.casefold()
        display_name, available = self._items[key]
        taken = min(quantity, available)
        remaining = available - taken
        if remaining > 0:
            self._items[key] = (display_name, remaining)
        else:
            del self._items[key]
        self.ota_varastosta(taken)
        return taken

    def _store_item(self, key, name, added):
        if key in self._items:
            display_name, current = self._items[key]
            self._items[key] = (display_name, current + added)
        else:
            self._items[key] = (name, added)
