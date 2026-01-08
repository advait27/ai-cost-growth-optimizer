"""
Generate synthetic initiative portfolio data
"""

import argparse
import pandas as pd
import numpy as np
from pathlib import Path


def generate_synthetic_portfolio(n_initiatives: int = 20, seed: int = 42) -> pd.DataFrame:
    """
    Generate synthetic initiative portfolio
    
    Args:
        n_initiatives: Number of initiatives to generate
        seed: Random seed for reproducibility
    
    Returns:
        DataFrame with synthetic portfolio
    """
    
    np.random.seed(seed)
    
    categories = [
        "Digital Transformation",
        "Market Expansion",
        "Product Innovation",
        "Cost Reduction",
        "Process Optimization",
        "Infrastructure",
    ]
    
    df = pd.DataFrame(
        {
            "id": range(1, n_initiatives + 1),
            "name": [f"Initiative {i:02d}" for i in range(1, n_initiatives + 1)],
            "category": np.random.choice(categories, n_initiatives),
            "base_cost": np.random.uniform(50000, 300000, n_initiatives).round(2),
            "effort": np.random.uniform(2, 20, n_initiatives).round(1),
            "priority": np.random.uniform(1.0, 3.0, n_initiatives).round(2),
            "is_growth_initiative": np.random.choice([True, False], n_initiatives, p=[0.6, 0.4]),
            "description": [
                f"Strategic initiative focused on {np.random.choice(categories)}"
                for _ in range(n_initiatives)
            ],
        }
    )
    
    # Add predicted parameters (G, C, R, E, P)
    category_multiplier = {
        "Digital Transformation": 1.5,
        "Market Expansion": 1.8,
        "Product Innovation": 1.6,
        "Cost Reduction": 0.5,
        "Process Optimization": 0.7,
        "Infrastructure": 0.6,
    }
    
    base_growth = np.random.uniform(50000, 500000, n_initiatives)
    df["G"] = [
        base_growth[i] * category_multiplier[df.iloc[i]["category"]] * df.iloc[i]["priority"]
        for i in range(n_initiatives)
    ]
    
    df["C"] = df["base_cost"] * np.random.uniform(0.9, 1.2, n_initiatives)
    
    base_risk = np.random.uniform(0.2, 0.8, n_initiatives)
    df["R"] = [
        min(base_risk[i] + 0.2, 1.0) if df.iloc[i]["is_growth_initiative"] else base_risk[i]
        for i in range(n_initiatives)
    ]
    
    df["E"] = df["effort"]
    df["P"] = df["priority"]
    
    return df


def main():
    parser = argparse.ArgumentParser(description="Generate synthetic initiative portfolio")
    parser.add_argument("--output", type=str, default="data/synthetic_portfolio.csv", help="Output CSV path")
    parser.add_argument("--n_initiatives", type=int, default=20, help="Number of initiatives")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    
    args = parser.parse_args()
    
    # Generate data
    df = generate_synthetic_portfolio(n_initiatives=args.n_initiatives, seed=args.seed)
    
    # Save
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    df.to_csv(output_path, index=False)
    
    print(f"✅ Generated {len(df)} initiatives")
    print(f"📁 Saved to: {output_path}")
    print(f"\nSummary:")
    print(f"  Total Potential Growth: ${df['G'].sum():,.0f}")
    print(f"  Total Cost: ${df['C'].sum():,.0f}")
    print(f"  Avg Risk: {df['R'].mean():.2f}")
    print(f"  Growth Initiatives: {df['is_growth_initiative'].sum()}")
    print(f"  Categories: {', '.join(df['category'].unique())}")


if __name__ == "__main__":
    main()
