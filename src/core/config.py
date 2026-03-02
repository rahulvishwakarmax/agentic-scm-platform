from pydantic import BaseModel, Field


class SimulationConfig(BaseModel):
    days: int = Field(default=180, gt=0)
    seed: int = Field(default=42, ge=0)
    scale: str = Field(default="medium")
    demand_shock_lambda: float = Field(default=2.0, ge=0)
    supplier_failure_lambda: float = Field(default=1.5, ge=0)
    base_service_level_target: float = Field(default=0.95, ge=0, le=1)