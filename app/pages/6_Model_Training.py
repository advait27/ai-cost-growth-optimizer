"""
Page 6: Model Training
Allow users to train AI models using historical data.
"""

import streamlit as st
import pandas as pd
import sys
import os
from pathlib import Path

# Add src to path
src_path = Path(__file__).parent.parent.parent / "src"
sys.path.insert(0, str(src_path))

from cost_growth_optimizer.ai_layer.growth_model import GrowthPredictor
from cost_growth_optimizer.ai_layer.features import engineer_features

st.set_page_config(page_title="Model Training", page_icon="🤖", layout="wide")

st.title("🤖 AI Model Training")
st.markdown("""
Train the optimization models using your historical project data.
Once trained, these models will be used to predict outcomes for new initiatives in the **Data Input** page.
""")

tab1, tab2 = st.tabs(["📈 Growth Model", "⚠️ Risk Model"])

with tab1:
    st.header("Growth Prediction Model")
    st.markdown("Train a model to predict the **Growth Potential (G)** of an initiative.")
    
    # 1. Upload Historical Data
    st.subheader("1. Upload Historical Data")
    uploaded_file = st.file_uploader(
        "Upload historical initiatives with known outcomes (CSV)",
        type=["csv"],
        key="growth_upload"
    )
    
    if uploaded_file:
        df_hist = pd.read_csv(uploaded_file)
        st.write(f"Loaded {len(df_hist)} historical records.")
        st.dataframe(df_hist.head(), use_container_width=True)
        
        # Validation
        if "G" not in df_hist.columns:
            st.error("Historical data must contain a 'G' column (Growth Value) to train the model.")
        else:
            # 2. Configure Training
            st.subheader("2. Train Model")
            
            if st.button("Start Training", type="primary"):
                with st.spinner("Engineering features and training LightGBM model..."):
                    try:
                        # Engineer features
                        df_eng = engineer_features(df_hist)
                        
                        # Train
                        predictor = GrowthPredictor()
                        predictor.train(df_eng, target_col="G")
                        
                        # Save
                        models_dir = src_path / "cost_growth_optimizer" / "ai_layer" / "models"
                        models_dir.mkdir(exist_ok=True)
                        save_path = models_dir / "growth_model.pkl"
                        
                        predictor.save_model(str(save_path))
                        
                        st.success(f"✅ Model trained and saved to `{save_path}`")
                        
                        # Show feature importance
                        st.subheader("3. Model Insights")
                        if hasattr(predictor.model, "feature_importances_"):
                            importance_df = pd.DataFrame({
                                "Feature": predictor.feature_cols,
                                "Importance": predictor.model.feature_importances_
                            }).sort_values(by="Importance", ascending=False)
                            
                            st.bar_chart(importance_df.set_index("Feature"))
                            
                    except Exception as e:
                        st.error(f"Training failed: {e}")

with tab2:
    st.info("Risk Model training coming soon in next update.")
