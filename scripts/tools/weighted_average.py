import pandas as pd 

def weighted_average(df: pd.DataFrame, value_col: str, weight_col: str = 'earnwt') -> float:
    """
    Calculate weighted average of a column.

    Note:
        Work requirements: individual-level weights (earnwt).
        Other policies that lead to enrollment changes: HIU-level averages (each HIU weighted equally).
    
    Parameters
    ----------
    df : pd.DataFrame
        Data containing value and weight columns
    value_col : str
        Name of column to average
    weight_col : str, default='earnwt'
        Name of weight column
    
    Returns
    -------
    float
        Weighted average
    """
    if len(df) == 0:
        raise ValueError(f"Cannot compute weighted average of '{value_col}'. DataFrame is empty.")
    
    total_weight = df[weight_col].sum()
    if total_weight == 0:
        raise ValueError(f"Weights in '{weight_col}' sum to zero; cannot compute weighted average.")    

    return (df[value_col] * df[weight_col]).sum() / df[weight_col].sum()