"""Tests for AI growth model."""

import pytest
import numpy as np
from cost_growth_optimizer.ai_layer.growth_model import GrowthPredictor


@pytest.mark.skipif(True, reason="LightGBM may not be installed in test environment")
def test_growth_model_train():
    """Test growth model training."""
    X_train = np.random.rand(100, 5)
    y_train = np.random.rand(100) * 100
    
    model = GrowthPredictor(n_estimators=10)
    metrics = model.train(X_train, y_train)
    
    assert 'rmse' in metrics
    assert 'r2' in metrics
    assert model.model is not None


@pytest.mark.skipif(True, reason="LightGBM may not be installed in test environment")
def test_growth_model_predict():
    """Test growth model prediction."""
    X_train = np.random.rand(100, 5)
    y_train = np.random.rand(100) * 100
    X_test = np.random.rand(20, 5)
    
    model = GrowthPredictor(n_estimators=10)
    model.train(X_train, y_train)
    
    predictions = model.predict(X_test)
    
    assert len(predictions) == 20
    assert all(p >= 0 for p in predictions)
