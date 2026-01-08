"""
Chart generation utilities
"""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd


def create_growth_cost_scatter(df: pd.DataFrame, title: str = "Growth vs Cost Analysis"):
    """
    Create scatter plot of growth vs cost
    
    Args:
        df: DataFrame with columns G, C, category, name
        title: Chart title
    
    Returns:
        Plotly figure
    """
    
    fig = px.scatter(
        df,
        x="C",
        y="G",
        size="P",
        color="category",
        hover_data=["name", "R"],
        labels={"C": "Cost ($)", "G": "Growth ($)", "P": "Priority"},
        title=title,
    )
    
    fig.update_traces(marker=dict(line=dict(width=1, color="DarkSlateGrey")))
    fig.update_layout(height=500)
    
    return fig


def create_pareto_chart(frontier_df: pd.DataFrame, current_point: tuple = None):
    """
    Create Pareto frontier chart
    
    Args:
        frontier_df: DataFrame with total_cost and total_growth
        current_point: (cost, growth) tuple for current solution
    
    Returns:
        Plotly figure
    """
    
    fig = go.Figure()
    
    # Frontier line
    fig.add_trace(
        go.Scatter(
            x=frontier_df["total_cost"],
            y=frontier_df["total_growth"],
            mode="lines+markers",
            name="Efficient Frontier",
            marker=dict(size=10, color="blue"),
            line=dict(width=2),
        )
    )
    
    # Current solution
    if current_point:
        fig.add_trace(
            go.Scatter(
                x=[current_point[0]],
                y=[current_point[1]],
                mode="markers",
                name="Current Solution",
                marker=dict(size=15, color="red", symbol="star"),
            )
        )
    
    fig.update_layout(
        title="Pareto Frontier",
        xaxis_title="Total Cost ($)",
        yaxis_title="Total Growth ($)",
        hovermode="closest",
        height=500,
    )
    
    return fig


def create_waterfall_chart(delta_df: pd.DataFrame):
    """
    Create waterfall chart showing deltas between scenarios
    
    Args:
        delta_df: DataFrame with metric deltas
    
    Returns:
        Plotly figure
    """
    
    fig = go.Figure(
        go.Waterfall(
            x=delta_df["Metric"],
            y=delta_df["Absolute Difference"],
            textposition="outside",
        )
    )
    
    fig.update_layout(
        title="Scenario Delta Waterfall",
        xaxis_title="Metric",
        yaxis_title="Change",
        height=400,
    )
    
    return fig
