"""
Pyomo model builder for MILO optimization
"""

import pyomo.environ as pyo
from typing import Dict
import pandas as pd
from cost_growth_optimizer.optimizer.data_models import StrategyParams


def build_optimization_model(
    initiatives_df: pd.DataFrame, params: StrategyParams
) -> pyo.ConcreteModel:
    """
    Build Pyomo MILO model from initiatives and parameters

    Args:
        initiatives_df: DataFrame with columns [id, G, C, R, E, P, is_growth_initiative]
        params: StrategyParams object with weights and constraints

    Returns:
        Pyomo ConcreteModel ready to solve
    """

    model = pyo.ConcreteModel(name="CostGrowthOptimizer")

    # ==================== SETS ====================
    initiatives_df = initiatives_df.reset_index(drop=True)
    model.I = pyo.Set(initialize=initiatives_df.index.tolist())

    # ==================== PARAMETERS ====================
    # Initiative parameters
    model.G = pyo.Param(model.I, initialize=initiatives_df["G"].to_dict(), mutable=False)
    model.C = pyo.Param(model.I, initialize=initiatives_df["C"].to_dict(), mutable=False)
    model.R = pyo.Param(model.I, initialize=initiatives_df["R"].to_dict(), mutable=False)
    model.E = pyo.Param(model.I, initialize=initiatives_df["E"].to_dict(), mutable=False)
    model.P = pyo.Param(model.I, initialize=initiatives_df["P"].to_dict(), mutable=False)

    # High-risk indicator
    model.H = pyo.Param(
        model.I,
        initialize={
            i: 1 if initiatives_df.loc[i, "R"] >= params.risk_threshold else 0
            for i in model.I
        },
        mutable=False,
    )

    # Growth initiative indicator
    model.IsGrowth = pyo.Param(
        model.I,
        initialize=initiatives_df["is_growth_initiative"].astype(int).to_dict(),
        mutable=False,
    )

    # Strategy parameters
    model.alpha = pyo.Param(initialize=params.alpha, mutable=False)
    model.beta = pyo.Param(initialize=params.beta, mutable=False)
    model.gamma = pyo.Param(initialize=params.gamma, mutable=False)

    model.Budget = pyo.Param(initialize=params.budget, mutable=False)
    model.MaxEffort = pyo.Param(initialize=params.max_effort, mutable=False)
    model.MaxRisk = pyo.Param(initialize=params.max_risk, mutable=False)
    model.MaxHighRisk = pyo.Param(initialize=params.max_high_risk_count, mutable=False)
    model.MinGrowth = pyo.Param(initialize=params.min_growth_initiatives, mutable=False)

    # ==================== DECISION VARIABLES ====================
    model.x = pyo.Var(model.I, domain=pyo.Binary)

    # ==================== OBJECTIVE FUNCTION ====================
    def objective_rule(m):
        return sum(
            (m.alpha * m.G[i] - m.beta * m.C[i] - m.gamma * m.R[i]) * m.P[i] * m.x[i]
            for i in m.I
        )

    model.objective = pyo.Objective(rule=objective_rule, sense=pyo.maximize)

    # ==================== CONSTRAINTS ====================

    # Budget constraint
    def budget_constraint_rule(m):
        return sum(m.C[i] * m.x[i] for i in m.I) <= m.Budget

    model.budget_constraint = pyo.Constraint(rule=budget_constraint_rule)

    # Effort/capacity constraint
    def effort_constraint_rule(m):
        return sum(m.E[i] * m.x[i] for i in m.I) <= m.MaxEffort

    model.effort_constraint = pyo.Constraint(rule=effort_constraint_rule)

    # Risk constraint
    def risk_constraint_rule(m):
        return sum(m.R[i] * m.x[i] for i in m.I) <= m.MaxRisk

    model.risk_constraint = pyo.Constraint(rule=risk_constraint_rule)

    # High-risk count constraint
    def high_risk_count_rule(m):
        return sum(m.H[i] * m.x[i] for i in m.I) <= m.MaxHighRisk

    model.high_risk_count_constraint = pyo.Constraint(rule=high_risk_count_rule)

    # Minimum growth initiatives constraint
    def min_growth_rule(m):
        return sum(m.IsGrowth[i] * m.x[i] for i in m.I) >= m.MinGrowth

    model.min_growth_constraint = pyo.Constraint(rule=min_growth_rule)

    return model


def extract_solution(model: pyo.ConcreteModel, initiatives_df: pd.DataFrame) -> Dict:
    """
    Extract solution from solved Pyomo model

    Returns:
        Dictionary with selected indices and aggregate metrics
    """

    selected_indices = [i for i in model.I if pyo.value(model.x[i]) > 0.5]

    if not selected_indices:
        return {
            "selected_indices": [],
            "total_growth": 0,
            "total_cost": 0,
            "total_risk": 0,
            "total_effort": 0,
            "num_high_risk": 0,
        }

    selected_df = initiatives_df.loc[selected_indices]

    return {
        "selected_indices": selected_indices,
        "total_growth": selected_df["G"].sum(),
        "total_cost": selected_df["C"].sum(),
        "total_risk": selected_df["R"].sum(),
        "total_effort": selected_df["E"].sum(),
        "num_high_risk": (selected_df["R"] >= pyo.value(model.H[selected_indices[0]])).sum()
        if selected_indices
        else 0,
    }
