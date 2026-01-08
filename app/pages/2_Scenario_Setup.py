"""
Page 2: Scenario Setup and Optimization
"""

import streamlit as st
import sys
from pathlib import Path

# Add src to path
src_path = Path(__file__).parent.parent.parent / "src"
sys.path.insert(0, str(src_path))

from cost_growth_optimizer.optimizer.data_models import StrategyParams
from cost_growth_optimizer.optimizer.solver import solve_optimization
import yaml

st.set_page_config(page_title="Scenario Setup", page_icon="⚙️", layout="wide")

st.title("⚙️ Scenario Configuration & Optimization")

# Check if data is loaded
initiatives_df = st.session_state.get("initiatives_df")

if initiatives_df is None:
    st.warning("⚠️ No data loaded. Please go to Data Input page first.")
    if st.button("Go to Data Input"):
        st.switch_page("pages/1_Data_Input.py")
    st.stop()

initiatives_df = st.session_state.initiatives_df

st.success(f"✅ Working with {len(initiatives_df)} initiatives")

# Load default config
config_path = Path(__file__).parent.parent.parent / "configs" / "default_params.yaml"
with open(config_path, "r") as f:
    default_config = yaml.safe_load(f)

# Scenario selection
st.markdown("## Scenario Configuration")

scenario_type = st.radio(
    "Choose scenario type:",
    ["Custom", "Pre-defined Template"],
    horizontal=True,
)

if scenario_type == "Pre-defined Template":
    # Load scenario templates
    scenarios_config_path = Path(__file__).parent.parent.parent / "configs" / "scenarios.yaml"
    with open(scenarios_config_path, "r") as f:
        scenarios_config = yaml.safe_load(f)
    
    scenario_names = [s["name"] for s in scenarios_config["scenarios"]]
    selected_scenario = st.selectbox("Select scenario template:", scenario_names)
    
    # Get selected scenario params
    scenario_data = next(s for s in scenarios_config["scenarios"] if s["name"] == selected_scenario)
    st.info(f"**Description**: {scenario_data['description']}")
    
    params_dict = scenario_data["params"]
    params_dict["label"] = selected_scenario
    
    # Allow parameter overrides
    with st.expander("Override Parameters"):
        col1, col2 = st.columns(2)
        
        with col1:
            params_dict["budget"] = st.number_input(
                "Budget", value=float(params_dict["budget"]), step=10000.0
            )
            params_dict["max_effort"] = st.number_input(
                "Max Effort", value=100.0, step=5.0
            )
            params_dict["max_risk"] = st.number_input(
                "Max Risk", value=float(params_dict["max_risk"]), step=5.0
            )
        
        with col2:
            params_dict["alpha"] = st.number_input(
                "Growth Weight (α)", value=float(params_dict["alpha"]), step=0.1
            )
            params_dict["beta"] = st.number_input(
                "Cost Weight (β)", value=float(params_dict["beta"]), step=0.1
            )
            params_dict["gamma"] = st.number_input(
                "Risk Weight (γ)", value=float(params_dict["gamma"]), step=0.1
            )

else:  # Custom
    st.markdown("### Configure Parameters")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**Constraints**")
        budget = st.number_input(
            "Total Budget ($)",
            value=float(default_config["optimization"]["budget"]),
            step=10000.0,
            help="Maximum total cost allowed",
        )
        
        max_effort = st.number_input(
            "Max Effort (person-months)",
            value=float(default_config["optimization"]["max_effort"]),
            step=5.0,
            help="Maximum resource capacity",
        )
        
        max_risk = st.number_input(
            "Max Portfolio Risk",
            value=float(default_config["optimization"]["max_risk"]),
            step=5.0,
            help="Maximum acceptable total risk",
        )
        
        max_high_risk_count = st.number_input(
            "Max High-Risk Initiatives",
            value=default_config["optimization"]["max_high_risk_count"],
            step=1,
            help="Maximum number of high-risk initiatives",
        )
    
    with col2:
        st.markdown("**Objective Weights**")
        
        alpha = st.slider(
            "Growth Weight (α)",
            0.0,
            2.0,
            float(default_config["optimization"]["alpha"]),
            0.1,
            help="Higher = prioritize growth",
        )
        
        beta = st.slider(
            "Cost Weight (β)",
            0.0,
            2.0,
            float(default_config["optimization"]["beta"]),
            0.1,
            help="Higher = more cost-sensitive",
        )
        
        gamma = st.slider(
            "Risk Weight (γ)",
            0.0,
            2.0,
            float(default_config["optimization"]["gamma"]),
            0.1,
            help="Higher = more risk-averse",
        )
    
    with col3:
        st.markdown("**Strategic Rules**")
        
        risk_threshold = st.slider(
            "High-Risk Threshold",
            0.0,
            1.0,
            float(default_config["optimization"]["risk_threshold"]),
            0.05,
            help="Risk score threshold for 'high risk' classification",
        )
        
        min_growth_initiatives = st.number_input(
            "Min Growth Initiatives",
            value=default_config["optimization"]["min_growth_initiatives"],
            step=1,
            help="Minimum number of growth initiatives to select",
        )
        
        scenario_label = st.text_input("Scenario Name", value="Custom Scenario")
    
    params_dict = {
        "budget": budget,
        "max_effort": max_effort,
        "max_risk": max_risk,
        "max_high_risk_count": max_high_risk_count,
        "risk_threshold": risk_threshold,
        "min_growth_initiatives": min_growth_initiatives,
        "alpha": alpha,
        "beta": beta,
        "gamma": gamma,
        "label": scenario_label,
    }

