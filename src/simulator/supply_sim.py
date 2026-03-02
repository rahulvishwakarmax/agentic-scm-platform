import uuid
from datetime import date
from typing import Dict, List

import numpy as np

from src.core.config import SimulationConfig
from src.core.entities import Product, Supplier, Warehouse
from src.core.inventory import InventoryPosition
from src.core.orders import PurchaseOrder, OrderStatus
from src.simulator.state import SupplyChainState
from src.simulator.state_transition import StateTransitionService
from src.simulator.demand_engine import DemandEngine
from src.simulator.event_engine import EventEngine


class SupplySim:
    """
    Core simulation runner.
    """

    def __init__(self, config: SimulationConfig):
        self.config = config
        self.rng = np.random.default_rng(config.seed)

        self.demand_engine = DemandEngine(config)
        self.event_engine = EventEngine(config)

        self.state = self._initialize_state()

    # --------------------------------------------------
    # INITIALIZATION
    # --------------------------------------------------

    def _initialize_state(self) -> SupplyChainState:
        products = self._generate_products()
        suppliers = self._generate_suppliers()
        warehouses = self._generate_warehouses()

        demand_history = self.demand_engine.generate_historical_demand(
            products, days=30
        )

        inventory = self._initialize_inventory(products, warehouses)

        return SupplyChainState(
            current_day=0,
            products=products,
            suppliers=suppliers,
            warehouses=warehouses,
            inventory=inventory,
            open_orders=[],
            active_events=[],
            demand_history=demand_history,
            metrics={
                "total_cost": 0.0,
                "stockouts": 0,
                "service_level": 1.0,
            },
        )

    def _generate_products(self) -> Dict[str, Product]:
        products = {}
        for i in range(50 if self.config.scale == "dev" else 300):
            sku = f"SKU-{i}"
            products[sku] = Product(
                sku=sku,
                category="general",
                base_cost=float(self.rng.uniform(5, 100)),
                holding_cost=float(self.rng.uniform(0.1, 2)),
                demand_volatility=float(self.rng.uniform(0.05, 0.3)),
                lead_time_sensitivity=float(self.rng.uniform(0.1, 0.5)),
                preferred_suppliers=[f"S-{j}" for j in range(3)],
            )
        return products

    def _generate_suppliers(self) -> Dict[str, Supplier]:
        suppliers = {}
        for i in range(100):
            supplier_id = f"S-{i}"
            suppliers[supplier_id] = Supplier(
                supplier_id=supplier_id,
                region="region-a",
                reliability_score=float(self.rng.uniform(0.7, 0.99)),
                base_price_multiplier=float(self.rng.uniform(0.9, 1.2)),
                disruption_probability=float(self.rng.uniform(0.01, 0.1)),
                avg_lead_time_days=int(self.rng.integers(3, 15)),
            )
        return suppliers

    def _generate_warehouses(self) -> Dict[str, Warehouse]:
        warehouses = {}
        for i in range(5):
            wid = f"W-{i}"
            warehouses[wid] = Warehouse(
                warehouse_id=wid,
                region="region-a",
                capacity=100_000,
                storage_cost_multiplier=1.0,
            )
        return warehouses

    def _initialize_inventory(
        self,
        products: Dict[str, Product],
        warehouses: Dict[str, Warehouse],
    ) -> Dict[str, InventoryPosition]:
        inventory = {}
        for sku in products:
            for wid in warehouses:
                key = f"{sku}_{wid}"
                inventory[key] = InventoryPosition(
                    sku=sku,
                    warehouse_id=wid,
                    on_hand=int(self.rng.integers(50, 200)),
                    in_transit=0,
                    reserved=0,
                    safety_stock=20,
                    reorder_point=40,
                )
        return inventory

    # --------------------------------------------------
    # DAILY SIMULATION STEP
    # --------------------------------------------------

    def step(self):
        state = self.state

        # 1. Generate new events
        new_events = self.event_engine.generate_events(state)
        state.active_events.extend(new_events)

        # 2. Apply events
        self.event_engine.apply_events(state)

        # 3. Realize daily demand
        realized_demand = self.demand_engine.realize_daily_demand(state)

        # 4. Apply demand to inventory
        for sku, demand in realized_demand.items():
            for wid in state.warehouses:
                key = f"{sku}_{wid}"
                inv = state.inventory[key]

                if inv.on_hand >= demand:
                    inv.on_hand -= demand
                else:
                    state.metrics["stockouts"] += 1
                    inv.on_hand = 0

                # holding cost accumulation
                state.metrics["total_cost"] += (
                    inv.on_hand
                    * state.products[sku].holding_cost
                )

        # 5. Update demand history
        for sku, value in realized_demand.items():
            state.demand_history[sku].append(value)

        # 6. Recover expired events
        self.event_engine.recover_expired_events(state)

        # 7. Advance day
        StateTransitionService.advance_day(state)

    # --------------------------------------------------
    # RUN SIMULATION
    # --------------------------------------------------

    def run(self):
        for _ in range(self.config.days):
            self.step()

        self._finalize_metrics()

    def _finalize_metrics(self):
        days = self.config.days
        total_stockouts = self.state.metrics["stockouts"]
        total_cost = self.state.metrics["total_cost"]

        service_level = 1 - (total_stockouts / (days * len(self.state.products)))

        self.state.metrics["service_level"] = service_level

        print("Simulation Complete")
        print("Total Cost:", round(total_cost, 2))
        print("Stockouts:", total_stockouts)
        print("Service Level:", round(service_level, 3))