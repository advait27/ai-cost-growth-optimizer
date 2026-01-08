"""
Pytest configuration and shared fixtures
"""

import pytest
import pandas as pd
import numpy as np
from cost_growth_optimizer.optimizer.data_models import StrategyParams


@pytest.fixture
def sample_initiatives_df():
    """Generate sample initiatives DataFrame"""
    np.random.seed(42)
    
    n = 10
    
    df = pd.DataFrame(
        {
            "id": range(1, n + 1),
            "name": [f"Initiative {i}" for i in range(1, n + 1)],
            "category": np.random.choice(["Growth", "Cost", "Tech"], n),
            "G": np.random.uniform(100000, 500000, n),
            "C": np.random.uniform(50000, 200000, n),
            "R": np.random.uniform(0.2, 0.8, n),
            "E": np.random.uniform(5, 15, n),
            "P": np.random.uniform(1, 3, n),
            "is_growth_initiative": np.random.choice([True, False], n),
        }
    )
    
    return df


@pytest.fixture
def default_strategy_params():
    """Default strategy parameters for testing"""
    return StrategyParams(
        budget=1000000,
        max_effort=100,
        max_risk=50,
        alpha=1.0,
        beta=0.5,
        gamma=0.3,
        max_high_risk_count=3,
        risk_threshold=0.7,
        min_growth_initiatives=1,
        label="Test Scenario",
    )


@pytest.fixture
def relaxed_strategy_params():
    """Relaxed parameters that should always be feasible"""
    return StrategyParams(
        budget=10000000,  # Very high budget
        max_effort=1000,
        max_risk=1000,
        alpha=1.0,
        beta=0.5,
        gamma=0.3,
        max_high_risk_count=100,
        risk_threshold=0.99,
        min_growth_initiatives=0,
        label="Relaxed Scenario",
    )
