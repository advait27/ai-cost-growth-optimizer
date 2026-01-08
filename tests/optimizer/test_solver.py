"""
Tests for optimization solver
"""

import pytest
from cost_growth_optimizer.optimizer.solver import solve_optimization
from cost_growth_optimizer.optimizer.data_models import OptimizationResult


def test_solve_with_relaxed_constraints(sample_initiatives_df, relaxed_strategy_params):
    """Test that solver finds solution with relaxed constraints"""
    
    result = solve_optimization(sample_initiatives_df, relaxed_strategy_params)
    
    assert isinstance(result, OptimizationResult)
    assert result.status in ["optimal", "feasible"]
    assert result.num_selected > 0


def test_solution_respects_budget_constraint(sample_initiatives_df, default_strategy_params):
    """Test that solution respects budget constraint"""
    
    result = solve_optimization(sample_initiatives_df, default_strategy_params)
    
    if result.status in ["optimal", "feasible"]:
        assert result.total_cost <= default_strategy_params.budget * 1.01  # Allow 1% tolerance


def test_solution_respects_risk_constraint(sample_initiatives_df, default_strategy_params):
    """Test that solution respects risk constraint"""
    
    result = solve_optimization(sample_initiatives_df, default_strategy_params)
    
    if result.status in ["optimal", "feasible"]:
        assert result.total_risk <= default_strategy_params.max_risk * 1.01


def test_infeasible_problem_handling(sample_initiatives_df):
    """Test handling of infeasible problem"""
    
    from cost_growth_optimizer.optimizer.data_models import StrategyParams
    
    # Create impossible constraints
    params = StrategyParams(
        budget=1,  # Impossibly low budget
        max_effort=0.1,
        max_risk=0.1,
        alpha=1.0,
        beta=0.5,
        gamma=0.3,
    )
    
    result = solve_optimization(sample_initiatives_df, params)
    
    assert result.status == "infeasible" or result.num_selected == 0


def test_solver_returns_correct_initiatives(sample_initiatives_df, relaxed_strategy_params):
    """Test that solver returns correct initiative IDs"""
    
    result = solve_optimization(sample_initiatives_df, relaxed_strategy_params)
    
    if result.num_selected > 0:
        # Check that all returned IDs exist in original data
        for init_id in result.selected_initiative_ids:
            assert init_id in sample_initiatives_df["id"].values
