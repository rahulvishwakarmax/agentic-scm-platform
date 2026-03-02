import uuid
import numpy as np
from typing import List

from src.simulator.state import SupplyChainState
from src.core.events import (
    SupplierFailureEvent,
    WarehouseCapacityReductionEvent,
)
from src.core.config import SimulationConfig


class EventEngine:
    """
    Generates and manages lifecycle of disruption events.
    """

    def __init__(self, config: SimulationConfig):
        self.config = config
        self.rng = np.random.default_rng(config.seed + 100)

    # -----------------------------------------
    # EVENT GENERATION
    # -----------------------------------------

    def generate_events(self, state: SupplyChainState) -> List:
        new_events = []

        # Supplier failure (Poisson-based probability)
        if self.rng.random() < 0.01 * self.config.supplier_failure_lambda:
            supplier_id = self.rng.choice(list(state.suppliers.keys()))
            event = SupplierFailureEvent(
                event_id=str(uuid.uuid4()),
                day=state.current_day,
                severity=float(self.rng.uniform(0.3, 0.9)),
                duration_days=int(self.rng.integers(5, 15)),
                supplier_id=supplier_id,
            )
            new_events.append(event)

        # Warehouse capacity disruption
        if self.rng.random() < 0.005:
            warehouse_id = self.rng.choice(list(state.warehouses.keys()))
            event = WarehouseCapacityReductionEvent(
                event_id=str(uuid.uuid4()),
                day=state.current_day,
                severity=float(self.rng.uniform(0.2, 0.6)),
                duration_days=int(self.rng.integers(7, 20)),
                warehouse_id=warehouse_id,
            )
            new_events.append(event)

        return new_events

    # -----------------------------------------
    # APPLY EVENTS
    # -----------------------------------------

    def apply_events(self, state: SupplyChainState) -> None:
        for event in state.active_events:
            event.apply(state)

    # -----------------------------------------
    # RECOVER EXPIRED EVENTS
    # -----------------------------------------

    def recover_expired_events(self, state: SupplyChainState) -> None:
        remaining_events = []

        for event in state.active_events:
            if state.current_day >= event.day + event.duration_days:
                event.recover(state)
            else:
                remaining_events.append(event)

        state.active_events = remaining_events