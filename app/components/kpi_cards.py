"""
KPI card components
"""

import streamlit as st


def render_kpi_card(title: str, value: str, delta: str = None, help_text: str = None):
    """
    Render a styled KPI card
    
    Args:
        title: Card title
        value: Main value to display
        delta: Optional delta/change value
        help_text: Optional tooltip text
    """
    
    st.markdown(
        f"""
        <div class="metric-card">
            <div style="font-size: 0.9rem; color: #666;">{title}</div>
            <div style="font-size: 1.8rem; font-weight: 700; color: #1f77b4;">{value}</div>
            {f'<div style="font-size: 0.85rem; color: #28a745;">{delta}</div>' if delta else ''}
        </div>
        """,
        unsafe_allow_html=True,
    )
    
    if help_text:
        st.caption(help_text)


def render_metric_row(metrics: list):
    """
    Render a row of metrics
    
    Args:
        metrics: List of dicts with keys: title, value, delta, help
    """
    
    cols = st.columns(len(metrics))
    
    for col, metric in zip(cols, metrics):
        with col:
            st.metric(
                label=metric.get("title"),
                value=metric.get("value"),
                delta=metric.get("delta"),
                help=metric.get("help"),
            )
