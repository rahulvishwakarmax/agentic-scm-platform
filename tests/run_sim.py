# run_sim.py

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.core.config import SimulationConfig
from src.simulator.supply_sim import SupplySim

config = SimulationConfig(days=30, scale="dev")
sim = SupplySim(config)
sim.run()