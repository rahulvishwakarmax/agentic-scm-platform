from pydantic import BaseModel
from typing import Dict, List

from src.core.entities import Product, Supplier, Warehouse
from src.core.inventory import InventoryPosition
from src.core.orders import PurchaseOrder
from src.core.events import BaseEvent


class SupplyChainState(BaseModel):
    current_day: int
    products: Dict[str, Product]
    suppliers: Dict[str, Supplier]
    warehouses: Dict[str, Warehouse]
    inventory: Dict[str, InventoryPosition]
    open_orders: List[PurchaseOrder]
    active_events: List[BaseEvent]
    demand_history: Dict[str, List[int]]
    metrics: Dict[str, float]

    model_config = {"arbitrary_types_allowed": True}