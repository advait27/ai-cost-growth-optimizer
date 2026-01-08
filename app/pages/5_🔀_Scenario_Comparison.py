"""
Page 5: Scenario Comparison
"""

import streamlit as st
import sys
from pathlib import Path
import plotly.graph_objects as go
import pandas as pd

# Add src to path
src_path = Path(__file__).parent.parent.parent / "src"
sys.path.insert(0, str(src_path))

from cost_growth_optimizer.simulation.comparator import (
    compare_scenarios,
    compute_scenario_delta,
    identify_switched_initiatives,
)

st.set_page_config(page_title="Scenario Comparison", page_icon="🔀", layout="wide")

st.title("🔀 Scenario Comparison")

# Check prerequisites
if st.session_state.initiatives_df is None:
    st.warning("⚠️ No data loaded.")
    st.stop()

initiatives_df = st.session_state.initiatives_df

st.markdown("## Compare Multiple Scenarios")

st.info(
    """
    Compare optimization results across different scenarios to understand the impact of 
    changing parameters, constraints, or strategic priorities.
    """
)

# Manage scenarios
st.markdown("### Saved Scenarios")

if "scenarios_results" not in st.session_state:
    st.session_state.scenarios_results = []

# Add current result to scenarios
if st.session_state.optimization_result is not None:
    current_result = st.session_state.optimization_result
    
    # Check if already in list
    existing_labels = [r.scenario_label for r in st.session_state.scenarios_results]
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        if current_result.scenario_label not in existing_labels:
            st.success(f"Current scenario: **{current_result.scenario_label}**")
        else:
            st.info(f"Current scenario **{current_result.scenario_label}** is already saved")
    
    with col2:
        if st.button("💾 Save Current Scenario"):
            if current_result.scenario_label not in existing_labels:
                st.session_state.scenarios_results.append(current_result)
                st.success("Scenario saved!")
                st.rerun()
            else:
                st.warning("Scenario already saved")

# Display saved scenarios
if len(st.session_state.scenarios_results) > 0:
    st.markdown(f"**{len(st.session_state.scenarios_results)} scenarios saved**")
    
    scenario_names = [r.scenario_label for r in st.session_state.scenarios_results]
    st.write(", ".join(scenario_names))
    
    if st.button("🗑️ Clear All Scenarios"):
        st.session_state.scenarios_results = []
        st.rerun()

else:
    st.warning("No scenarios saved yet. Run optimization and save scenarios to compare.")
    st.stop()

st.markdown("---")

# Comparison table
st.markdown("## Comparison Table")

if len(st.session_state.scenarios_results) >= 2:
    comparison_df = compare_scenarios(st.session_state.scenarios_results)
    
    st.dataframe(
        comparison_df.style.format(
            {
                "Total Growth": "${:,.0f}",
                "Total Cost": "${:,.0f}",
                "Total Risk": "{:.1f}",
                "Budget Used (%)": "{:.1f}%",
                "Effort Used (%)": "{:.1f}%",
                "Risk Used (%)": "{:.1f}%",
                "Objective Value": "{:.2f}",
                "Solve Time (s)": "{:.2f}",
            }
        ),
        use_container_width=True,
        height=300,
    )
    
    # Download comparison
    csv = comparison_df.to_csv(index=False)
    st.download_button(
        label="Download Comparison Table (CSV)",
        data=csv,
        file_name="scenario_comparison.csv",
        mime="text/csv",
    )

else:
    st.info("At least 2 scenarios needed for comparison")
    st.stop()

st.markdown("---")

# Visual comparison
st.markdown("## Visual Comparison")

viz_type = st.radio(
    "Select visualization:",
    ["Bar Chart Comparison", "Radar Chart", "Scatter Plot"],
    horizontal=True,
)

if viz_type == "Bar Chart Comparison":
    metric_to_compare = st.selectbox(
        "Select metric:",
        ["Total Growth", "Total Cost", "Total Risk", "Selected Initiatives", "Objective Value"],
    )
    
    # Prepare data
    scenarios = [r.scenario_label for r in st.session_state.scenarios_results]
    
    if metric_to_compare == "Total Growth":
        values = [r.total_growth for r in st.session_state.scenarios_results]
    elif metric_to_compare == "Total Cost":
        values = [r.total_cost for r in st.session_state.scenarios_results]
    elif metric_to_compare == "Total Risk":
        values = [r.total_risk for r in st.session_state.scenarios_results]
    elif metric_to_compare == "Selected Initiatives":
        values = [r.num_selected for r in st.session_state.scenarios_results]
    else:
        values = [r.objective_value for r in st.session_state.scenarios_results]
    
    fig = go.Figure(
        data=[
            go.Bar(
                x=scenarios,
                y=values,
                marker_color="steelblue",
                text=values,
                texttemplate="%{text:,.0f}" if metric_to_compare != "Objective Value" else "%{text:.2f}",
                textposition="outside",
            )
        ]
    )
    
    fig.update_layout(
        title=f"Comparison: {metric_to_compare}",
        xaxis_title="Scenario",
        yaxis_title=metric_to_compare,
        height=400,
    )
    
    st.plotly_chart(fig, use_container_width=True)

