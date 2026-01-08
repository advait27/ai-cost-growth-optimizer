"""Tests for simulation runner."""

import pytest
from cost_growth_optimizer.simulation.runner import run_scenario


def test_run_scenario(sample_initiatives, balanced_scenario):
    """Test running a single scenario."""
    result = run_scenario(
        initiatives=sample_initiatives,
        scenario=balanced_scenario,
        solver='glpk',
    )
    
    assert result.scenario_name == "Test Balanced"
    assert result.num_initiatives_selected >= 0
