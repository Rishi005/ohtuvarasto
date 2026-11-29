from varasto import Varasto


class Warehouse(Varasto):
    """A named warehouse built on the original Varasto class."""

    def __init__(self, warehouse_id, name, capacity):
        super().__init__(capacity)
        self.id = warehouse_id
        self.name = name

    @property
    def capacity(self):
        return self.tilavuus

    @property
    def balance(self):
        return self.saldo

    @property
    def free_space(self):
        return self.paljonko_mahtuu()