elif viz_type == "Radar Chart":
    # Normalize metrics for radar chart
    scenarios = [r.scenario_label for r in st.session_state.scenarios_results]
    
    # Get max values for normalization
    max_growth = max([r.total_growth for r in st.session_state.scenarios_results])
    max_cost = max([r.total_cost for r in st.session_state.scenarios_results])
    max_risk = max([r.total_risk for r in st.session_state.scenarios_results])
    max_selected = max([r.num_selected for r in st.session_state.scenarios_results])
    
    fig = go.Figure()
    
    categories = ["Growth", "Cost Efficiency", "Risk Control", "Portfolio Size", "Objective Value"]
    
    for result in st.session_state.scenarios_results:
        # Normalize values (invert cost and risk so higher is better)
        values = [
            result.total_growth / max_growth * 100,
            (1 - result.total_cost / max_cost) * 100,  # Invert: lower cost = better
            (1 - result.total_risk / max_risk) * 100,  # Invert: lower risk = better
            result.num_selected / max_selected * 100,
            result.objective_value / max([r.objective_value for r in st.session_state.scenarios_results]) * 100,
        ]
        
        fig.add_trace(
            go.Scatterpolar(r=values, theta=categories, fill="toself", name=result.scenario_label)
        )
    
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
        title="Multi-Dimensional Scenario Comparison",
        height=500,
    )
    
    st.plotly_chart(fig, use_container_width=True)

else:  # Scatter Plot
    st.markdown("### Growth vs Cost Trade-off")
    
    scenarios = [r.scenario_label for r in st.session_state.scenarios_results]
    costs = [r.total_cost for r in st.session_state.scenarios_results]
    growths = [r.total_growth for r in st.session_state.scenarios_results]
    risks = [r.total_risk for r in st.session_state.scenarios_results]
    
    fig = go.Figure()
    
    fig.add_trace(
        go.Scatter(
            x=costs,
            y=growths,
            mode="markers+text",
            marker=dict(size=15, color=risks, colorscale="Reds", showscale=True, colorbar=dict(title="Risk")),
            text=scenarios,
            textposition="top center",
            hovertemplate="<b>%{text}</b><br>"
            + "Cost: $%{x:,.0f}<br>"
            + "Growth: $%{y:,.0f}<br>"
            + "<extra></extra>",
        )
    )
    
    fig.update_layout(
        title="Scenario Trade-off: Growth vs Cost (sized by Risk)",
        xaxis_title="Total Cost ($)",
        yaxis_title="Total Growth ($)",
        height=500,
    )
    
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# Detailed pairwise comparison
st.markdown("## Pairwise Detailed Comparison")

col1, col2 = st.columns(2)

scenario_labels = [r.scenario_label for r in st.session_state.scenarios_results]

with col1:
    baseline_label = st.selectbox("Baseline Scenario:", scenario_labels, index=0)

with col2:
    alternative_label = st.selectbox(
        "Alternative Scenario:", scenario_labels, index=min(1, len(scenario_labels) - 1)
    )

if baseline_label != alternative_label:
    baseline = next(r for r in st.session_state.scenarios_results if r.scenario_label == baseline_label)
    alternative = next(r for r in st.session_state.scenarios_results if r.scenario_label == alternative_label)
    
    # Delta table
    st.markdown("### Metric Differences")
    
    delta_df = compute_scenario_delta(baseline, alternative)
    
    st.dataframe(
        delta_df.style.format(
            {
                "Baseline": "{:,.0f}",
                "Alternative": "{:,.0f}",
                "Absolute Difference": "{:+,.0f}",
                "Relative Difference (%)": "{:+.1f}%",
            }
        ),
        use_container_width=True,
    )
    
    # Initiative switches
    st.markdown("### Initiative Changes")
    
    switches = identify_switched_initiatives(baseline, alternative)
    
    switch_col1, switch_col2, switch_col3 = st.columns(3)
    
    with switch_col1:
        st.metric("Added Initiatives", len(switches["added"]))
        if switches["added"]:
            added_names = initiatives_df[initiatives_df["id"].isin(switches["added"])]["name"].tolist()
            st.write(", ".join(added_names[:5]))
            if len(added_names) > 5:
                st.caption(f"...and {len(added_names) - 5} more")
    
    with switch_col2:
        st.metric("Removed Initiatives", len(switches["removed"]))
        if switches["removed"]:
            removed_names = initiatives_df[initiatives_df["id"].isin(switches["removed"])]["name"].tolist()
            st.write(", ".join(removed_names[:5]))
            if len(removed_names) > 5:
                st.caption(f"...and {len(removed_names) - 5} more")
    
    with switch_col3:
        st.metric("Unchanged Initiatives", len(switches["unchanged"]))
    
    # Parameter comparison
    with st.expander("🔍 Parameter Comparison"):
        param_comparison = pd.DataFrame(
            {
                "Parameter": [
                    "Budget",
                    "Max Effort",
                    "Max Risk",
                    "Alpha (α)",
                    "Beta (β)",
                    "Gamma (γ)",
                ],
                baseline_label: [
                    f"${baseline.params.budget:,.0f}",
                    f"{baseline.params.max_effort:.0f}",
                    f"{baseline.params.max_risk:.0f}",
                    f"{baseline.params.alpha:.2f}",
                    f"{baseline.params.beta:.2f}",
                    f"{baseline.params.gamma:.2f}",
                ],
                alternative_label: [
                    f"${alternative.params.budget:,.0f}",
                    f"{alternative.params.max_effort:.0f}",
                    f"{alternative.params.max_risk:.0f}",
                    f"{alternative.params.alpha:.2f}",
                    f"{alternative.params.beta:.2f}",
                    f"{alternative.params.gamma:.2f}",
                ],
            }
        )
        
        st.dataframe(param_comparison, use_container_width=True)

else:
    st.info("Select different scenarios to compare")

# Sidebar
with st.sidebar:
    st.markdown("### Comparison Tips")
    
    st.markdown("""
    **Interpreting Results**:
    - Higher objective value = better overall solution
    - Trade-offs are inevitable
    - Look for scenarios that align with strategic priorities
    
    **Key Questions**:
    - Does extra budget yield proportional growth?
    - What's the cost of reducing risk?
    - Which initiatives are most sensitive to parameter changes?
    """)
