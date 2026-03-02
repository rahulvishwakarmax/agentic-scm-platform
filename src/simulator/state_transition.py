from src.simulator.state import SupplyChainState


class StateTransitionService:
    """
    All state mutations must pass through this service.
    """

    @staticmethod
    def advance_day(state: SupplyChainState) -> None:
        state.current_day += 1