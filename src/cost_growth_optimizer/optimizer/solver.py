"""
Optimization solver with result parsing
"""

import time
import pandas as pd
import pyomo.environ as pyo
from typing import Optional
from cost_growth_optimizer.optimizer.data_models import (
    StrategyParams,
    OptimizationResult,
)
from cost_growth_optimizer.optimizer.model_builder import (
    build_optimization_model,
    extract_solution,
)


def solve_optimization(
    initiatives_df: pd.DataFrame,
    params: StrategyParams,
    solver_name: str = "glpk",
    time_limit: int = 30,
) -> OptimizationResult:
    """
    Solve cost-growth optimization problem

    Args:
        initiatives_df: DataFrame with initiative data
        params: Strategy parameters and constraints
        solver_name: Solver to use (glpk, cbc, gurobi)
        time_limit: Time limit in seconds

    Returns:
        OptimizationResult object with solution
    """

    # Validate required columns
    required_cols = ["id", "G", "C", "R", "E", "P", "is_growth_initiative"]
    missing = set(required_cols) - set(initiatives_df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    # Build model
    start_time = time.time()
    model = build_optimization_model(initiatives_df, params)

    # Configure solver
    solver = pyo.SolverFactory(solver_name)

    if solver_name == "glpk":
        solver.options["tmlim"] = time_limit
    elif solver_name == "cbc":
        solver.options["seconds"] = time_limit
    elif solver_name == "gurobi":
        solver.options["TimeLimit"] = time_limit

    # Solve
    results = solver.solve(model, tee=False)
    solve_time = time.time() - start_time

    # Check status
    term_condition = results.solver.termination_condition
    status = str(term_condition)
    
    # Map status to user-friendly message
    status_message = status
    if term_condition == pyo.TerminationCondition.infeasible:
        status_message = "Infeasible: Loop constraints are too tight (e.g., Budget/Effort too low)"
    elif term_condition == pyo.TerminationCondition.unbounded:
        status_message = "Unbounded: Problem is ill-defined"
    elif term_condition == pyo.TerminationCondition.maxTimeLimit:
        status_message = "Timed Out: Optimization took too long"
        
    if term_condition not in [pyo.TerminationCondition.optimal, pyo.TerminationCondition.feasible]:
        return _create_infeasible_result(params, status_message, solve_time, initiatives_df)

    # Extract solution
    solution = extract_solution(model, initiatives_df)
    selected_ids = initiatives_df.loc[solution["selected_indices"], "id"].tolist()

    # Create result object
    result = OptimizationResult(
        status=status,
        solve_time=solve_time,
        objective_value=pyo.value(model.objective),
        selected_initiative_ids=selected_ids,
        selected_initiatives_df=initiatives_df.loc[solution["selected_indices"]].copy(),
        total_growth=solution["total_growth"],
        total_cost=solution["total_cost"],
        total_risk=solution["total_risk"],
        total_effort=solution["total_effort"],
        num_selected=len(selected_ids),
        num_high_risk=solution["num_high_risk"],
        budget_utilization=solution["total_cost"] / params.budget if params.budget > 0 else 0,
        effort_utilization=solution["total_effort"] / params.max_effort if params.max_effort > 0 else 0,
        risk_utilization=solution["total_risk"] / params.max_risk if params.max_risk > 0 else 0,
        scenario_label=params.label,
        params=params,
    )

    return result


def _create_infeasible_result(
    params: StrategyParams, status: str, solve_time: float, initiatives_df: pd.DataFrame
) -> OptimizationResult:
    """Create result object for infeasible problem with descriptive status"""
    return OptimizationResult(
        status=status,  # This now contains the descriptive message
        solve_time=solve_time,
        objective_value=0.0,
        selected_initiative_ids=[],
        selected_initiatives_df=pd.DataFrame(columns=initiatives_df.columns),
        total_growth=0.0,
        total_cost=0.0,
        total_risk=0.0,
        total_effort=0.0,
        num_selected=0,
        num_high_risk=0,
        budget_utilization=0.0,
        effort_utilization=0.0,
        risk_utilization=0.0,
        scenario_label=params.label,
        params=params,
    )
