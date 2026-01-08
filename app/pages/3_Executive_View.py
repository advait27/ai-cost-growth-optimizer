"""
Page 3: Executive Dashboard
"""

import streamlit as st
import sys
from pathlib import Path
import plotly.express as px
import plotly.graph_objects as go

# Add src and project root to path
current_file = Path(__file__)
project_root = current_file.parent.parent.parent
src_path = project_root / "src"

sys.path.insert(0, str(src_path))
sys.path.insert(0, str(project_root))

st.set_page_config(page_title="Executive View", page_icon="📊", layout="wide")

st.title("📊 Executive Dashboard")

# Check if optimization result exists
if st.session_state.get("optimization_result") is None:
    st.warning("⚠️ No optimization results available. Please run optimization first.")
    if st.button("Go to Scenario Setup"):
        st.switch_page("pages/2_Scenario_Setup.py")
    st.stop()

result = st.session_state.optimization_result

# --- Chat Integration ---
from app.components.chat import render_chat_widget

with st.sidebar:
    st.markdown("---")
    render_chat_widget(optimization_result=result)
# ------------------------


# Header KPIs
st.markdown("## Key Performance Indicators")

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric(
        "Selected Initiatives",
        result.num_selected,
        help="Number of initiatives in optimal portfolio",
    )

with col2:
    st.metric(
        "Total Growth Impact",
        f"${result.total_growth:,.0f}",
        help="Expected revenue uplift from selected initiatives",
    )

with col3:
    st.metric(
        "Total Cost",
        f"${result.total_cost:,.0f}",
        delta=f"{result.budget_utilization*100:.1f}% of budget",
        help="Total cost of selected initiatives",
    )

with col4:
    st.metric(
        "Portfolio Risk",
        f"{result.total_risk:.1f}",
        delta=f"{result.risk_utilization*100:.1f}% of max",
        help="Aggregate risk score",
    )

with col5:
    st.metric(
        "High-Risk Count",
        result.num_high_risk,
        help="Number of high-risk initiatives selected",
    )

st.markdown("---")

# Resource Utilization
st.markdown("## Resource Utilization")

util_col1, util_col2, util_col3 = st.columns(3)

with util_col1:
    st.markdown("**Budget Utilization**")
    st.progress(result.budget_utilization)
    st.caption(f"{result.budget_utilization*100:.1f}% used")

with util_col2:
    st.markdown("**Effort Utilization**")
    st.progress(result.effort_utilization)
    st.caption(f"{result.effort_utilization*100:.1f}% used")

with util_col3:
    st.markdown("**Risk Utilization**")
    st.progress(result.risk_utilization)
    st.caption(f"{result.risk_utilization*100:.1f}% used")

st.markdown("---")

# Selected Initiatives Table
st.markdown("## Selected Initiatives")

if result.selected_initiatives_df is not None and len(result.selected_initiatives_df) > 0:
    display_df = result.selected_initiatives_df[
        ["id", "name", "category", "G", "C", "R", "E", "P", "is_growth_initiative"]
    ].copy()
    
    display_df.columns = [
        "ID",
        "Name",
        "Category",
        "Growth ($)",
        "Cost ($)",
        "Risk",
        "Effort",
        "Priority",
        "Growth Initiative",
    ]
    
    # Format columns
    display_df["Growth ($)"] = display_df["Growth ($)"].apply(lambda x: f"${x:,.0f}")
    display_df["Cost ($)"] = display_df["Cost ($)"].apply(lambda x: f"${x:,.0f}")
    display_df["Risk"] = display_df["Risk"].apply(lambda x: f"{x:.2f}")
    display_df["Effort"] = display_df["Effort"].apply(lambda x: f"{x:.1f}")
    display_df["Priority"] = display_df["Priority"].apply(lambda x: f"{x:.2f}")
    
    st.dataframe(display_df, use_container_width=True, height=400)
    
    # Download button
    csv = result.selected_initiatives_df.to_csv(index=False)
    st.download_button(
        label="Download Selected Initiatives (CSV)",
        data=csv,
        file_name=f"selected_initiatives_{result.scenario_label}.csv",
        mime="text/csv",
    )

else:
    st.info("No initiatives selected in this scenario")

st.markdown("---")

# Visualizations
st.markdown("## Portfolio Analysis")

viz_col1, viz_col2 = st.columns(2)

with viz_col1:
    st.markdown("### Growth vs Cost by Initiative")
    
    if result.selected_initiatives_df is not None and len(result.selected_initiatives_df) > 0:
        fig = px.scatter(
            result.selected_initiatives_df,
            x="C",
            y="G",
            size="P",
            color="category",
            hover_data=["name", "R"],
            labels={"C": "Cost ($)", "G": "Growth ($)", "P": "Priority"},
            title="Selected Initiatives: Growth vs Cost",
        )
        
        fig.update_traces(marker=dict(line=dict(width=1, color="DarkSlateGrey")))
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No data to visualize")

with viz_col2:
    st.markdown("### Risk Distribution by Category")
    
    if result.selected_initiatives_df is not None and len(result.selected_initiatives_df) > 0:
        fig = px.box(
            result.selected_initiatives_df,
            x="category",
            y="R",
            color="category",
            labels={"R": "Risk Score", "category": "Category"},
            title="Risk Distribution Across Categories",
        )
        
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No data to visualize")

# Category breakdown
st.markdown("### Breakdown by Category")

if result.selected_initiatives_df is not None and len(result.selected_initiatives_df) > 0:
    category_summary = (
        result.selected_initiatives_df.groupby("category")
        .agg({"id": "count", "G": "sum", "C": "sum", "R": "mean"})
        .reset_index()
    )
    
    category_summary.columns = ["Category", "Count", "Total Growth", "Total Cost", "Avg Risk"]
    
    category_summary["Total Growth"] = category_summary["Total Growth"].apply(
        lambda x: f"${x:,.0f}"
    )
    category_summary["Total Cost"] = category_summary["Total Cost"].apply(lambda x: f"${x:,.0f}")
    category_summary["Avg Risk"] = category_summary["Avg Risk"].apply(lambda x: f"{x:.2f}")
    
    st.dataframe(category_summary, use_container_width=True)

st.markdown("---")

# Scenario details
with st.expander("🔍 Scenario Details"):
    st.markdown("### Optimization Parameters")
    
    params = result.params
    
    details_col1, details_col2 = st.columns(2)
    
    with details_col1:
        st.markdown(f"""
        **Scenario**: {result.scenario_label}
        
        **Objective Weights**:
        - Growth (α): {params.alpha}
        - Cost (β): {params.beta}
        - Risk (γ): {params.gamma}
        """)
    
    with details_col2:
        st.markdown(f"""
        **Constraints**:
        - Budget: ${params.budget:,.0f}
        - Max Risk: {params.max_risk}
        - Max Effort: {params.max_effort}
        """)

