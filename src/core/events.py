from abc import ABC, abstractmethod
from pydantic import BaseModel, Field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.simulator.state import SupplyChainState


class BaseEvent(BaseModel, ABC):
    event_id: str
    day: int
    severity: float = Field(ge=0, le=1)
    duration_days: int = Field(gt=0)

    @abstractmethod
    def apply(self, state: "SupplyChainState") -> None:
        raise NotImplementedError

    @abstractmethod
    def recover(self, state: "SupplyChainState") -> None:
        raise NotImplementedError


# -----------------------------------------
# Supplier Failure Event
# -----------------------------------------

class SupplierFailureEvent(BaseEvent):
    supplier_id: str

    def apply(self, state: "SupplyChainState") -> None:
        supplier = state.suppliers[self.supplier_id]
        # Temporarily set reliability to zero
        state.suppliers[self.supplier_id] = supplier.model_copy(
            update={"reliability_score": 0.0}
        )

    def recover(self, state: "SupplyChainState") -> None:
        supplier = state.suppliers[self.supplier_id]
        state.suppliers[self.supplier_id] = supplier.model_copy(
            update={"reliability_score": max(0.5, self.severity)}
        )


# -----------------------------------------
# Warehouse Capacity Reduction Event
# -----------------------------------------

class WarehouseCapacityReductionEvent(BaseEvent):
    warehouse_id: str

    def apply(self, state: "SupplyChainState") -> None:
        warehouse = state.warehouses[self.warehouse_id]
        reduced_capacity = int(warehouse.capacity * (1 - self.severity))
        state.warehouses[self.warehouse_id] = warehouse.model_copy(
            update={"capacity": max(1, reduced_capacity)}
        )

    def recover(self, state: "SupplyChainState") -> None:
        warehouse = state.warehouses[self.warehouse_id]
        original_capacity = int(warehouse.capacity / (1 - self.severity))
        state.warehouses[self.warehouse_id] = warehouse.model_copy(
            update={"capacity": original_capacity}
        )