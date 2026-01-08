# Mathematical Model - MVP Specification

## Overview

The Cost vs Growth Trade-off Optimizer solves a **Mixed-Integer Linear Optimization (MILO)** problem to select an optimal portfolio of strategic initiatives.

## Decision Variables

- **xᵢ ∈ {0,1}**: Binary selection variable for initiative i
  - xᵢ = 1 if initiative i is selected
  - xᵢ = 0 otherwise

## Parameters

### Initiative-Level Parameters
- **Gᵢ**: Expected growth impact (revenue uplift)
- **Cᵢ**: Expected cost
- **Rᵢ**: Risk score (normalized 0-1)
- **Eᵢ**: Effort/resource consumption
- **Pᵢ**: Strategic priority weight

### Global Parameters
- **B**: Total available budget
- **E^max**: Maximum resource capacity
- **R^max**: Maximum acceptable portfolio risk
- **K**: Maximum number of high-risk initiatives
- **R^threshold**: Risk threshold for "high risk" classification

### Objective Weights
- **α**: Growth importance weight
- **β**: Cost sensitivity weight
- **γ**: Risk aversion weight

## Objective Function
Maximize: Σᵢ (α·Gᵢ - β·Cᵢ - γ·Rᵢ)·Pᵢ·xᵢ

This maximizes net strategic value across three dimensions:
1. Growth contribution (weighted by α)
2. Cost efficiency (weighted by β)
3. Risk management (weighted by γ)

## Constraints

### 1. Budget Constraint
Σᵢ Cᵢ·xᵢ ≤ B

Total cost cannot exceed available budget.

### 2. Resource Capacity Constraint
Σᵢ Eᵢ·xᵢ ≤ E^max

Total effort must stay within organizational capacity.

### 3. Risk Appetite Constraint
Σᵢ Rᵢ·xᵢ ≤ R^max

Aggregate portfolio risk must remain acceptable.

### 4. High-Risk Initiative Limit
Σᵢ Hᵢ·xᵢ ≤ K
where Hᵢ = 1 if Rᵢ ≥ R^threshold, else 0

Limits the number of high-risk initiatives.

### 5. Minimum Growth Initiatives (Optional)
Σᵢ∈I_growth xᵢ ≥ 1

Ensures at least one growth-oriented initiative is selected.

## Data Schema

### Required Columns in Initiative DataFrame

| Column | Type | Description | Range/Constraint |
|--------|------|-------------|------------------|
| `id` | int | Unique identifier | > 0 |
| `name` | str | Initiative name | - |
| `category` | str | Initiative category | - |
| `G` | float | Growth impact | > 0 |
| `C` | float | Cost | > 0 |
| `R` | float | Risk score | [0, 1] |
| `E` | float | Effort required | > 0 |
| `P` | float | Priority weight | > 0 |
| `is_growth_initiative` | bool | Growth flag | True/False |

## Solver Configuration

- **Primary Solver**: GLPK (open-source)
- **Alternative**: CBC, Gurobi
- **Time Limit**: 30 seconds
- **MIP Gap**: 1%

## Output Structure

### OptimizationResult Object

```python
{
    "status": str,                    # optimal, feasible, infeasible
    "solve_time": float,              # seconds
    "objective_value": float,         # objective function value
    "selected_initiative_ids": List[int],
    "total_growth": float,
    "total_cost": float,
    "total_risk": float,
    "num_selected": int,
    "budget_utilization": float,      # percentage
    "effort_utilization": float,
    "risk_utilization": float
}


Future Extensions (Post-MVP)
	1.	Stochastic Optimization: Handle uncertainty in Gᵢ, Cᵢ
	2.	Multi-Period: Sequential decision-making over time
	3.	Dependencies: Model initiative interdependencies
	4.	Non-linear Effects: Diminishing returns, synergies
	5.	Robustness: Worst-case optimization under uncertainty


### `docs/api_reference.md`
```markdown
# API Reference

## Core Modules

### cost_growth_optimizer.optimizer

#### solve_optimization()

```python
def solve_optimization(
    initiatives_df: pd.DataFrame,
    params: StrategyParams,
    solver_name: str = "glpk",
    time_limit: int = 30,
) -> OptimizationResult

Description: Main optimization function that solves the portfolio selection problem.
Parameters:
	•	 initiatives_df : DataFrame with initiative data (columns: id, G, C, R, E, P)
	•	 params : StrategyParams object with optimization parameters
	•	 solver_name : Solver to use (“glpk”, “cbc”, “gurobi”)
	•	 time_limit : Maximum solve time in seconds
Returns: OptimizationResult object with solution
Example:

from cost_growth_optimizer.optimizer import solve_optimization
from cost_growth_optimizer.optimizer.data_models import StrategyParams

params = StrategyParams(
    budget=1000000,
    max_effort=100,
    max_risk=50,
    alpha=1.0,
    beta=0.5,
    gamma=0.3
)

result = solve_optimization(initiatives_df, params)
print(f"Selected {result.num_selected} initiatives")
cost_growth_optimizer.optimizer.scenarios
compute_efficient_frontier()

def compute_efficient_frontier(
    initiatives_df: pd.DataFrame,
    base_params: StrategyParams,
    budget_range: Tuple[float, float] = None,
    n_points: int = 10,
) -> pd.DataFrame

Description: Compute efficient frontier by varying budget.
Returns: DataFrame with columns budget, total_growth, total_cost, total_risk
compute_pareto_frontier_growth_cost()

def compute_pareto_frontier_growth_cost(
    initiatives_df: pd.DataFrame,
    base_params: StrategyParams,
    alpha_range: Tuple[float, float] = (0.2, 2.0),
    n_points: int = 15,
) -> pd.DataFrame

Description: Compute Pareto frontier showing growth vs cost trade-offs.
Returns: DataFrame with Pareto-optimal solutions
cost_growth_optimizer.ai_layer
create_synthetic_features()