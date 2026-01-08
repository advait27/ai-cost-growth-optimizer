"""
Input/output utilities
"""

import pandas as pd
import yaml
from pathlib import Path
from typing import Union, Dict, Any


def load_initiatives(filepath: Union[str, Path]) -> pd.DataFrame:
    """
    Load initiatives from CSV or Excel

    Args:
        filepath: Path to data file

    Returns:
        DataFrame with initiative data
    """

    filepath = Path(filepath)

    if filepath.suffix == ".csv":
        return pd.read_csv(filepath)
    elif filepath.suffix in [".xlsx", ".xls"]:
        return pd.read_excel(filepath)
    else:
        raise ValueError(f"Unsupported file format: {filepath.suffix}")


def save_results(result_df: pd.DataFrame, filepath: Union[str, Path], format: str = "csv"):
    """
    Save optimization results

    Args:
        result_df: Results DataFrame
        filepath: Output path
        format: 'csv' or 'excel'
    """

    filepath = Path(filepath)

    if format == "csv":
        result_df.to_csv(filepath, index=False)
    elif format == "excel":
        result_df.to_excel(filepath, index=False)
    else:
        raise ValueError(f"Unsupported format: {format}")


def load_config(config_path: Union[str, Path]) -> Dict[str, Any]:
    """Load YAML configuration"""

    with open(config_path, "r") as f:
        return yaml.safe_load(f)


def save_config(config: Dict[str, Any], config_path: Union[str, Path]):
    """Save configuration to YAML"""

    with open(config_path, "w") as f:
        yaml.dump(config, f, default_flow_style=False)
