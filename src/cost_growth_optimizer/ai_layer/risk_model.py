"""
Risk prediction model (R_i)
"""

import pandas as pd
import numpy as np
from typing import Optional
import lightgbm as lgb
from sklearn.model_selection import train_test_split
import pickle
import os


class RiskPredictor:
    """LightGBM-based risk predictor"""

    def __init__(self, model_path: Optional[str] = None):
        self.model = None
        self.feature_cols = None
        self.model_path = model_path

        if model_path and os.path.exists(model_path):
            self.load_model(model_path)

    def train(
        self,
        df: pd.DataFrame,
        target_col: str = "R",
        feature_cols: list = None,
        params: dict = None,
    ):
        """
        Train risk prediction model

        Args:
            df: Training data
            target_col: Target column (risk score 0-1)
            feature_cols: Feature columns
            params: LightGBM parameters
        """

        if feature_cols is None:
            feature_cols = df.select_dtypes(include=[np.number]).columns.tolist()
            feature_cols = [c for c in feature_cols if c != target_col]

        self.feature_cols = feature_cols

        X = df[feature_cols]
        y = df[target_col]

        X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, random_state=42)

        if params is None:
            params = {
                "objective": "regression",
                "metric": "rmse",
                "n_estimators": 80,
                "max_depth": 5,
                "learning_rate": 0.05,
                "verbose": -1,
            }

        self.model = lgb.LGBMRegressor(**params)
        self.model.fit(
            X_train,
            y_train,
            eval_set=[(X_val, y_val)],
            callbacks=[lgb.early_stopping(stopping_rounds=10, verbose=False)],
        )

    def predict(self, df: pd.DataFrame) -> np.ndarray:
        """Predict risk scores (clipped to 0-1)"""
        if self.model is None:
            raise ValueError("Model not trained or loaded")

        X = df[self.feature_cols]
        predictions = self.model.predict(X)
        return np.clip(predictions, 0, 1)

    def save_model(self, path: str):
        """Save trained model"""
        with open(path, "wb") as f:
            pickle.dump({"model": self.model, "feature_cols": self.feature_cols}, f)

    def load_model(self, path: str):
        """Load trained model"""
        with open(path, "rb") as f:
            data = pickle.load(f)
            self.model = data["model"]
            self.feature_cols = data["feature_cols"]


def predict_risk(df: pd.DataFrame, model_path: Optional[str] = None) -> pd.Series:
    """
    Convenience function to predict risk

    Args:
        df: DataFrame with features
        model_path: Path to trained model

    Returns:
        Series with predicted risk scores (0-1)
    """

    predictor = RiskPredictor(model_path)

    if predictor.model is None:
        return _heuristic_risk(df)

    return pd.Series(predictor.predict(df), index=df.index)


def _heuristic_risk(df: pd.DataFrame) -> pd.Series:
    """Heuristic risk estimation"""

    # Higher cost and effort → higher risk
    risk_scores = np.random.uniform(0.3, 0.7, len(df))

    if "is_growth_initiative" in df.columns:
        risk_scores = risk_scores + 0.15 * df["is_growth_initiative"].astype(int)

    return pd.Series(np.clip(risk_scores, 0, 1), index=df.index)
