"""
Reusable Chat Component for Streamlit
"""

import streamlit as st
import pandas as pd
from cost_growth_optimizer.ai_layer.llm_client import CostGrowthLLM


def render_chat_widget(optimization_result=None):
    """
    Render the chat interface in the sidebar or main area.
    
    Args:
        optimization_result: The OptimizationResult object from the solver (optional context)
    """
    
    st.markdown("### 💬 StratGPT Assistant")
    
    # Initialize client
    if "llm_client" not in st.session_state:
        st.session_state.llm_client = CostGrowthLLM()
        
    client = st.session_state.llm_client
    
    if not client.is_configured():
        st.warning("⚠️ Chat disabled. Please set `HUGGINGFACE_API_TOKEN`.")
        return

    # Initialize messages
    if "messages" not in st.session_state:
        st.session_state.messages = []
        # Add initial greeting
        st.session_state.messages.append({
            "role": "assistant",
            "content": "Hello! I can help you analyze this strategy. Ask me why certain initiatives were selected or about the risks."
        })

    # Display chat history (limit height to avoid taking up whole page)
    chat_container = st.container(height=400)
    
    with chat_container:
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

    # Input
    if prompt := st.chat_input("Ask about this scenario..."):
        # Display user message
        with chat_container:
            with st.chat_message("user"):
                st.markdown(prompt)
        st.session_state.messages.append({"role": "user", "content": prompt})

        # Prepare context if available
        context_summary = {}
        if optimization_result:
            # Prepare a simplified summary for context
            # Get top 5 initiatives by growth
            top_init = []
            if hasattr(optimization_result, "selected_initiatives_df"):
                df = optimization_result.selected_initiatives_df
                if not df.empty:
                    top_df = df.sort_values("G", ascending=False).head(5)
                    top_init = top_df[["name", "G", "C", "R"]].to_dict(orient="records")
            
            context_summary = {
                "scenario_label": optimization_result.scenario_label,
                "num_selected": optimization_result.num_selected,
                "total_growth": optimization_result.total_growth,
                "total_cost": optimization_result.total_cost,
                "budget_utilization": optimization_result.budget_utilization,
                "risk_utilization": optimization_result.risk_utilization,
                "top_initiatives": top_init
            }

        # Generate response
        with chat_container:
            with st.chat_message("assistant"):
                response_stream = client.explain_scenario(context_summary, user_question=prompt)
                full_response = st.write_stream(response_stream)
        
        st.session_state.messages.append({"role": "assistant", "content": full_response})
