"""
Data models for optimization engine using Pydantic v2
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, field_validator
import pandas as pd


class Initiative(BaseModel):
    """Single strategic initiative"""

    id: int
    name: str
    category: str
    growth: float = Field(alias="G", description="Expected growth impact")
    cost: float = Field(alias="C", description="Expected cost")
    risk: float = Field(alias="R", description="Risk score (0-1)")
    effort: float = Field(alias="E", description="Resource effort required")
    priority: float = Field(alias="P", description="Strategic priority weight")
    is_growth_initiative: bool = Field(default=False)

    @field_validator("risk")
    @classmethod
    def validate_risk(cls, v):
        if not 0 <= v <= 1:
            raise ValueError("Risk must be between 0 and 1")
        return v

    @field_validator("priority")
    @classmethod
    def validate_priority(cls, v):
        if v <= 0:
            raise ValueError("Priority must be positive")
        return v

    class Config:
        populate_by_name = True


class StrategyParams(BaseModel):
    """Strategic parameters and constraints"""

    # Objective weights
    alpha: float = Field(1.0, ge=0, description="Growth importance weight")
    beta: float = Field(0.5, ge=0, description="Cost sensitivity weight")
    gamma: float = Field(0.3, ge=0, description="Risk aversion weight")

    # Constraints
    budget: float = Field(gt=0, description="Total available budget")
    max_effort: float = Field(gt=0, description="Maximum resource capacity")
    max_risk: float = Field(gt=0, description="Maximum acceptable portfolio risk")
    max_high_risk_count: int = Field(3, ge=0, description="Max high-risk initiatives")
    risk_threshold: float = Field(0.7, ge=0, le=1, description="High-risk threshold")

    # Strategic rules
    min_growth_initiatives: int = Field(0, ge=0, description="Minimum growth initiatives")

    # Metadata
    label: str = Field("Default", description="Scenario name")


class OptimizationResult(BaseModel):
    """Results from optimization run"""

    status: str
    solve_time: float
    objective_value: float

    # Selected initiatives
    selected_initiative_ids: List[int]
    selected_initiatives_df: Optional[Any] = Field(default=None, exclude=True)

    # Aggregate metrics
    total_growth: float
    total_cost: float
    total_risk: float
    total_effort: float
    num_selected: int
    num_high_risk: int

    # Constraint utilization
    budget_utilization: float
    effort_utilization: float
    risk_utilization: float

    # Metadata
    scenario_label: str
    params: StrategyParams

    class Config:
        arbitrary_types_allowed = True

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for display"""
        return {
            "Scenario": self.scenario_label,
            "Status": self.status,
            "Objective Value": self.objective_value,
            "Total Growth": self.total_growth,
            "Total Cost": self.total_cost,
            "Total Risk": self.total_risk,
            "Initiatives Selected": self.num_selected,
            "High Risk Count": self.num_high_risk,
            "Budget Used %": self.budget_utilization * 100,
            "Effort Used %": self.effort_utilization * 100,
            "Risk Used %": self.risk_utilization * 100,
            "Solve Time (s)": self.solve_time,
        }


class ScenarioComparison(BaseModel):
    """Comparison of multiple scenarios"""

    scenarios: List[OptimizationResult]
    comparison_df: Optional[Any] = Field(default=None, exclude=True)

    class Config:
        arbitrary_types_allowed = True

    def get_comparison_table(self) -> pd.DataFrame:
        """Generate comparison DataFrame"""
        data = [result.to_dict() for result in self.scenarios]
        return pd.DataFrame(data)
