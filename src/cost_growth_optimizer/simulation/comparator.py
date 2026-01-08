"""
Scenario comparison utilities
"""

import pandas as pd
from typing import List
from cost_growth_optimizer.optimizer.data_models import OptimizationResult


def compare_scenarios(results: List[OptimizationResult]) -> pd.DataFrame:
    """
    Create detailed comparison table from multiple results

    Args:
        results: List of OptimizationResult objects

    Returns:
        Comparison DataFrame
    """

    comparison_data = []

    for result in results:
        comparison_data.append(
            {
                "Scenario": result.scenario_label,
                "Status": result.status,
                "Selected Initiatives": result.num_selected,
                "Total Growth": result.total_growth,
                "Total Cost": result.total_cost,
                "Total Risk": result.total_risk,
                "High Risk Count": result.num_high_risk,
                "Budget Used (%)": result.budget_utilization * 100,
                "Effort Used (%)": result.effort_utilization * 100,
                "Risk Used (%)": result.risk_utilization * 100,
                "Objective Value": result.objective_value,
                "Solve Time (s)": result.solve_time,
            }
        )

    return pd.DataFrame(comparison_data)


def compute_scenario_delta(
    baseline: OptimizationResult, alternative: OptimizationResult
) -> pd.DataFrame:
    """
    Compute delta between baseline and alternative scenario

    Args:
        baseline: Baseline result
        alternative: Alternative result

    Returns:
        DataFrame with absolute and relative differences
    """

    metrics = {
        "Total Growth": ("total_growth", baseline.total_growth, alternative.total_growth),
        "Total Cost": ("total_cost", baseline.total_cost, alternative.total_cost),
        "Total Risk": ("total_risk", baseline.total_risk, alternative.total_risk),
        "Initiatives": ("num_selected", baseline.num_selected, alternative.num_selected),
    }

    delta_data = []

    for metric_name, (attr, base_val, alt_val) in metrics.items():
        abs_diff = alt_val - base_val
        rel_diff = ((alt_val - base_val) / base_val * 100) if base_val != 0 else 0

        delta_data.append(
            {
                "Metric": metric_name,
                "Baseline": base_val,
                "Alternative": alt_val,
                "Absolute Difference": abs_diff,
                "Relative Difference (%)": rel_diff,
            }
        )

    return pd.DataFrame(delta_data)


def identify_switched_initiatives(
    baseline: OptimizationResult, alternative: OptimizationResult
) -> dict:
    """
    Identify initiatives that switched selection status

    Returns:
        Dict with 'added', 'removed', 'unchanged' initiative IDs
    """

    baseline_set = set(baseline.selected_initiative_ids)
    alternative_set = set(alternative.selected_initiative_ids)

    return {
        "added": list(alternative_set - baseline_set),
        "removed": list(baseline_set - alternative_set),
        "unchanged": list(baseline_set & alternative_set),
    }
