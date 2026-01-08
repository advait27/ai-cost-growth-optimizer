"""
Train AI models for growth and risk prediction
"""

import argparse
import pandas as pd
from pathlib import Path
import sys

# Add src to path
src_path = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(src_path))

from cost_growth_optimizer.ai_layer.growth_model import GrowthPredictor
from cost_growth_optimizer.ai_layer.risk_model import RiskPredictor
from cost_growth_optimizer.ai_layer.features import engineer_features


def train_growth_model(df: pd.DataFrame, output_path: str):
    """Train and save growth prediction model"""
    
    # Engineer features
    df_engineered = engineer_features(df)
    
    # Train
    predictor = GrowthPredictor()
    
    feature_cols = [c for c in df_engineered.columns if c not in ["G", "id", "name", "description"]]
    
    print(f"Training growth model with {len(feature_cols)} features...")
    predictor.train(df_engineered, target_col="G", feature_cols=feature_cols)
    
    # Save
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    predictor.save_model(output_path)
    
    print(f"✅ Growth model saved to: {output_path}")


def train_risk_model(df: pd.DataFrame, output_path: str):
    """Train and save risk prediction model"""
    
    # Engineer features
    df_engineered = engineer_features(df)
    
    # Train
    predictor = RiskPredictor()
    
    feature_cols = [c for c in df_engineered.columns if c not in ["R", "id", "name", "description"]]
    
    print(f"Training risk model with {len(feature_cols)} features...")
    predictor.train(df_engineered, target_col="R", feature_cols=feature_cols)
    
    # Save
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    predictor.save_model(output_path)
    
    print(f"✅ Risk model saved to: {output_path}")


def main():
    parser = argparse.ArgumentParser(description="Train AI prediction models")
    parser.add_argument("--data", type=str, required=True, help="Training data CSV path")
    parser.add_argument(
        "--output_dir",
        type=str,
        default="src/cost_growth_optimizer/ai_layer/models",
        help="Output directory for models",
    )
    
    args = parser.parse_args()
    
    # Load data
    print(f"Loading training data from: {args.data}")
    df = pd.read_csv(args.data)
    
    print(f"Training  {len(df)} initiatives")
    
    # Train growth model
    growth_model_path = Path(args.output_dir) / "growth_model.pkl"
    train_growth_model(df, str(growth_model_path))
    
    # Train risk model
    risk_model_path = Path(args.output_dir) / "risk_model.pkl"
    train_risk_model(df, str(risk_model_path))
    
    print("\n🎉 Model training complete!")


if __name__ == "__main__":
    main()
