import uuid

from src.policies.base_policy import BasePolicy
from src.simulator.state import SupplyChainState
from src.core.orders import PurchaseOrder, OrderStatus


class BaselinePolicy(BasePolicy):
    """
    Simple reorder-point policy.
    """

    def apply(self, state: SupplyChainState) -> None:
        for inv in state.inventory.values():
            if inv.on_hand <= inv.reorder_point:

                product = state.products[inv.sku]
                supplier_id = product.preferred_suppliers[0]
                supplier = state.suppliers[supplier_id]

                order_qty = inv.reorder_point * 2
                lead_time = supplier.avg_lead_time_days
                arrival_day = state.current_day + lead_time

                unit_cost = (
                    product.base_cost
                    * supplier.base_price_multiplier
                )

                order = PurchaseOrder(
                    order_id=str(uuid.uuid4()),
                    sku=inv.sku,
                    supplier_id=supplier_id,
                    warehouse_id=inv.warehouse_id,
                    quantity=order_qty,
                    unit_cost=unit_cost,
                    status=OrderStatus.IN_TRANSIT,
                    created_at_day=state.current_day,
                    expected_arrival_day=arrival_day,
                )

                state.open_orders.append(order)

                procurement_cost = order_qty * unit_cost
                state.metrics["procurement_cost"] += procurement_cost
                state.metrics["total_cost"] += procurement_cost