"""
Growth prediction model (G_i)
"""

import pandas as pd
import numpy as np
from typing import Optional
import lightgbm as lgb
from sklearn.model_selection import train_test_split
import pickle
import os


class GrowthPredictor:
    """LightGBM-based growth predictor"""

    def __init__(self, model_path: Optional[str] = None):
        self.model = None
        self.feature_cols = None
        self.model_path = model_path

        if model_path and os.path.exists(model_path):
            self.load_model(model_path)

    def train(
        self,
        df: pd.DataFrame,
        target_col: str = "G",
        feature_cols: list = None,
        params: dict = None,
    ):
        """
        Train growth prediction model

        Args:
            df: Training data
            target_col: Target column name
            feature_cols: List of feature column names
            params: LightGBM parameters
        """

        if feature_cols is None:
            # Auto-select numeric columns except target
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
                "n_estimators": 100,
                "max_depth": 6,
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
        """Predict growth values with feature alignment"""
        if self.model is None:
            raise ValueError("Model not trained. Call train() first or load a saved model.")

        # Align features: Ensure all trained features exist, fill missing with 0
        X = df.copy()
        for col in self.feature_cols:
            if col not in X.columns:
                X[col] = 0
        
        # Select only the features the model expects, in correct order
        X = X[self.feature_cols]
        
        return self.model.predict(X)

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


def predict_growth(df: pd.DataFrame, model_path: Optional[str] = None) -> pd.Series:
    """
    Convenience function to predict growth using trained model if available,
    otherwise fallback to heuristic.

    Args:
        df: DataFrame with features
        model_path: Path to trained model

    Returns:
        Series with predicted growth values
    """
    
    # Define default model path if not provided
    if model_path is None:
        # Default path: src/cost_growth_optimizer/ai_layer/models/growth_model.pkl
        current_dir = os.path.dirname(os.path.abspath(__file__))
        model_path = os.path.join(current_dir, "models", "growth_model.pkl")

    # Check if model exists
    if os.path.exists(model_path):
        try:
            predictor = GrowthPredictor(model_path)
            # Ensure features are engineered
            # Note: In a real prod environment we'd have a separate pipeline,
            # but here we rely on the same engineering function
            from cost_growth_optimizer.ai_layer.features import engineer_features
            
            # Use raw df if feature cols are missing, or assume already engineered
            # This is a bit simplified; ideally we always engineer first
            if predictor.feature_cols:
                # Check if features are present, if not, try to engineer
                if not all(col in df.columns for col in predictor.feature_cols):
                    df_eng = engineer_features(df)
                else:
                    df_eng = df
                
                return pd.Series(predictor.predict(df_eng), index=df.index)
        except Exception as e:
            # If prediction fails, fall back silently or log warning
            print(f"Model prediction failed ({e}), using heuristic.")

    # Fallback to heuristic if no model or failure
    return _heuristic_growth(df)


def _heuristic_growth(df: pd.DataFrame) -> pd.Series:
    """Heuristic growth estimation when no model available"""

    # Simple rule-based growth
    base = 100000

    if "priority" in df.columns:
        return pd.Series(base * df["priority"], index=df.index)

    return pd.Series([base] * len(df), index=df.index)
