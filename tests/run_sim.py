# run_sim.py

from src.core.config import SimulationConfig
from src.simulator.supply_sim import SupplySim

config = SimulationConfig(days=30, scale="dev")
sim = SupplySim(config)
sim.run()