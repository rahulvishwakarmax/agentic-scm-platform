import uuid
from typing import Dict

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
    Core stochastic supply chain simulation engine.
    """

    def __init__(self, config: SimulationConfig, policy):
        self.config = config
        self.rng = np.random.default_rng(config.seed)
        self.policy = policy
        
        self.demand_engine = DemandEngine(config)
        self.event_engine = EventEngine(config)

        self.state = self._initialize_state()

    # ==================================================
    # INITIALIZATION
    # ==================================================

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
                "holding_cost": 0.0,
                "procurement_cost": 0.0,
                "total_demand": 0,
                "fulfilled_units": 0,
                "stockout_units": 0,
                "service_level": 1.0,
            },
        )

    def _generate_products(self) -> Dict[str, Product]:
        products = {}
        count = 50 if self.config.scale == "dev" else 300

        for i in range(count):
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

    # ==================================================
    # SIMULATION OPERATIONS
    # ==================================================

    def _process_order_arrivals(self):
        state = self.state
        remaining_orders = []

        for order in state.open_orders:
            if state.current_day >= order.expected_arrival_day:
                key = f"{order.sku}_{order.warehouse_id}"
                state.inventory[key].on_hand += order.quantity
            else:
                remaining_orders.append(order)

        state.open_orders = remaining_orders

    def _fulfill_demand(self, realized_demand: Dict[str, int]):
        state = self.state

        for sku, demand in realized_demand.items():
            state.metrics["total_demand"] += demand
            remaining = demand

            for wid in state.warehouses:
                key = f"{sku}_{wid}"
                inv = state.inventory[key]

                if remaining <= 0:
                    break

                available = inv.on_hand

                if available > 0:
                    shipped = min(available, remaining)
                    inv.on_hand -= shipped
                    remaining -= shipped
                    state.metrics["fulfilled_units"] += shipped

            if remaining > 0:
                state.metrics["stockout_units"] += remaining


    def _compute_holding_cost(self):
        state = self.state

        for inv in state.inventory.values():
            product = state.products[inv.sku]
            cost = inv.on_hand * product.holding_cost
            state.metrics["holding_cost"] += cost
            state.metrics["total_cost"] += cost

    # ==================================================
    # MAIN LOOP
    # ==================================================

    def step(self):
        state = self.state

        # 1. Process arrivals
        self._process_order_arrivals()

        # 2. Generate new events
        new_events = self.event_engine.generate_events(state)
        state.active_events.extend(new_events)

        # 3. Apply active disruptions
        self.event_engine.apply_events(state)

        # 4. Realize demand
        realized_demand = self.demand_engine.realize_daily_demand(state)

        # 5. Fulfill demand
        self._fulfill_demand(realized_demand)

        # 6. Apply policy
        self.policy.apply(state)

        # 7. Holding cost
        self._compute_holding_cost()

        # 8. Update demand history
        for sku, value in realized_demand.items():
            state.demand_history[sku].append(value)

        # 9. Recover expired events
        self.event_engine.recover_expired_events(state)

        # 10. Advance day
        StateTransitionService.advance_day(state)

    def run(self):
        for _ in range(self.config.days):
            self.step()

        self._finalize_metrics()

    # ==================================================
    # METRICS
    # ==================================================

    def _finalize_metrics(self):
        state = self.state

        if state.metrics["total_demand"] > 0:
            state.metrics["service_level"] = (
                state.metrics["fulfilled_units"]
                / state.metrics["total_demand"]
            )
        else:
            state.metrics["service_level"] = 1.0

        print("\nSimulation Complete")
        print("Total Cost:", round(state.metrics["total_cost"], 2))
        print("Holding Cost:", round(state.metrics["holding_cost"], 2))
        print("Procurement Cost:", round(state.metrics["procurement_cost"], 2))
        print("Service Level:", round(state.metrics["service_level"], 3))