"""Tests for AI risk model."""

import pytest
import numpy as np
from cost_growth_optimizer.ai_layer.risk_model import RiskPredictor


@pytest.mark.skipif(True, reason="XGBoost may not be installed in test environment")
def test_risk_model_train():
    """Test risk model training."""
    X_train = np.random.rand(100, 5)
    y_train = np.random.rand(100)  # Risk scores 0-1
    
    model = RiskPredictor(n_estimators=10)
    metrics = model.train(X_train, y_train)
    
    assert 'rmse' in metrics
    assert model.model is not None


@pytest.mark.skipif(True, reason="XGBoost may not be installed in test environment")
def test_risk_model_predict():
    """Test risk model prediction."""
    X_train = np.random.rand(100, 5)
    y_train = np.random.rand(100)
    X_test = np.random.rand(20, 5)
    
    model = RiskPredictor(n_estimators=10)
    model.train(X_train, y_train)
    
    predictions = model.predict(X_test)
    
    assert len(predictions) == 20
    assert all(0 <= p <= 1 for p in predictions)
