"""
Utilities to sanitize Python values before JSON serialization.
Converts NaN, inf, pandas.NA, and numpy scalar sentinels to None.
"""
import math
from typing import Any

import numpy as np


def sanitize_value(value: Any) -> Any:
    """Convert non-JSON-safe scalar values to JSON-safe equivalents."""
    if value is None:
        return None

    try:
        import pandas as pd

        if pd.isna(value):
            return None
    except Exception:
        pass

    if isinstance(value, float):
        if math.isnan(value) or math.isinf(value):
            return None

    if isinstance(value, np.generic):
        return sanitize_value(value.item())

    return value


def sanitize_for_json(obj: Any) -> Any:
    """Recursively sanitize dicts, lists, and scalar values for JSON output."""
    if isinstance(obj, dict):
        return {key: sanitize_for_json(value) for key, value in obj.items()}

    if isinstance(obj, list):
        return [sanitize_for_json(item) for item in obj]

    return sanitize_value(obj)
