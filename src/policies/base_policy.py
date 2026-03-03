from abc import ABC, abstractmethod
from src.simulator.state import SupplyChainState


class BasePolicy(ABC):
    """
    All decision policies (baseline, AI, heuristic, RL) must inherit this.
    """

    @abstractmethod
    def apply(self, state: SupplyChainState) -> None:
        """
        Mutates state by making procurement / allocation decisions.
        """
        pass