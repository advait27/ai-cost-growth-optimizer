"""
Multi-scenario runner and efficient frontier computation
"""

import pandas as pd
import numpy as np
from typing import List, Tuple
from cost_growth_optimizer.optimizer.data_models import (
    StrategyParams,
    OptimizationResult,
    ScenarioComparison,
)
from cost_growth_optimizer.optimizer.solver import solve_optimization


def run_multiple_scenarios(
    initiatives_df: pd.DataFrame,
    scenario_params: List[StrategyParams],
    solver_name: str = "glpk",
) -> ScenarioComparison:
    """
    Run optimization across multiple scenarios

    Args:
        initiatives_df: Initiative data
        scenario_params: List of StrategyParams for each scenario
        solver_name: Solver to use

    Returns:
        ScenarioComparison object with all results
    """

    results = []
    for params in scenario_params:
        result = solve_optimization(initiatives_df, params, solver_name)
        results.append(result)

    comparison = ScenarioComparison(scenarios=results)
    comparison.comparison_df = comparison.get_comparison_table()

    return comparison


def compute_efficient_frontier(
    initiatives_df: pd.DataFrame,
    base_params: StrategyParams,
    budget_range: Tuple[float, float] = None,
    n_points: int = 10,
    solver_name: str = "glpk",
) -> pd.DataFrame:
    """
    Compute Pareto efficient frontier by sweeping budget

    Args:
        initiatives_df: Initiative data
        base_params: Base strategy parameters
        budget_range: (min_budget, max_budget). If None, uses 50% to 150% of base
        n_points: Number of points on frontier
        solver_name: Solver to use

    Returns:
        DataFrame with columns [budget, total_growth, total_cost, total_risk]
    """

    if budget_range is None:
        min_budget = base_params.budget * 0.5
        max_budget = base_params.budget * 1.5
    else:
        min_budget, max_budget = budget_range

    budgets = np.linspace(min_budget, max_budget, n_points)

    frontier_data = []

    for budget in budgets:
        params = base_params.model_copy(deep=True)
        params.budget = budget
        params.label = f"Budget_{int(budget)}"

        result = solve_optimization(initiatives_df, params, solver_name)

        if result.status in ["optimal", "feasible"]:
            frontier_data.append(
                {
                    "budget": budget,
                    "total_growth": result.total_growth,
                    "total_cost": result.total_cost,
                    "total_risk": result.total_risk,
                    "num_selected": result.num_selected,
                    "objective_value": result.objective_value,
                }
            )

    return pd.DataFrame(frontier_data)


def compute_pareto_frontier_growth_cost(
    initiatives_df: pd.DataFrame,
    base_params: StrategyParams,
    alpha_range: Tuple[float, float] = (0.2, 2.0),
    n_points: int = 15,
    solver_name: str = "glpk",
) -> pd.DataFrame:
    """
    Compute Pareto frontier by varying alpha (growth weight)

    Creates trade-off curve between growth maximization and cost minimization

    Args:
        initiatives_df: Initiative data
        base_params: Base parameters
        alpha_range: (min_alpha, max_alpha)
        n_points: Number of Pareto points
        solver_name: Solver to use

    Returns:
        DataFrame with Pareto-optimal solutions
    """

    alphas = np.linspace(alpha_range[0], alpha_range[1], n_points)

    pareto_data = []

    for alpha in alphas:
        params = base_params.model_copy(deep=True)
        params.alpha = alpha
        params.label = f"Alpha_{alpha:.2f}"

        result = solve_optimization(initiatives_df, params, solver_name)

        if result.status in ["optimal", "feasible"]:
            pareto_data.append(
                {
                    "alpha": alpha,
                    "beta": params.beta,
                    "total_growth": result.total_growth,
                    "total_cost": result.total_cost,
                    "total_risk": result.total_risk,
                    "num_selected": result.num_selected,
                    "objective_value": result.objective_value,
                }
            )

    df = pd.DataFrame(pareto_data)

    # Filter to Pareto-optimal points (max growth for given cost)
    if not df.empty:
        df = df.sort_values("total_cost")
        df["is_pareto"] = False

        max_growth = -np.inf
        for idx in df.index:
            if df.loc[idx, "total_growth"] > max_growth:
                df.loc[idx, "is_pareto"] = True
                max_growth = df.loc[idx, "total_growth"]

        return df

    return df


def sensitivity_analysis(
    initiatives_df: pd.DataFrame,
    base_params: StrategyParams,
    parameter_name: str,
    values: List[float],
    solver_name: str = "glpk",
) -> pd.DataFrame:
    """
    Perform sensitivity analysis on a single parameter

    Args:
        initiatives_df: Initiative data
        base_params: Base parameters
        parameter_name: Name of parameter to vary (e.g., 'budget', 'alpha', 'max_risk')
        values: List of values to test
        solver_name: Solver to use

    Returns:
        DataFrame with sensitivity results
    """

    results_data = []

    for value in values:
        params = base_params.model_copy(deep=True)
        setattr(params, parameter_name, value)
        params.label = f"{parameter_name}_{value}"

        result = solve_optimization(initiatives_df, params, solver_name)

        results_data.append(
            {
                "parameter": parameter_name,
                "value": value,
                "status": result.status,
                "total_growth": result.total_growth,
                "total_cost": result.total_cost,
                "total_risk": result.total_risk,
                "num_selected": result.num_selected,
                "objective_value": result.objective_value,
                "budget_utilization": result.budget_utilization,
            }
        )

    return pd.DataFrame(results_data)
