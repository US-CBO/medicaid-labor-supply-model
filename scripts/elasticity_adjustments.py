import pandas as pd

from tools.constants import HOURS_CALC_COLUMNS
from tools.work_response import dhoursworked_calc
from tools.filter_data import filter_group
from tools.weighted_average import weighted_average

def elasticity_adjustments(
    general_dict,
    param_dict, 
    policy_dict, 
    alt_cov_rates_dict, 
    mdcd_val_dict, 
    eitc_params,
    shr_with_kids,
    wr,
    microdata
): 
    """ 
    This function creates adjustment parameters that will be multiplied 
    by the base labor supply percentage change in earnings from the literature.
s
    The base elasticity (mdcd_base_elasticity) is drawn from the literature on
    Medicaid expansions and reflects the average response of childless adults who lose
    Medicaid eligibility entirely (i.e., an ending-eligibility scenario for ABAWDs).
    The adjustments translate that estimate other populations losing Medicaid coverage and 
    to work requirement policies. 
    
    The adjustment parameters created in this program account for:

    1. **Different Policy Types**: Work requirements induce different behavioral
    responses than policies that end eligibility entirely. We calculate the
    ratio of average hours changes under work requirements vs ending eligibility
    for childless adults (ABAWDs).
    
    2. **Parental Status**: Parents face different work incentives
    than childless adults due to:
    - Children's continued eligibility even if parent loses coverage
    - Different Medicaid values (children vs adults)
    - Different alternative coverage rates
    - Different amounts that can be earned before becoming ineligible for Medicaid
    
    3. **Value of Medicaid ** (non-work requirement policies only):
    Adjusts for how much Medicaid is worth relative to income for different
    enrollment groups (disabled, aged, children, adults). Normalizes to adults 
    made newly-eligible under the ACA. 

    Methodology
    -----------

    Uses CPS microdata with both observed and imputed labor supply to calculate
    how individuals would respond to different policies. For each observation:
    
    - **Observed scenario**: Current wages and hours
    - **Imputed scenario**: Counterfactual wages and hours 
    
    Calculates income (inclusive of earnings and the value of health insurance) under 
    current law vs either work requirement or enrollment changes scenarios,
    then use these to estimate substitution and income effects.
    
    The adjustment factors are calculated by comparing weighted average responses
    across different demographic groups and policy types.    

    Returns
    -------
    elasticity_adjustment : float or pd.Series
        Scaling factor(s) to adjust base elasticity:
        - For work requirements: Single float adjustment
        - For other policies that lead to enrollment changes: Series with adjustment by eligibility type
    
    df : pd.DataFrame
        Input dataframe with added columns:
        - dhrs: Percentage hours change under work requirement policy option
        - dhrs_ee: Percentage hours change under ending eligibility
        - income_*: Income calculations for different scenarios
        - Other diagnostic variables (famsize, threshold, etc.)
    
    """

    # ---------------------------------
    # Setup
    # ---------------------------------s

    if wr == 1:
        df = microdata[microdata["subgrp_calc"] == "adults"].copy()
    else: 
        df = microdata.copy()

    # Create dictionary of parameters to calculate FPL
    fpl_dict = {
        "first_person": general_dict["fpl_firstperson"],
        "additional_person": general_dict["fpl_additionalperson"]
    }

    # ---------------------------------
    # Calculate work incentives for each observation
    # ---------------------------------

    # Current law vs work requirement policy option change in hours worked 
    wr_policy_results = df.apply(
        lambda row: dhoursworked_calc(
            row["tadults"],
            row["tadults_mcaid"],
            row["tkids_mcaid_hiu"],
            row["tdisabledadt_hiu"],
            row["tdisabledkids_hiu"],
            row["uhrswork"],
            row["uhrswork_wr1"],
            row["hiuhrs_obs"],
            row["hiuhrs_impwr"],
            row["hiuinc_obs"],
            row["hiuinc_impwr"],
            row["exempt_wr"],
            row["spouse_exempt_wr"],
            policy_dict["current_law"],
            policy_dict["work_requirements"],
            alt_cov_rates_dict,
            mdcd_val_dict,
            fpl_dict,
            row["subgrp_calc"],
            wr,
            general_dict,
            eitc_params,
        ),
        axis=1,
        result_type="expand",
    )  
    # Tack on newly created variables to the dataframe
    df[HOURS_CALC_COLUMNS] = wr_policy_results
    
    # Current law vs ending eligibility change in hours worked
    end_elig_results = df.apply(
        lambda row: dhoursworked_calc(
            row["tadults"],
            row["tadults_mcaid"],
            row["tkids_mcaid_hiu"],
            row["tdisabledadt_hiu"],
            row["tdisabledkids_hiu"],
            row["uhrswork"],
            row["uhrswork1"],
            row["hiuhrs_obs"],
            row["hiuhrs_imp"],
            row["hiuinc_obs"],
            row["hiuinc_imp"],              
            row["exempt_wr"],
            row["spouse_exempt_wr"],
            policy_dict["current_law"],
            policy_dict["end_eligibility"],
            alt_cov_rates_dict,
            mdcd_val_dict,
            fpl_dict,
            row["subgrp_calc"],
            wr,
            general_dict,
            eitc_params,
        ),
        axis=1,
        result_type="expand",
    )
    # Tack on newly created variables to the dataframe
    end_elig_columns = [col + "_ee" for col in HOURS_CALC_COLUMNS]
    df[end_elig_columns] = end_elig_results
    
    # ---------------------------------
    # Calculate weighted average work incentives for each policy and affected group
    # ---------------------------------
    
    ###
    ### Average at adult level for work requirements
    ### Weight each individual by their CPS earnings weight (earnwt)
    ###

    #  ABAWDs (Able-Bodied Adults Without Dependents) 
    abawds_nonexempt = filter_group(df, 
                                    subgroup='adults', 
                                    parent=0, 
                                    exempt=0, 
                                    cl_obs_mdcd = True)
    work_requirements_abawds = weighted_average(abawds_nonexempt, 'dhrs')
    
    # Parents 
    parents_nonexempt = filter_group(df, 
                                     subgroup='adults', 
                                     parent=1, 
                                     exempt=0, 
                                     cl_obs_mdcd = True)
    work_requirements_parents = weighted_average(parents_nonexempt, 'dhrs')
    
    ###
    ### Average at HIU-level, weighting each HIU equally, for non-work requirement policies
    ###

    # ABAWDs (all, not just non-exempt)
    abawds_all = filter_group(df, 
                              subgroup='adults', 
                              parent=0, 
                              cl_obs_mdcd = True)
    abawds_all.loc[:, "sumdhrs_ee"] = abawds_all.groupby(["year","serial","hiuid"])["dhrs_ee"].transform("sum")
    abawds_all_hius = abawds_all[["year","serial","hiuid","sumdhrs_ee"]].drop_duplicates()
    endeligibility_abawds = abawds_all_hius["sumdhrs_ee"].mean()

    # Parents 
    parents_all = filter_group(df, 
                               subgroup='adults', 
                               parent=1, 
                               cl_obs_mdcd = True)
    parents_all.loc[:, "sumdhrs_ee"] = parents_all.groupby(["year","serial","hiuid"])["dhrs_ee"].transform("sum")
    parents_all_hius = parents_all[["year","serial","hiuid","sumdhrs_ee"]].drop_duplicates()
    endeligibility_parents = parents_all_hius["sumdhrs_ee"].mean()

    # Children and disabled
    if wr == 0:
        children_all = filter_group(df, 
                                    subgroup='children', 
                                    cl_obs_mdcd = True)
        children_all.loc[:, "sumdhrs_ee"] = children_all.groupby(["year","serial","hiuid"])["dhrs_ee"].transform("sum")
        children_all_hius = children_all[["year","serial","hiuid","sumdhrs_ee"]].drop_duplicates()
        endeligibility_children = children_all_hius["sumdhrs_ee"].mean()
        
        disabled_all = filter_group(df, 
                                    subgroup='disabled', 
                                    cl_obs_mdcd = True)
        disabled_all.loc[:, "sumdhrs_ee"] = disabled_all.groupby(["year","serial","hiuid"])["dhrs_ee"].transform("sum")
        disabled_all_hius = disabled_all[["year","serial","hiuid","sumdhrs_ee"]].drop_duplicates()
        endeligibility_disabled = disabled_all_hius["sumdhrs_ee"].mean()

        
    # ---------------------------------
    # Create adjustment values for extrapolating to different policies and family types
    # ---------------------------------

    # For Medicaid work requirements
    if wr == 1: 
    
        # Adjustment from eligibility ending to work requirements 
        if endeligibility_abawds == 0:
            raise ValueError("Average ABAWDs ending eligibility effect 0, cannot calculate eligibility adjustment")
        
        elig_adj = work_requirements_abawds / endeligibility_abawds
        
        # Adjustment from ABAWDs to parents
        if work_requirements_abawds == 0:
            raise ValueError("Average ABAWDs work requirement effect 0, cannot calculate family adjustment")
        
        fam_adj = work_requirements_parents / work_requirements_abawds   
        
        # Apply both adjustments or just policy adjustment based on parameter
        if param_dict["family_adj"] == True:
            elasticity_adjustment = elig_adj * fam_adj               
        else:
            elasticity_adjustment = elig_adj       
            
    # For non-work requirement Medicaid policies        
    else:

        if endeligibility_abawds == 0:
            raise ValueError("Average ABAWDs ending eligibility effect 0, cannot calculate family  of subgroup adjustment")

        # Adjustment from ABAWDs to parents 
        fam_adj = endeligibility_parents / endeligibility_abawds  
        
        # Adjustment for work incentives
        # For adults, depends on share of hhs with kids 
        work_adj = (1-shr_with_kids) + fam_adj*shr_with_kids

        # For children, ratio of incentives from kids losing to abawds losing
        work_adj.loc["Children"] =  endeligibility_children / endeligibility_abawds

        # For disabled, ratio of incentives from disabled losing to abawds losing
        work_adj.loc["Disabled"] =  endeligibility_disabled / endeligibility_abawds
        
        # Multiply by -1 because earnings move opposite from enrollment change-
        elasticity_adjustment = -1 * work_adj 

    # ---------------------------------
    # Extra variables for working paper and assessment 
    # ---------------------------------

    # Get income threshold at which family would lose Medicaid eligibility
    df["famsize"]  = df["tadults"] + df["tkids_mcaid_hiu"]
    df["threshold"] = (
        (
            (fpl_dict["first_person"] + 
            (df["famsize"] - 1)*fpl_dict["additional_person"])
            /12
        ) * policy_dict["current_law"]["elig_fpl_max"]
    )

    # Current income low enough to be eligible 
    df["obs_inceligible"] = (
        (df["wage"] * df["uhrswork"] * 4) <= df["threshold"]
    ).astype(int)
        
    # Create indicator for working 20+ hours per week in data 
    df["obs_work_20pl"] = (df["uhrswork"] >= 20).astype(int)

    # Would working 20 hours/week push income above threshold?
    df["earntoomuch_20hrs"] = ((df["wage1"] * 80) > df["threshold"]).astype(int)
        
    # Would working imputed hours push income above threshold?
    df["earntoomuch_imphrs"] = ((df["wage1"] * df["uhrswork_wr1"] * 4) > df["threshold"]).astype(int)
                
    return elasticity_adjustment, df