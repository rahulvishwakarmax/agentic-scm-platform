import math
import numpy as np
from typing import Dict, List
from dataclasses import dataclass

from src.simulator.state import SupplyChainState
from src.core.entities import Product
from src.core.config import SimulationConfig


@dataclass
class ForecastResult:
    mean: float
    lower: float
    upper: float


class DemandEngine:
    """
    Generates:
    - Historical demand (initialization)
    - Daily realized demand
    - Forecast with uncertainty bands
    """

    def __init__(self, config: SimulationConfig):
        self.config = config
        self.rng = np.random.default_rng(config.seed)

    # ----------------------------
    # HISTORICAL DEMAND GENERATION
    # ----------------------------

    def generate_historical_demand(
        self,
        products: Dict[str, Product],
        days: int = 365,
    ) -> Dict[str, List[int]]:
        """
        Generates historical demand time series for each product.
        Includes:
        - Trend
        - Seasonality
        - Gaussian noise
        """
        history: Dict[str, List[int]] = {}

        for sku, product in products.items():
            base_level = self.rng.uniform(20, 200)
            trend_strength = self.rng.uniform(0.001, 0.01)
            seasonal_amplitude = self.rng.uniform(5, 30)

            series = []

            for t in range(days):
                trend = base_level * (1 + trend_strength * t)

                seasonality = seasonal_amplitude * math.sin(
                    2 * math.pi * t / 365
                )

                noise = self.rng.normal(
                    0,
                    product.demand_volatility * base_level,
                )

                demand = max(0, trend + seasonality + noise)
                series.append(int(demand))

            history[sku] = series

        return history

    # ----------------------------
    # DAILY DEMAND REALIZATION
    # ----------------------------

    def realize_daily_demand(
        self,
        state: SupplyChainState,
    ) -> Dict[str, int]:
        """
        Generates realized demand for current day.
        Can include shock events.
        """
        realized: Dict[str, int] = {}

        for sku, product in state.products.items():
            history = state.demand_history[sku]
            last_value = history[-1]

            # Basic stochastic evolution
            noise = self.rng.normal(
                0,
                product.demand_volatility * max(1, last_value),
            )

            new_demand = max(0, last_value + noise)

            # Occasional shock event
            if self.rng.random() < 0.01 * self.config.demand_shock_lambda:
                shock_multiplier = self.rng.uniform(1.3, 2.5)
                new_demand *= shock_multiplier

            realized[sku] = int(new_demand)

        return realized

    # ----------------------------
    # FORECAST WITH UNCERTAINTY
    # ----------------------------

    def forecast_next_day(
        self,
        state: SupplyChainState,
    ) -> Dict[str, ForecastResult]:
        """
        Simple forecast:
        - Moving average
        - Uncertainty band based on volatility
        """
        forecasts: Dict[str, ForecastResult] = {}

        window = 7

        for sku, product in state.products.items():
            history = state.demand_history[sku]

            if len(history) < window:
                mean_forecast = float(history[-1])
            else:
                mean_forecast = float(np.mean(history[-window:]))

            std_dev = product.demand_volatility * mean_forecast

            lower = max(0.0, mean_forecast - 1.96 * std_dev)
            upper = mean_forecast + 1.96 * std_dev

            forecasts[sku] = ForecastResult(
                mean=mean_forecast,
                lower=lower,
                upper=upper,
            )

        return forecasts