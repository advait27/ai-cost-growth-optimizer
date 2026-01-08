"""
Run batch scenario optimization from configuration file
"""

import argparse
import pandas as pd
import yaml
from pathlib import Path
import sys

# Add src to path
src_path = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(src_path))

from cost_growth_optimizer.simulation.runner import run_batch_scenarios


def main():
    parser = argparse.ArgumentParser(description="Run batch scenario optimization")
    parser.add_argument("--data", type=str, required=True, help="Initiatives CSV path")
    parser.add_argument(
        "--scenarios",
        type=str,
        default="configs/scenarios.yaml",
        help="Scenarios configuration YAML",
    )
    parser.add_argument("--output", type=str, default="outputs/batch_results.csv", help="Output CSV path")
    parser.add_argument("--solver", type=str, default="glpk", help="Solver to use")
    
    args = parser.parse_args()
    
    # Load data
    print(f"Loading initiatives from: {args.data}")
    initiatives_df = pd.read_csv(args.data)
    print(f"Loaded {len(initiatives_df)} initiatives")
    
    # Load scenarios
    print(f"Loading scenarios from: {args.scenarios}")
    with open(args.scenarios, "r") as f:
        scenarios_config = yaml.safe_load(f)
    
    scenarios = [s["params"] for s in scenarios_config["scenarios"]]
    
    # Add labels
    for i, scenario in enumerate(scenarios):
        if "label" not in scenario:
            scenario["label"] = scenarios_config["scenarios"][i]["name"]
    
    print(f"Running {len(scenarios)} scenarios...")
    
    # Run batch
    results_df = run_batch_scenarios(initiatives_df, scenarios, solver_name=args.solver)
    
    # Save results
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    results_df.to_csv(output_path, index=False)
    
    print(f"\n✅ Batch optimization complete!")
    print(f"📁 Results saved to: {output_path}")
    print(f"\nSummary:")
    print(results_df[["Scenario", "Status", "Total Growth", "Total Cost", "Initiatives Selected"]])


if __name__ == "__main__":
    main()
