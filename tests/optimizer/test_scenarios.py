"""
Tests for scenario and frontier computation
"""

import pytest
from cost_growth_optimizer.optimizer.scenarios import (
    run_multiple_scenarios,
    compute_efficient_frontier,
    compute_pareto_frontier_growth_cost,
)


def test_run_multiple_scenarios(sample_initiatives_df, default_strategy_params, relaxed_strategy_params):
    """Test running multiple scenarios"""
    
    scenarios = [default_strategy_params, relaxed_strategy_params]
    
    comparison = run_multiple_scenarios(sample_initiatives_df, scenarios)
    
    assert len(comparison.scenarios) == 2
    assert comparison.comparison_df is not None


def test_efficient_frontier_computation(sample_initiatives_df, default_strategy_params):
    """Test efficient frontier computation"""
    
    frontier_df = compute_efficient_frontier(
        sample_initiatives_df, default_strategy_params, n_points=5
    )
    
    assert not frontier_df.empty
    assert "budget" in frontier_df.columns
    assert "total_growth" in frontier_df.columns
    assert len(frontier_df) <= 5


def test_pareto_frontier_monotonicity(sample_initiatives_df, default_strategy_params):
    """Test that Pareto frontier is monotonic (higher cost -> higher growth)"""
    
    pareto_df = compute_pareto_frontier_growth_cost(
        sample_initiatives_df, default_strategy_params, n_points=8
    )
    
    if not pareto_df.empty and "is_pareto" in pareto_df.columns:
        pareto_optimal = pareto_df[pareto_df["is_pareto"]].sort_values("total_cost")
        
        # Check monotonicity
        for i in range(len(pareto_optimal) - 1):
            assert pareto_optimal.iloc[i + 1]["total_growth"] >= pareto_optimal.iloc[i]["total_growth"]
