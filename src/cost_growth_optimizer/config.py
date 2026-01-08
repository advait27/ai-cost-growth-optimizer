"""
Global configuration loader
"""

import yaml
from pathlib import Path
from dataclasses import dataclass
from typing import Optional


@dataclass
class OptimizerConfig:
    """Optimizer configuration"""

    alpha: float
    beta: float
    gamma: float
    budget: float
    max_effort: float
    max_risk: float
    max_high_risk_count: int
    risk_threshold: float
    min_growth_initiatives: int


@dataclass
class SolverConfig:
    """Solver configuration"""

    name: str
    time_limit: int
    mip_gap: float
    verbose: bool


@dataclass
class AppConfig:
    """Application configuration"""

    optimizer: OptimizerConfig
    solver: SolverConfig

    @classmethod
    def from_yaml(cls, config_path: str = "configs/default_params.yaml") -> "AppConfig":
        """Load configuration from YAML file"""

        with open(config_path, "r") as f:
            config = yaml.safe_load(f)

        optimizer = OptimizerConfig(**config["optimization"])
        solver = SolverConfig(**config["solver"])

        return cls(optimizer=optimizer, solver=solver)


def load_app_config(config_path: Optional[str] = None) -> AppConfig:
    """Convenience function to load app config"""

    if config_path is None:
        config_path = Path(__file__).parent.parent.parent / "configs" / "default_params.yaml"

    return AppConfig.from_yaml(str(config_path))
