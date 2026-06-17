
import pandas as pd 
import logging

def filter_group(
    df: pd.DataFrame,
    subgroup: str = None,
    parent: int = None,
    exempt: int = None,
    cl_obs_mdcd: bool = None
) -> pd.DataFrame:
    """
    Filter dataframe to specific group
    
    Parameters
    ----------
    df : pd.DataFrame
        Microdata
    subgroup : str, optional
        Filter to subgroup ('adults', 'children', 'disabled')
    parent : int, optional
        Filter to parent status (0 = no kids, 1 = has kids)
    exempt : int, optional
        Filter to exemption status (0 = not exempt, 1 = exempt)
    cl_obs_mdcd : bool, default = True
        Filter to Medicaid eligibility (True = only include eligible)
    
    Returns
    -------
    pd.DataFrame
        Filtered dataframe
    """
    mask = pd.Series(True, index=df.index)
    
    if subgroup is not None:
        mask &= (df["subgrp_calc"] == subgroup)
    
    if parent is not None:
        mask &= (df["parent"] == parent)
    
    if exempt is not None:
        mask &= (df["exempt_wr"] == exempt)

    if cl_obs_mdcd is not None:
        mask &= (df["mdcd_elig_cl_obs"])

    result = df[mask].copy()

    if len(result) == 0:
        logging.warning(
            f"filter_group() returned an empty dataframe for: "
            f"subgroup={subgroup}, parent={parent}, "
            f"exempt={exempt}, cl_obs_mdcd={cl_obs_mdcd}"
        )
    
    return result