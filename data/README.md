# Data Directory

This directory contains sample and demo datasets for the Cost & Growth Optimizer.

## Files

### `synthetic_portfolio.csv`
A toy dataset with 20 initiatives for testing and demonstrations.

**Schema**:
- `initiative_id`: Unique identifier
- `name`: Initiative name
- `cost`: Cost in dollars
- `growth`: Expected growth value (0-1000 scale)
- `risk`: Risk score (0-1 scale, higher = riskier)
- `dependencies`: Comma-separated list of prerequisite initiative IDs

### `client_x_initiatives.csv`
Real-world inspired dataset from consulting case study (25 initiatives).

**Schema**: Same as above, plus:
- `category`: Initiative category (Infrastructure, AI/ML, etc.)
- `priority`: Business priority (High, Medium, Low)

## Usage

```python
from cost_growth_optimizer.utils.io import load_initiatives

# Load data
initiatives = load_initiatives('data/synthetic_portfolio.csv')

# Run optimization
from cost_growth_optimizer.optimizer import solve_optimization
result = solve_optimization(initiatives, budget=1000000)
```

## Adding Your Own Data

1. Use the same CSV schema as examples above
2. Ensure dependencies reference valid initiative IDs
3. Validate with: `python scripts/validate_data.py your_data.csv`

## Notes

- These datasets are git-tracked for demo purposes
- Add large/sensitive datasets to `.gitignore`
- Cost units are flexible (can represent thousands, millions, etc.)
