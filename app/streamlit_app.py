"""
Main Streamlit application entry point
"""

import streamlit as st
from pathlib import Path
import sys

# Add src to path
src_path = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(src_path))

st.set_page_config(
    page_title="Cost vs Growth Optimizer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS
st.markdown(
    """
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1f77b4;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Main page
st.markdown('<div class="main-header">AI Cost vs Growth Trade-off Optimizer</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="sub-header">Decision Intelligence Platform for Strategic Planning</div>',
    unsafe_allow_html=True,
)

# Initialize session state
if "initiatives_df" not in st.session_state:
    st.session_state.initiatives_df = None

if "optimization_result" not in st.session_state:
    st.session_state.optimization_result = None

if "scenarios_results" not in st.session_state:
    st.session_state.scenarios_results = []

# Welcome content
st.markdown("## Welcome")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("### 📥 Data Input")
    st.markdown("Upload or generate initiative portfolio data")
    if st.button("🚀 Start Optimization", type="primary", use_container_width=True):
        st.switch_page("pages/1_Data_Input.py")

with col2:
    st.markdown("### ⚙️ Optimization")
    st.markdown("Configure parameters and run optimization")
    if st.button("Go to Scenario Setup", use_container_width=True):
        st.switch_page("pages/2_Scenario_Setup.py")

with col3:
    st.markdown("### 📊 Results")
    st.markdown("View executive dashboards and insights")
    if st.button("Go to Executive View", use_container_width=True):
        st.switch_page("pages/3_Executive_View.py")

st.markdown("---")

# Features
st.markdown("## Key Features")

features_col1, features_col2 = st.columns(2)

with features_col1:
    st.markdown("**🎯 Portfolio Optimization**")
    st.markdown("Select optimal initiatives balancing growth, cost, and risk")
    
    st.markdown("**🤖 AI-Powered Predictions**")
    st.markdown("Predictive models for growth impact and risk assessment")
    
    st.markdown("**📈 Scenario Analysis**")
    st.markdown("Compare multiple strategic scenarios side-by-side")

with features_col2:
    st.markdown("**🎛️ Constraint Management**")
    st.markdown("Budget, resource capacity, and risk tolerance controls")
    
    st.markdown("**📊 Visual Analytics**")
    st.markdown("Interactive charts and Pareto frontier visualization")
    
    st.markdown("**🔍 Explainable Results**")
    st.markdown("Clear rationale for every recommendation")

st.markdown("---")

# Quick start guide
with st.expander("📖 Quick Start Guide"):
    st.markdown("""
    ### Getting Started in 3 Steps
    
    1. **Data Input**: Upload your initiative portfolio or generate synthetic data
       - Required columns: Initiative name, category, cost, effort, priority
       - AI models will predict growth impact and risk scores
    
    2. **Configure Scenario**: Set strategic parameters
       - Budget and resource constraints
       - Growth vs cost vs risk weights (α, β, γ)
       - Risk tolerance and strategic rules
    
    3. **Optimize & Analyze**: Run optimization and explore results
       - View selected initiatives and aggregate metrics
       - Analyze trade-offs with visual charts
       - Compare multiple scenarios
    
    ### Mathematical Foundation
    
    The optimizer solves a Mixed-Integer Linear Optimization problem:
    
    **Objective**: Maximize Σ (α·Gᵢ - β·Cᵢ - γ·Rᵢ)·Pᵢ·xᵢ
    
    Subject to:
    - Budget constraint: Σ Cᵢ·xᵢ ≤ B
    - Capacity constraint: Σ Eᵢ·xᵢ ≤ E_max
    - Risk constraint: Σ Rᵢ·xᵢ ≤ R_max
    - High-risk count: Σ Hᵢ·xᵢ ≤ K
    
    Where xᵢ ∈ {0,1} is the selection decision for initiative i.
    """)

st.markdown("---")

# Sidebar
with st.sidebar:
    st.markdown("### Navigation")
    st.markdown("Use the pages above to navigate through the application")
    
    st.markdown("### About")
    st.markdown("""
    **Version**: 0.1.0
    
    **Technology Stack**:
    - Optimization: Pyomo
    - AI/ML: LightGBM
    - UI: Streamlit
    - Visualization: Plotly
    """)
    
    st.markdown("### Support")
    st.markdown("[Documentation](https://github.com/yourusername/cost-growth-optimizer)")
    st.markdown("[Report Issue](https://github.com/yourusername/cost-growth-optimizer/issues)")
