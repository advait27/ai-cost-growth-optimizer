"""
AI Cost vs Growth Trade-off Optimizer

A decision intelligence platform for consulting and strategy teams.
"""

__version__ = "0.1.0"
__author__ = "Advait Dharmadhikari"

from cost_growth_optimizer.optimizer.solver import solve_optimization
from cost_growth_optimizer.optimizer.data_models import StrategyParams, OptimizationResult

__all__ = ["solve_optimization", "StrategyParams", "OptimizationResult"]
