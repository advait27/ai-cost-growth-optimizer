"""
Page 4: Trade-off Analysis and Efficient Frontier
"""

import streamlit as st
import sys
from pathlib import Path
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

# Add src to path
src_path = Path(__file__).parent.parent.parent / "src"
sys.path.insert(0, str(src_path))

from cost_growth_optimizer.optimizer.scenarios import (
    compute_efficient_frontier,
    compute_pareto_frontier_growth_cost,
)

st.set_page_config(page_title="Trade-off Analysis", page_icon="📈", layout="wide")

st.title("📈 Trade-off Analysis")

# Check prerequisites
if st.session_state.initiatives_df is None:
    st.warning("⚠️ No data loaded.")
    st.stop()

if st.session_state.optimization_result is None:
    st.warning("⚠️ No optimization results available.")
    st.stop()

initiatives_df = st.session_state.initiatives_df
base_result = st.session_state.optimization_result
base_params = base_result.params

st.markdown("## Efficient Frontier Analysis")

st.info(
    """
    The efficient frontier shows the best achievable trade-offs between objectives.
    Each point represents an optimal solution under different constraints or weights.
    """
)

# Frontier type selection
frontier_type = st.radio(
    "Select frontier type:",
    ["Budget Sweep", "Growth vs Cost Trade-off"],
    horizontal=True,
)

if frontier_type == "Budget Sweep":
    st.markdown("### Budget Sensitivity Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        min_budget_pct = st.slider(
            "Min Budget (%)", 30, 90, 50, help="Percentage of base budget"
        )
        max_budget_pct = st.slider(
            "Max Budget (%)", 110, 200, 150, help="Percentage of base budget"
        )
    
    with col2:
        n_points = st.slider("Number of Points", 5, 20, 10)
    
    if st.button("Compute Frontier", type="primary"):
        with st.spinner("Computing efficient frontier..."):
            min_budget = base_params.budget * (min_budget_pct / 100)
            max_budget = base_params.budget * (max_budget_pct / 100)
            
            frontier_df = compute_efficient_frontier(
                initiatives_df,
                base_params,
                budget_range=(min_budget, max_budget),
                n_points=n_points,
            )
            
            if not frontier_df.empty:
                st.success(f"✅ Computed {len(frontier_df)} frontier points")
                
                # Visualize
                fig = go.Figure()
                
                fig.add_trace(
                    go.Scatter(
                        x=frontier_df["total_cost"],
                        y=frontier_df["total_growth"],
                        mode="lines+markers",
                        name="Efficient Frontier",
                        marker=dict(size=10, color="blue"),
                        line=dict(width=2),
                        hovertemplate="<b>Cost</b>: $%{x:,.0f}<br>"
                        + "<b>Growth</b>: $%{y:,.0f}<br>"
                        + "<extra></extra>",
                    )
                )
                
                # Highlight cur
