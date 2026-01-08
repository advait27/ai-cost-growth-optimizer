# API Reference

## Core Modules

### cost_growth_optimizer.optimizer

#### Data Models (`data_models.py`)

```python
from cost_growth_optimizer.optimizer.data_models import Initiative, Scenario, OptimizationResult

# Initiative
initiative = Initiative(
    id="init_001",
    name="Cloud Migration",
    cost=150000,
    growth=80,
    risk=0.3,
    dependencies=["init_000"]
)

# Scenario
scenario = Scenario(
    name="Aggressive Growth",
    budget=1000000,
    alpha=0.6,  # Growth weight
    beta=0.2,   # Cost weight
    gamma=0.2   # Risk weight
)
```

#### Model Builder (`model_builder.py`)

```python
from cost_growth_optimizer.optimizer.model_builder import build_optimization_model

model = build_optimization_model(
    initiatives=initiative_list,
    budget=1000000,
    alpha=0.5,
    beta=0.3,
    gamma=0.2
)
```

#### Solver (`solver.py`)

```python
from cost_growth_optimizer.optimizer.solver import solve_optimization

result = solve_optimization(
    initiatives=initiative_list,
    budget=1000000,
    alpha=0.5,
    beta=0.3,
    gamma=0.2,
    solver='glpk'  # or 'cbc', 'gurobi'
)

print(f"Objective: {result.objective_value}")
print(f"Selected: {result.selected_initiatives}")
print(f"Total Cost: {result.total_cost}")
```

### cost_growth_optimizer.ai_layer

#### Growth Model (`growth_model.py`)

```python
from cost_growth_optimizer.ai_layer.growth_model import GrowthPredictor

predictor = GrowthPredictor()
predictor.train(X_train, y_train)
predictor.save('models/growth_model.joblib')

# Predict
growth_predictions = predictor.predict(X_new)
```

#### Risk Model (`risk_model.py`)

```python
from cost_growth_optimizer.ai_layer.risk_model import RiskPredictor

predictor = RiskPredictor()
predictor.train(X_train, y_train)
risk_scores = predictor.predict(X_new)
```

### cost_growth_optimizer.simulation

#### Scenario Runner (`runner.py`)

```python
from cost_growth_optimizer.simulation.runner import run_scenario

result = run_scenario(
    initiatives=initiative_list,
    scenario=scenario
)
```

#### Frontier Analysis (`frontier.py`)

```python
from cost_growth_optimizer.simulation.frontier import compute_pareto_frontier

frontier = compute_pareto_frontier(
    initiatives=initiative_list,
    budget=1000000,
    alpha_range=(0.0, 1.0),
    steps=20
)
```

### cost_growth_optimizer.utils

#### I/O Operations (`io.py`)

```python
from cost_growth_optimizer.utils.io import load_initiatives, load_config

# Load from CSV
initiatives = load_initiatives('data/portfolio.csv')

# Load configuration
config = load_config('configs/default_params.yaml')
```

## Data Structures

### Initiative

| Field | Type | Description |
|-------|------|-------------|
| id | str | Unique identifier |
| name | str | Initiative name |
| cost | float | Cost in dollars |
| growth | float | Expected growth value |
| risk | float | Risk score (0-1) |
| dependencies | List[str] | List of prerequisite initiative IDs |

### OptimizationResult

| Field | Type | Description |
|-------|------|-------------|
| objective_value | float | Optimal objective function value |
| selected_initiatives | List[str] | IDs of selected initiatives |
| total_cost | float | Sum of selected initiative costs |
| total_growth | float | Sum of selected initiative growth |
| total_risk | float | Weighted average risk |
| solve_time | float | Solver execution time (seconds) |
| solver_status | str | 'optimal', 'feasible', 'infeasible' |

## CLI Tools

### Generate Synthetic Data

```bash
python scripts/generate_synthetic_data.py --num-initiatives 100 --output data/synthetic.csv
```

### Train Models

```bash
python scripts/train_models.py --data data/historical.csv --output models/
```

### Batch Scenarios

```bash
python scripts/run_batch_scenarios.py --config configs/scenarios.yaml
```

## Environment Variables

See `.env.example` for full list.

Key variables:
- `DEFAULT_SOLVER`: Solver backend (glpk, cbc, gurobi)
- `LOG_LEVEL`: Logging verbosity (DEBUG, INFO, WARNING, ERROR)
- `GROWTH_MODEL_PATH`: Path to trained growth model
- `RISK_MODEL_PATH`: Path to trained risk model
