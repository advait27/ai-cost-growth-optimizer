"""Tests for Pareto frontier computation."""

import pytest
from cost_growth_optimizer.simulation.frontier import compute_pareto_frontier


def test_compute_frontier(sample_initiatives):
    """Test Pareto frontier computation."""
    frontier = compute_pareto_frontier(
        initiatives=sample_initiatives,
        budget=400000,
        alpha_range=(0.3, 0.7),
        steps=5,
        solver='glpk',
    )
    
    assert len(frontier) > 0
    assert all(r.total_cost <= 400000 for r in frontier)
