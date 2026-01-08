"""
Tests for optimization model builder
"""

import pytest
import pyomo.environ as pyo
from cost_growth_optimizer.optimizer.model_builder import build_optimization_model


def test_model_creation(sample_initiatives_df, default_strategy_params):
    """Test that model is created successfully"""
    
    model = build_optimization_model(sample_initiatives_df, default_strategy_params)
    
    assert isinstance(model, pyo.ConcreteModel)
    assert hasattr(model, "x")
    assert hasattr(model, "objective")
    assert len(model.I) == len(sample_initiatives_df)


def test_model_has_all_constraints(sample_initiatives_df, default_strategy_params):
    """Test that all required constraints are present"""
    
    model = build_optimization_model(sample_initiatives_df, default_strategy_params)
    
    assert hasattr(model, "budget_constraint")
    assert hasattr(model, "effort_constraint")
    assert hasattr(model, "risk_constraint")
    assert hasattr(model, "high_risk_count_constraint")
    assert hasattr(model, "min_growth_constraint")


def test_model_parameters_match_input(sample_initiatives_df, default_strategy_params):
    """Test that model parameters match input data"""
    
    model = build_optimization_model(sample_initiatives_df, default_strategy_params)
    
    assert pyo.value(model.Budget) == default_strategy_params.budget
    assert pyo.value(model.MaxEffort) == default_strategy_params.max_effort
    assert pyo.value(model.alpha) == default_strategy_params.alpha


def test_decision_variables_are_binary(sample_initiatives_df, default_strategy_params):
    """Test that decision variables are binary"""
    
    model = build_optimization_model(sample_initiatives_df, default_strategy_params)
    
    for i in model.I:
        assert model.x[i].domain == pyo.Binary
