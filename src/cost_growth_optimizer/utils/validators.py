"""
Data validation utilities using Pydantic
"""

from typing import List, Dict, Union, Optional
import pandas as pd
from pydantic import BaseModel, Field, ValidationError, field_validator


class InitiativeInput(BaseModel):
    """
    Schema for a single initiative input row.
    Strictly enforcing types and value constraints.
    """
    
    id: Union[int, str] = Field(..., description="Unique identifier")
    name: str = Field(..., min_length=1, description="Initiative name")
    category: str = Field(..., min_length=1, description="Business category")
    base_cost: float = Field(..., ge=0, description="Estimated cost (must be non-negative)")
    effort: float = Field(..., gt=0, description="Effort required (must be positive)")
    priority: float = Field(..., gt=0, description="Strategic priority (must be positive)")
    is_growth_initiative: Union[bool, int] = Field(..., description="Flag for growth type")

    @field_validator("base_cost", "effort", "priority")
    @classmethod
    def check_finite(cls, v: float) -> float:
        if v != v:  # Check for NaN
            raise ValueError("Value cannot be NaN")
        return v


def validate_initiatives_df(df: pd.DataFrame) -> Dict[str, Union[bool, List[str]]]:
    """
    Validate a DataFrame of initiatives against the schema.
    
    Args:
        df: Input DataFrame
        
    Returns:
        Dictionary with:
            - 'valid' (bool): Whether validation passed
            - 'errors' (List[str]): List of friendly error messages
            - 'clean_df' (pd.DataFrame or None): Cleaned DataFrame with correct types if valid
    """
    errors = []
    
    # Check for required columns
    required_cols = {
        "id", "name", "category", "base_cost", "effort", "priority", "is_growth_initiative"
    }
    missing_cols = required_cols - set(df.columns)
    
    if missing_cols:
        return {
            "valid": False,
            "errors": [f"Missing required columns: {', '.join(missing_cols)}"],
            "clean_df": None
        }

    # Validate row by row
    clean_rows = []
    
    for idx, row in df.iterrows():
        try:
            # Handle is_growth_initiative manually to be flexible with 0/1, True/False
            row_dict = row.to_dict()
            
            # Simple soft handling for boolean conversion if it's string 'true'/'false'
            if isinstance(row_dict.get('is_growth_initiative'), str):
                val = row_dict['is_growth_initiative'].lower()
                row_dict['is_growth_initiative'] = val in ('true', '1', 'yes')
                
            model = InitiativeInput(**row_dict)
            clean_rows.append(model.model_dump())
            
        except ValidationError as e:
            # Format error message
            for err in e.errors():
                loc = " -> ".join(str(l) for l in err['loc'])
                msg = err['msg']
                errors.append(f"Row {idx + 1}: Field '{loc}' - {msg} (Value: {row_dict.get(loc, 'N/A')})")
    
    if errors:
        return {
            "valid": False,
            "errors": errors[:50],  # Cap at 50 errors to avoid flooding
            "clean_df": None
        }
    
    return {
        "valid": True,
        "errors": [],
        "clean_df": pd.DataFrame(clean_rows)
    }
