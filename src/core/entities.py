from pydantic import BaseModel, Field
from typing import List


class Product(BaseModel):
    sku: str
    category: str
    base_cost: float = Field(gt=0)
    holding_cost: float = Field(ge=0)
    demand_volatility: float = Field(ge=0, le=1)
    lead_time_sensitivity: float = Field(ge=0, le=1)
    preferred_suppliers: List[str]

    model_config = {"frozen": True}


class Supplier(BaseModel):
    supplier_id: str
    region: str
    reliability_score: float = Field(ge=0, le=1)
    base_price_multiplier: float = Field(gt=0)
    disruption_probability: float = Field(ge=0, le=1)
    avg_lead_time_days: int = Field(gt=0)

    model_config = {"frozen": True}


class Warehouse(BaseModel):
    warehouse_id: str
    region: str
    capacity: int = Field(gt=0)
    storage_cost_multiplier: float = Field(gt=0)

    model_config = {"frozen": True}