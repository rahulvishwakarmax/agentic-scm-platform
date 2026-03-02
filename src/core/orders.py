from pydantic import BaseModel
from enum import Enum
from datetime import date


class OrderStatus(str, Enum):
    CREATED = "created"
    IN_TRANSIT = "in_transit"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


class PurchaseOrder(BaseModel):
    order_id: str
    sku: str
    supplier_id: str
    warehouse_id: str
    quantity: int
    unit_cost: float
    status: OrderStatus
    created_at: date
    expected_arrival: date