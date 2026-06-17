from .income_calculator import income_calc
from .eitc_calculator import eitc_calc

def dhoursworked_calc(
        adults, 
        adults_mdcd,
        kids, 
        disabled_adults, 
        disabled_kids,
        hours_obs, 
        hours_imp,
        hiuhours_obs,
        hiuhours_imp,
        hhinc_obs,
        hhinc_imp,
        exempt,
        spouse_exempt,
        policy_dict_cl, 
        policy_dict_option, 
        alt_cov_rates_dict, 
        mdcd_val_dict, 
        fpl_dict,
        subgrp,
        wr,
        general_dict,
        eitc_params,
):

    """
    This function calculates the percentage change in hours worked expected for each 
    microdata observation due to a policy change from current law. 

    The change in hours is calculated as the sum of the income channel and the 
    substitution channel: 

    Substitution Channel:
      Measures how much the policy changes the financial return to working
      more. Compares the income gap between observed and imputed hours
      under current law vs. the policy option. Scaled by the structural 
      substitution elasticity.

      Formula:
        subtitution_channel = substitution_elasticity
                      × [(income_option_imp - income_option_obs)
                         - (income_cl_imp - income_cl_obs)]
                         / ((income_cl_imp + EITC_imp/12) - (income_cl_obs - EITC_obs/12))

    Income Channel:
      Measures how, holding hours worked constant, a change in income 
      (e.g., losing Medicaid) affects labor supply. Losing Medicaid reduces
      non-wage income, which increases labor supply via a negative income effect.
      Scaled by the structural income elasticity (negative).
  
      Formula:
        income_channel = income_elasticity
                      × (income_option_obs - income_cl_obs)
                      / (income_cl_obs + EITC_obs/12 + CTC + TANF [+ SSI for disabled])

    Notes: 
      - In the formulas above, income_* variables include earnings and the value of 
        health insurance
      - If hours_obs == hours_imp, dhoursworked is set to 0.
        This reflects the assumption that only marginal workers (whose imputed
        hours differ from observed hours) respond to policy changes.

    Parameters
    ----------
    adults : int
        Number of adults in the household.
    adults_mdcd : int
        Number of adults on Medicaid in the household.
    kids : int
        Number of children in the household (0–5).
    disabled_adults : int
        Number of disabled adults in the household.
    disabled_kids : int 
        Number of disabled kids in the household.
    hours_obs : float
        Observed weekly hours worked by the individual.
    hours_imp : float
        Imputed weekly hours worked by the individual (counterfactual).
    hiuhours_obs : float
        Observed total weekly hours worked in the health insurance unit (HIU).
    hiuhours_imp : float
        Imputed total weekly hours worked in the HIU.
    hhinc_obs : float
        Observed HIU income corresponding to observed hours and wages.
    hhinc_imp : float
        Imputed HIU income corresponding to imputed hours and wages.
    exempt :  int
        Indicator for whether the individual is exempt from work requirements.
    spouse_exempt : int
        Indicator for whether the spouse is exempt from work requirements.
    policy_dict_cl : dict
        Medicaid eligibility rules under current law.
    policy_dict_option : dict
        Medicaid eligibility rules under the policy option.
    alt_cov_rates_dict : dict
        Dictionary (by FPL category) of shares of individuals losing Medicaid
        who obtain alternative coverage (e.g., ESI, Marketplace, or both).
    mdcd_val_dict : dict
        Dollar value of Medicaid benefits by eligibility type.
    fpl_dict : dict
        Federal Poverty Level thresholds dictionary.
    subgrp : {"adults", "children"}
        Subgroup identifier used in income and eligibility calculations.
    wr : int
        Indicator for whether work requirements apply.
            
    Returns
    -------
    dhoursworked : float
        Total percentage change in hours worked due to the policy
        (income channel + substitution channel). Set to 0 if
        hours_obs == hours_imp.
    income_option_imp : float
        Income under the policy option with imputed hours.
    income_option_obs : float
        Income under the policy option with observed hours.
    income_cl_imp : float
        Income under current law with imputed hours.
    income_cl_obs : float
        Income under current law with observed hours.
    eitc : float
        Annual Earned Income Tax Credit based on observed income.
    spouse_hours_imp : float
        Imputed weekly hours worked by the spouse (HIU total minus individual).
    spouse_hours_obs : float
        Observed weekly hours worked by the spouse.
    mdcd_elig_cl_obs : int or bool
        Individual Medicaid eligibility under current law with observed hours.
    spouse_mdcd_elig_cl_obs : int or bool
        Spouse Medicaid eligibility under current law with observed hours.
    mdcd_elig_option_obs : int or bool
        Individual Medicaid eligibility under the policy with observed hours.
    spouse_mdcd_elig_option_obs : int or bool
        Spouse Medicaid eligibility under the policy with observed hours.
    mdcd_elig_cl_imp : int or bool
        Individual Medicaid eligibility under current law with imputed hours.
    spouse_mdcd_elig_cl_imp : int or bool
        Spouse Medicaid eligibility under current law with imputed hours.
    mdcd_elig_option_imp : int or bool
        Individual Medicaid eligibility under the policy with imputed hours.
    spouse_mdcd_elig_option_imp : int or bool
        Spouse Medicaid eligibility under the policy with imputed hours.
    income_channel : float
        Percentage change in hours worked attributable to the income channel.
    substitution_channel : float
        Percentage change in hours worked attributable to the substitution channel.
    """

    spouse_hours_obs = hiuhours_obs - hours_obs
    spouse_hours_imp = hiuhours_imp - hours_imp
    
    # Calculate income under CL with observed hours and wages
    income_cl_obs, mdcd_elig_cl_obs, spouse_mdcd_elig_cl_obs, mdcd_val_cl_obs, alt_cov_val_cl_obs = income_calc(
                                adults,
                                adults_mdcd,
                                kids,
                                disabled_adults,
                                disabled_kids,
                                hhinc_obs,
                                hours_obs,
                                spouse_hours_obs,
                                exempt, 
                                spouse_exempt, 
                                policy_dict_cl, 
                                alt_cov_rates_dict,
                                mdcd_val_dict,
                                fpl_dict,
                                subgrp,
                                wr,
                                cl = 1,
                                general_dict=general_dict)

    # Calculate income under CL with imputed hours and wages
    income_cl_imp, mdcd_elig_cl_imp, spouse_mdcd_elig_cl_imp, mdcd_val_cl_imp, alt_cov_val_cl_imp = income_calc(
                                adults,
                                adults_mdcd,
                                kids,
                                disabled_adults,
                                disabled_kids,
                                hhinc_imp,
                                hours_imp,
                                spouse_hours_imp,
                                exempt, 
                                spouse_exempt, 
                                policy_dict_cl, 
                                alt_cov_rates_dict,
                                mdcd_val_dict,
                                fpl_dict,
                                subgrp,
                                wr,
                                cl = 1,
                                general_dict=general_dict)

    # Calculate income under policy with observed hours and wages
    income_option_obs, mdcd_elig_option_obs, spouse_mdcd_elig_option_obs, mdcd_val_option_obs, alt_cov_val_option_obs = income_calc(
                                adults,
                                adults_mdcd,
                                kids,
                                disabled_adults,
                                disabled_kids,
                                hhinc_obs,
                                hours_obs,
                                spouse_hours_obs,
                                exempt, 
                                spouse_exempt, 
                                policy_dict_option, 
                                alt_cov_rates_dict,
                                mdcd_val_dict,
                                fpl_dict,
                                subgrp,
                                wr,
                                cl = 0,
                                general_dict=general_dict)

    # Calculate income under policy with imputed hours and wages
    income_option_imp, mdcd_elig_option_imp, spouse_mdcd_elig_option_imp, mdcd_val_option_imp, alt_cov_val_option_imp = income_calc(
                                adults,
                                adults_mdcd,
                                kids,
                                disabled_adults,
                                disabled_kids,
                                hhinc_imp,
                                hours_imp,
                                spouse_hours_imp,
                                exempt, 
                                spouse_exempt, 
                                policy_dict_option, 
                                alt_cov_rates_dict,
                                mdcd_val_dict,
                                fpl_dict,
                                subgrp,
                                wr,
                                cl = 0,
                                general_dict=general_dict)

    # Calculate EITC from observed data
    eitc_obs = eitc_calc(hhinc_obs,
                     eitc_params,
                     adults,
                     kids)
    # Calculate EITC from imputed data
    eitc_imp = eitc_calc(hhinc_imp,
                     eitc_params,
                     adults,
                     kids)
    
    # Calculate CTC and TANF/general assistance at a monthly level 
    ctc = kids * general_dict['ann_ctc_value'] / 12
    if kids != 0:
        otherinc = general_dict['ann_tanf_value'] / 12
    else:
        otherinc = 0
    
    # Substitution channel 
    if (income_cl_imp - income_cl_obs) != 0:
        rtw0_denom = max((income_cl_imp + eitc_imp/12) - (income_cl_obs + eitc_obs/12),
                         general_dict["min_rtw0"])
        substitution_channel = (
            general_dict['substitution_elasticity'] 
            * ((income_option_imp - income_option_obs) 
            - (income_cl_imp - income_cl_obs)) 
            / rtw0_denom
        )
    elif (income_cl_imp - income_cl_obs) == 0:
        substitution_channel = 0

    # Income channel
    if subgrp == "disabled":
        if (income_cl_obs + eitc_obs/12 + ctc + otherinc + (general_dict['avg_ssi']*general_dict['shr_disabled_ssi']/12)) == 0:
            raise ValueError("Denominator for disabled income channel calculation is 0, cannot calculate income channel.")
        
        income_channel = ( 
            general_dict['income_elasticity']
            * (income_option_obs - income_cl_obs) 
            / (income_cl_obs 
               + eitc_obs/12 
               + ctc 
               + otherinc 
               +(general_dict['avg_ssi']*general_dict['shr_disabled_ssi']/12))
        )
    else: 
        if (income_cl_obs + eitc_obs/12 + ctc + otherinc) == 0:
            raise ValueError("Denominator for income channel calculation is 0, cannot calculate income channel.")
        
        income_channel = ( 
            general_dict['income_elasticity']
            * (income_option_obs - income_cl_obs) 
            / (income_cl_obs + eitc_obs/12 + ctc + otherinc)
        )
    
    # Aggregate into just one term
    dhoursworked = substitution_channel + income_channel

    # Set total hours change to 0 for inframarginal workers (observed == imputed hours).
    # Note: income_channel and substitution_channel are still computed and returned
    # for diagnostic purposes, but dhoursworked is zeroed out.
    if (hours_imp == hours_obs): 
        dhoursworked = 0

    return (dhoursworked, 
            income_option_imp, income_option_obs, income_cl_imp, income_cl_obs, 
            eitc_obs, eitc_imp, 
            spouse_hours_imp, spouse_hours_obs, 
            mdcd_elig_cl_obs, spouse_mdcd_elig_cl_obs, 
            mdcd_elig_option_obs, spouse_mdcd_elig_option_obs, 
            mdcd_elig_cl_imp, spouse_mdcd_elig_cl_imp, 
            mdcd_elig_option_imp, spouse_mdcd_elig_option_imp, 
            mdcd_val_cl_obs, alt_cov_val_cl_obs,
            mdcd_val_cl_imp, alt_cov_val_cl_imp, 
            mdcd_val_option_obs, alt_cov_val_option_obs,
            mdcd_val_option_imp, alt_cov_val_option_imp, 
            income_channel, substitution_channel
        )