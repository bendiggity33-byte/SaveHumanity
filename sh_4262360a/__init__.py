"""Independent, paper-only walk-forward research harness (session 4262360a)."""

__version__ = "1.0.0"

from .models import Observation, StrategySpec
from .walkforward import run_walkforward

__all__ = ["Observation", "StrategySpec", "run_walkforward"]
