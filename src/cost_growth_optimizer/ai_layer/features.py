"""
Feature engineering for initiative prediction
"""

import pandas as pd
import numpy as np


def engineer_features(initiatives_df: pd.DataFrame) -> pd.DataFrame:
    """
    Engineer features from raw initiative data

    Args:
        initiatives_df: Raw initiative data with columns like
                       [name, category, base_cost, effort, priority, ...]

    Returns:
        DataFrame with engineered features for ML models
    """

    df = initiatives_df.copy()

    # Category encoding (dummy variables)
    if "category" in df.columns:
        category_dummies = pd.get_dummies(df["category"], prefix="cat")
        df = pd.concat([df, category_dummies], axis=1)

    # Cost-related features
    if "base_cost" in df.columns:
        df["cost_log"] = np.log1p(df["base_cost"])
        df["cost_per_effort"] = df["base_cost"] / (df["effort"] + 1)

    # Effort features
    if "effort" in df.columns:
        df["effort_squared"] = df["effort"] ** 2
        df["is_high_effort"] = (df["effort"] > df["effort"].median()).astype(int)

    # Priority features
    if "priority" in df.columns:
        df["priority_normalized"] = df["priority"] / df["priority"].max()

    # Strategic features
    if "is_growth_initiative" in df.columns:
        df["growth_flag"] = df["is_growth_initiative"].astype(int)

    # Interaction features
    if "priority" in df.columns and "effort" in df.columns:
        df["priority_effort_interaction"] = df["priority"] * df["effort"]

    return df


def create_synthetic_features(initiatives_df: pd.DataFrame, seed: int = 42) -> pd.DataFrame:
    """
    Create synthetic G, C, R, E, P for MVP when AI models are not trained

    Args:
        initiatives_df: Basic initiative data
        seed: Random seed

    Returns:
        DataFrame with predicted parameters
    """

    np.random.seed(seed)
    df = initiatives_df.copy()

    n = len(df)

    # Synthetic growth (G) - based on category and priority
    category_multiplier = {
        "Digital Transformation": 1.5,
        "Market Expansion": 1.8,
        "Product Innovation": 1.6,
        "Cost Reduction": 0.5,
        "Process Optimization": 0.7,
        "Infrastructure": 0.6,
    }

    # Predict Growth (G) using AI model if available, else heuristic
    from cost_growth_optimizer.ai_layer.growth_model import predict_growth
    
    # We need to make sure we don't pass the target "G" if it exists in input (data leakage or overwrite)
    # predict_growth handles feature engineering internally if needed
    import streamlit as st
    try:
        # Check if model exists before engineering features to save time? 
        # Actually predict_growth handles availability check internally.
        df["G"] = predict_growth(df).values
    except Exception as e:
        msg = f"⚠️ AI Model Prediction failed: {str(e)}. Using heuristic instead."
        print(msg)
        st.warning(msg)
        
        # Fallback heuristic (same as before)
        base_growth = np.random.uniform(50000, 500000, n)
        if "category" in df.columns and "priority" in df.columns:
            df["G"] = [
                base_growth[i]
                * category_multiplier.get(df.iloc[i]["category"], 1.0)
                * df.iloc[i]["priority"]
                for i in range(n)
            ]
        else:
            df["G"] = base_growth

    # Synthetic cost (C) - with some noise
    if "base_cost" in df.columns:
        df["C"] = df["base_cost"] * np.random.uniform(0.9, 1.2, n)
    else:
        df["C"] = np.random.uniform(50000, 300000, n)

    # Synthetic risk (R) - higher for growth initiatives
    base_risk = np.random.uniform(0.2, 0.8, n)
    if "is_growth_initiative" in df.columns:
        df["R"] = [
            min(base_risk[i] + 0.2, 1.0) if df.iloc[i]["is_growth_initiative"] else base_risk[i]
            for i in range(n)
        ]
    else:
        df["R"] = base_risk

    # Synthetic effort (E)
    if "effort" not in df.columns:
        df["E"] = np.random.uniform(2, 20, n)
    else:
        df["E"] = df["effort"]

    # Priority (P)
    if "priority" not in df.columns:
        df["P"] = np.random.uniform(1.0, 3.0, n)
    else:
        df["P"] = df["priority"]

    return df
