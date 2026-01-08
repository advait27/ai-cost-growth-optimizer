"""
Scenario execution runner
"""

import pandas as pd
from typing import Dict, Any
from cost_growth_optimizer.optimizer.data_models import StrategyParams, OptimizationResult
from cost_growth_optimizer.optimizer.solver import solve_optimization


def run_scenario(
    initiatives_df: pd.DataFrame, scenario_config: Dict[str, Any], solver_name: str = "glpk"
) -> OptimizationResult:
    """
    Run single scenario from configuration dictionary

    Args:
        initiatives_df: Initiative data
        scenario_config: Dictionary with scenario parameters
        solver_name: Solver to use

    Returns:
        OptimizationResult
    """

    params = StrategyParams(**scenario_config)
    return solve_optimization(initiatives_df, params, solver_name)


def run_batch_scenarios(
    initiatives_df: pd.DataFrame, scenarios: list, solver_name: str = "glpk"
) -> pd.DataFrame:
    """
    Run multiple scenarios in batch

    Args:
        initiatives_df: Initiative data
        scenarios: List of scenario configuration dicts
        solver_name: Solver to use

    Returns:
        DataFrame with aggregated results
    """

    results = []

    for scenario_config in scenarios:
        result = run_scenario(initiatives_df, scenario_config, solver_name)
        results.append(result.to_dict())

    return pd.DataFrame(results)
