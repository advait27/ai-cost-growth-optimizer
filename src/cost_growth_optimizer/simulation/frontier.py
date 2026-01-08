"""
Efficient frontier computation
"""

import pandas as pd
import numpy as np
from cost_growth_optimizer.optimizer.scenarios import (
    compute_efficient_frontier,
    compute_pareto_frontier_growth_cost,
)
from cost_growth_optimizer.optimizer.data_models import StrategyParams


def compute_frontier(
    initiatives_df: pd.DataFrame,
    base_params: StrategyParams,
    frontier_type: str = "budget",
    n_points: int = 15,
    solver_name: str = "glpk",
) -> pd.DataFrame:
    """
    Unified frontier computation interface

    Args:
        initiatives_df: Initiative data
        base_params: Base parameters
        frontier_type: 'budget' or 'growth_cost'
        n_points: Number of frontier points
        solver_name: Solver to use

    Returns:
        DataFrame with frontier points
    """

    if frontier_type == "budget":
        return compute_efficient_frontier(initiatives_df, base_params, n_points=n_points)

    elif frontier_type == "growth_cost":
        return compute_pareto_frontier_growth_cost(
            initiatives_df, base_params, n_points=n_points
        )

    else:
        raise ValueError(f"Unknown frontier type: {frontier_type}")


def identify_dominated_solutions(frontier_df: pd.DataFrame) -> pd.DataFrame:
    """
    Identify Pareto-dominated solutions in frontier

    Args:
        frontier_df: DataFrame with 'total_growth' and 'total_cost'

    Returns:
        DataFrame with additional 'is_dominated' column
    """

    df = frontier_df.copy()
    df = df.sort_values("total_cost")

    df["is_dominated"] = False

    for i in range(len(df)):
        for j in range(i + 1, len(df)):
            # If j has higher cost but lower/equal growth, mark as dominated
            if (
                df.iloc[j]["total_cost"] >= df.iloc[i]["total_cost"]
                and df.iloc[j]["total_growth"] <= df.iloc[i]["total_growth"]
            ):
                df.loc[df.index[j], "is_dominated"] = True

    return df
