"""End-to-end integration test."""

import pytest
from pathlib import Path
from cost_growth_optimizer.utils.io import load_initiatives
from cost_growth_optimizer.optimizer.solver import solve_optimization


def test_full_pipeline():
    """Test complete pipeline from data load to optimization."""
    # Load sample data
    data_path = Path("data/synthetic_portfolio.csv")
    
    if not data_path.exists():
        pytest.skip("Sample data not available")
    
    initiatives = load_initiatives(data_path)
    
    # Run optimization
    result = solve_optimization(
        initiatives=initiatives,
        budget=1000000,
        alpha=0.5,
        beta=0.3,
        gamma=0.2,
        solver='glpk',
    )
    
    # Verify results
    assert result.solver_status in ['optimal', 'feasible']
    assert result.total_cost <= 1000000
    assert len(result.selected_initiatives) > 0
    assert result.num_initiatives_selected == len(result.selected_initiatives)
