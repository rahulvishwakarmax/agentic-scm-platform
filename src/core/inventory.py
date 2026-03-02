from pydantic import BaseModel, Field


class InventoryPosition(BaseModel):
    sku: str
    warehouse_id: str
    on_hand: int = Field(ge=0)
    in_transit: int = Field(ge=0)
    reserved: int = Field(ge=0)
    safety_stock: int = Field(ge=0)
    reorder_point: int = Field(ge=0)

    model_config = {"frozen": False}