# Objective function preview
st.markdown("---")
st.markdown("### Objective Function")

st.latex(
    r"\text{Maximize: } \sum_{i} \left( \alpha \cdot G_i - \beta \cdot C_i - \gamma \cdot R_i \right) \cdot P_i \cdot x_i"
)

st.markdown(f"""
Current weights:
- **α (Growth)** = {params_dict['alpha']} → Higher growth initiatives are favored
- **β (Cost)** = {params_dict['beta']} → Cost efficiency is {'highly' if params_dict['beta'] > 1 else 'moderately'} important
- **γ (Risk)** = {params_dict['gamma']} → Risk aversion is {'high' if params_dict['gamma'] > 0.5 else 'moderate'}
""")

# Run optimization
st.markdown("---")
st.markdown("## Run Optimization")

col_btn1, col_btn2, col_btn3 = st.columns([1, 1, 2])

with col_btn1:
    solver_name = st.selectbox("Solver", ["glpk", "cbc"], index=0)

with col_btn2:
    time_limit = st.number_input("Time Limit (s)", value=30, step=5)

with col_btn3:
    if st.button("🚀 Run Optimization", type="primary", use_container_width=True):
        with st.spinner("Solving optimization problem..."):
            try:
                # Create params object
                params = StrategyParams(**params_dict)
                
                # Solve
                result = solve_optimization(
                    initiatives_df,
                    params,
                    solver_name=solver_name,
                    time_limit=time_limit,
                )
                
                # Store in session state
                st.session_state.optimization_result = result
                
                if result.status in ["optimal", "feasible"]:
                    st.success(f"✅ Optimization completed: {result.status.upper()}")
                    
                    # Quick summary
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        st.metric("Selected Initiatives", result.num_selected)
                    
                    with col2:
                        st.metric("Total Growth", f"${result.total_growth:,.0f}")
                    
                    with col3:
                        st.metric("Total Cost", f"${result.total_cost:,.0f}")
                    
                    with col4:
                        st.metric("Total Risk", f"{result.total_risk:.1f}")
                    
                    st.markdown("---")
                    
                    # Navigation
                    if st.button("➡️ View Executive Dashboard", type="primary", use_container_width=True):
                        st.switch_page("pages/3_Executive_View.py")
                
                else:
                    st.error(f"❌ Optimization failed: {result.status}")
                    st.warning("Try relaxing constraints (increase budget, max_risk, etc.)")
            
            except Exception as e:
                st.error(f"Error during optimization: {e}")
                import traceback
                st.code(traceback.format_exc())

# Sidebar
with st.sidebar:
    st.markdown("### Parameter Guide")
    
    st.markdown("""
    **Weights (α, β, γ)**:
    - Set to 0 to ignore that dimension
    - Higher values = more importance
    - Typical ranges: 0.2 - 2.0
    
    **Constraints**:
    - Budget: Hard limit on total cost
    - Effort: Resource capacity constraint
    - Risk: Acceptable portfolio risk
    
    **Strategic Rules**:
    - High-risk threshold: Classify risky initiatives
    - Min growth initiatives: Ensure growth focus
    """)
    
    st.markdown("### Tips")
    st.markdown("""
    - Start with balanced weights (α=1, β=0.5, γ=0.3)
    - If no solution found, relax constraints
    - Compare multiple scenarios for insights
    """)
