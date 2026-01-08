"""
Page 1: Data Input
"""

import streamlit as st
import pandas as pd
import sys
from pathlib import Path

# Add src to path
src_path = Path(__file__).parent.parent.parent / "src"
sys.path.insert(0, str(src_path))

from cost_growth_optimizer.ai_layer.features import create_synthetic_features

st.set_page_config(page_title="Data Input", page_icon="📥", layout="wide")

st.title("📥 Data Input")
st.markdown("Upload initiative portfolio data or generate synthetic data for testing")

# Data source selection
data_source = st.radio(
    "Choose data source:",
    ["Upload CSV/Excel", "Generate Synthetic Data", "Use Sample Data"],
    horizontal=True,
)

initiatives_df = None

if data_source == "Upload CSV/Excel":
    st.markdown("### Upload File")
    
    uploaded_file = st.file_uploader(
        "Upload initiatives data (CSV or Excel)",
        type=["csv", "xlsx", "xls"],
        help="File should contain columns: id, name, category, base_cost, effort, priority, is_growth_initiative"
    )
    
    if uploaded_file:
        try:
            if uploaded_file.name.endswith(".csv"):
                raw_df = pd.read_csv(uploaded_file)
            else:
                raw_df = pd.read_excel(uploaded_file)
                
            # --- Validation Step ---
            from cost_growth_optimizer.utils.validators import validate_initiatives_df
            
            validation_result = validate_initiatives_df(raw_df)
            
            if validation_result["valid"]:
                initiatives_df = validation_result["clean_df"]
                st.success(f"✅ Loaded {len(initiatives_df)} initiatives successfully")
            else:
                st.error("❌ Data Validation Failed")
                st.warning("Please fix the following errors in your data file:")
                
                # Show errors in a nice expander
                with st.expander("View Error Details", expanded=True):
                    for err in validation_result["errors"]:
                        st.markdown(f"- {err}")
                
                # Show required format
                st.info("Required columns: id, name, category, base_cost, effort, priority, is_growth_initiative")

        except Exception as e:
            st.error(f"Error processing file: {e}")

elif data_source == "Generate Synthetic Data":
    st.markdown("### Generate Synthetic Portfolio")
    
    col1, col2 = st.columns(2)
    
    with col1:
        n_initiatives = st.slider("Number of initiatives", 5, 50, 20)
        seed = st.number_input("Random seed", value=42, help="For reproducibility")
    
    with col2:
        categories = st.multiselect(
            "Categories to include",
            [
                "Digital Transformation",
                "Market Expansion",
                "Product Innovation",
                "Cost Reduction",
                "Process Optimization",
                "Infrastructure",
            ],
            default=[
                "Digital Transformation",
                "Market Expansion",
                "Product Innovation",
                "Cost Reduction",
            ],
        )
    
    if st.button("Generate Portfolio", type="primary"):
        # Generate synthetic data
        import numpy as np
        
        np.random.seed(seed)
        
        initiatives_df = pd.DataFrame({
            "id": range(1, n_initiatives + 1),
            "name": [f"Initiative {i}" for i in range(1, n_initiatives + 1)],
            "category": np.random.choice(categories, n_initiatives),
            "base_cost": np.random.uniform(50000, 300000, n_initiatives),
            "effort": np.random.uniform(2, 20, n_initiatives),
            "priority": np.random.uniform(1.0, 3.0, n_initiatives),
            "is_growth_initiative": np.random.choice([True, False], n_initiatives, p=[0.6, 0.4]),
        })
        
        st.success(f"✅ Generated {n_initiatives} synthetic initiatives")

elif data_source == "Use Sample Data":
    st.markdown("### Sample Portfolio")
    
    # Load sample data
    sample_path = Path(__file__).parent.parent.parent / "data" / "synthetic_portfolio.csv"
    
    if sample_path.exists():
        initiatives_df = pd.read_csv(sample_path)
        st.success(f"✅ Loaded sample data with {len(initiatives_df)} initiatives")
    else:
        st.warning("Sample data file not found. Generating temporary sample...")
        
        # Generate temporary sample
        import numpy as np
        np.random.seed(42)
        
        initiatives_df = pd.DataFrame({
            "id": range(1, 21),
            "name": [f"Initiative {i}" for i in range(1, 21)],
            "category": np.random.choice(
                ["Digital Transformation", "Market Expansion", "Product Innovation", "Cost Reduction"],
                20
            ),
            "base_cost": np.random.uniform(50000, 300000, 20),
            "effort": np.random.uniform(2, 20, 20),
            "priority": np.random.uniform(1.0, 3.0, 20),
            "is_growth_initiative": np.random.choice([True, False], 20, p=[0.6, 0.4]),
        })

# Process data if available
if initiatives_df is not None:
    st.markdown("---")
    st.markdown("### Preview Raw Data")
    
    st.dataframe(initiatives_df, use_container_width=True, height=300)
    
    # Apply AI predictions
    st.markdown("### AI Feature Engineering")
    
    st.info("Applying AI models to predict Growth (G), Cost (C), Risk (R), Effort (E), Priority (P)")
    
    if st.button("Apply AI Predictions", type="primary"):
        with st.spinner("Running AI feature engineering..."):
            # Apply feature engineering
            processed_df = create_synthetic_features(initiatives_df)
            
            st.session_state.initiatives_df = processed_df
            
            st.success("✅ AI predictions applied successfully!")
            
            # Show processed data
            st.markdown("### Processed Data with Predictions")
            
            display_cols = ["id", "name", "category", "G", "C", "R", "E", "P", "is_growth_initiative"]
            st.dataframe(
                processed_df[display_cols],
                use_container_width=True,
                height=300
            )
            
            # Summary statistics
            st.markdown("### Summary Statistics")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Total Initiatives", len(processed_df))
                st.metric("Growth Initiatives", processed_df["is_growth_initiative"].sum())
            
            with col2:
                st.metric("Total Potential Growth", f"${processed_df['G'].sum():,.0f}")
                st.metric("Total Cost", f"${processed_df['C'].sum():,.0f}")
            
            with col3:
                st.metric("Avg Risk Score", f"{processed_df['R'].mean():.2f}")
                st.metric("Avg Effort", f"{processed_df['E'].mean():.1f}")
            
            with col4:
                st.metric("Max Priority", f"{processed_df['P'].max():.2f}")
                st.metric("Categories", processed_df["category"].nunique())
            
            # Download processed data
            st.markdown("### Export Data")
            
            csv = processed_df.to_csv(index=False)
            st.download_button(
                label="Download Processed Data as CSV",
                data=csv,
                file_name="processed_initiatives.csv",
                mime="text/csv",
            )
            
            # Navigation
            st.markdown("---")
            if st.button("➡️ Proceed to Scenario Setup", type="primary", use_container_width=True):
                st.switch_page("pages/2_Scenario_Setup.py")

else:
    st.info("👆 Select a data source above to begin")

# Sidebar
with st.sidebar:
    st.markdown("### Data Requirements")
    st.markdown("""
    **Required Columns:**
    - `id`: Unique identifier
    - `name`: Initiative name
    - `category`: Initiative category
    - `base_cost`: Estimated cost
    - `effort`: Resource effort needed
    - `priority`: Strategic priority
    - `is_growth_initiative`: Boolean flag
    
    **AI will predict:**
    - G: Growth impact
    - C: Final cost
    - R: Risk score (0-1)
    - E: Effort requirement
    - P: Priority weight
    """)
