"""
Table formatting utilities
"""

import pandas as pd
import streamlit as st


def format_currency_dataframe(df: pd.DataFrame, currency_cols: list):
    """
    Format currency columns in DataFrame
    
    Args:
        df: DataFrame to format
        currency_cols: List of column names to format as currency
    
    Returns:
        Styled DataFrame
    """
    
    format_dict = {col: "${:,.0f}" for col in currency_cols}
    
    return df.style.format(format_dict)


def create_summary_table(results: list):
    """
    Create summary comparison table from multiple results
    
    Args:
        results: List of OptimizationResult objects
    
    Returns:
        DataFrame
    """
    
    summary_data = []
    
    for result in results:
        summary_data.append(
            {
                "Scenario": result.scenario_label,
                "Growth": result.total_growth,
                "Cost": result.total_cost,
                "Risk": result.total_risk,
                "Initiatives": result.num_selected,
                "Status": result.status,
            }
        )
    
    return pd.DataFrame(summary_data)


def render_styled_dataframe(df: pd.DataFrame, height: int = 400):
    """
    Render DataFrame with custom styling
    
    Args:
        df: DataFrame to display
        height: Table height in pixels
    """
    
    st.dataframe(
        df,
        use_container_width=True,
        height=height,
        hide_index=True,
    )
