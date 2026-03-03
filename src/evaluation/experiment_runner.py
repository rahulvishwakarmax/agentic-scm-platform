import statistics
from typing import Dict, List

from src.core.config import SimulationConfig
from src.simulator.supply_sim import SupplySim
from src.policies.baseline_policy import BaselinePolicy


class ExperimentRunner:
    """
    Runs multiple simulation seeds and reports aggregated metrics.
    """

    def __init__(self, runs: int = 10):
        self.runs = runs

    def run_baseline(self) -> Dict[str, float]:
        service_levels: List[float] = []
        total_costs: List[float] = []

        for seed in range(self.runs):
            config = SimulationConfig(
                days=180,
                seed=seed,
                scale="dev",
            )

            sim = SupplySim(
                config=config,
                policy=BaselinePolicy(),
            )

            sim.run()

            service_levels.append(
                sim.state.metrics["service_level"]
            )

            total_costs.append(
                sim.state.metrics["total_cost"]
            )

        return {
            "avg_service_level": statistics.mean(service_levels),
            "std_service_level": statistics.stdev(service_levels),
            "avg_total_cost": statistics.mean(total_costs),
            "std_total_cost": statistics.stdev(total_costs),
        }