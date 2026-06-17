def readin_params(parent_dir):
    """ 
    Load all parameters and data needed for Medicaid labor supply analysis.
    
    This function reads parameters from YML files and organizes them into
    structured dictionaries for use in the main analysis. It handles:
    - General modeling parameters (elasticities, etc.)
    - Policy-specific parameters (for work requirements vs policies that lead to coverage loss)
    - Medicaid valuation parameters
    - Alternative health insurance coverage rates
    - EITC formula parameters
    - Average earnings of affected units (adults or HIUs, depending on policy)
    - Number of people or HIUs affected by the policies

    The function also reads in the cleaned microdata CSV to be used in the elasticity calculations. 
    
    Parameters
    ----------
    parent_dir : Path
        Path to main project directory containing /parameters and /inputs folders
    
    Returns
    -------
    main_dict : dictionary
        Dictionary of dictionaries of main modeling parameters for each policy and population.

    general_dict : dictionary 
        Dictionary of universal parameters, like base elasticities and 
        specifying the programs
    
    policy_dict: dictionary 
        Dictionary of dictionaries with key policy parameters, by current law,
        work requirements, and if Medicaid eligibility ended.

    mdcd_value_dict : dictionary
        Dollar value of Medicaid by enrollment type.
    
    alt_cov_rates_dict : dictionary
        Dictionary of dictionaries with the share of people losing Medicaid who 
        get insurance through other means, by % FPL categories. The nested 
        dictionaries represent the share who get insurance through ESI vs  Marketplace,
        separately for ending eligibility policies and work requirements 
      
    wr : float 
        Equal to 1 if evaluating as a work requirement, 0 if another policy

    eitc_params : dictionary
        Dictionary of dictionaries with the key EITC parameters, by family size: 
        the maximum credit, the phase-in rate, at what income the phase-out 
        starts, and the phase-out rate.
    
    shr_with_kids : pd.Series
        Share of enrollees with children by Medicaid eligibility type
        (used for work incentive adjustments)

    average_earnings : dictionary of dataframes
        Each dataframe contains the average earnings for each year of the budget window. 
        The dictionary has three keys: "ee" for non-work-requirement policies that lead to 
        changes in enrollment (i.e., "ending eligibility), "wr parents" for work requirement 
        scenarios for parents, and "wr childless adults" for work requirement scenarios for 
        childless adults. For work requirements, the average earnings are per adult. For other
        policies that lead to coverage changes, the average earnings are per HIU, separately
          by Medicaid eligibility pathway. 

    number_affected : dictionary of dataframes
        Each dataframe contains the number of affected units for each year of the budget window. 
        The dictionary has three keys: "ee" for non-work-requirement policies that lead to 
        changes in enrollment (i.e., "ending eligibility), "wr parents" for work requirement 
        scenarios for parents, and "wr childless adults" for work requirement scenarios for 
        childless adults. For work requirements, the number is that of affected adults. For other
        policies that lead to coverage changes, the number is of affected HIUs, separately by 
        Medicaid eligibility pathway.

    microdata : dataframe
        A dataframe with the cleaned microdata for work requirement and other policy scenarios, 
        ready for use in elasticity calculations. 
    
    """

    import pandas as pd
    import yaml
    
    # ========================================================================
    # SECTION 1: Load main specification parameters from YAML
    # ========================================================================
    # specification_params.yml is the master parameter file. It contains general
    # modeling parameters (elasticities, FPL thresholds, etc.) and the names of
    # all other policy-specific input files loaded below.

    yml_path = parent_dir / "parameters" / "specification_params.yml"
    with open(yml_path, "r") as f:
        spec_params = yaml.safe_load(f)



    # ========================================================================
    # SECTION 2: Organize parameters by type
    # ========================================================================

    # general_dict: numeric modeling assumptions. All numeric values returned as floats.
    general_dict = {
        k: float(v) for k, v in spec_params["params"]["general"].items()
    }

    # inputs_dict: file name strings for all other parameter files.
    inputs_dict = dict(spec_params["params"]["inputs"])



    # ========================================================================
    # SECTION 3: Determine policy type and load policy-specific parameters
    # ========================================================================

    # work_requirement == 1: analyzing a Medicaid work requirement policy.
    # work_requirement == 0: analyzing another Medicaid policy that changes coverage
    # This flag controls which parameter file is loaded and which elasticity
    # adjustments are applied downstream in medicaid_elasticity.py.
    wr = float(spec_params["params"]["run"]["work_requirement"])

    if wr == 1:
        # parents == 1: analyzing a Medicaid work requirement policy for parents.
        # parents == 0: analyzing a Medicaid work requirement policy for childless adults.
        parents = float(spec_params["params"]["run"]["parents"])

    # Load the population-level parameter file appropriate for the policy type.
    # params_wr.csv has one row per analyzed population (parents, childless adults).
    # params_op.csv has one row for the non-WR policy.
    if wr == 1:
        wr_yml_path = parent_dir / "parameters" / inputs_dict["wr_params_file"]
        with open(wr_yml_path, "r") as f:
            tmpdict = yaml.safe_load(f)["params"]
        if parents == 1:
            main_dict = tmpdict["parents"]
        if parents == 0:    
            main_dict = tmpdict["abawds"]
    else:
        ee_yml_path = parent_dir / "parameters" / inputs_dict["ee_params_file"]
        with open(ee_yml_path, "r") as f:
            main_dict = yaml.safe_load(f)["params"]
        



    # ========================================================================
    # SECTION 4: Load policy-invariant parameter files
    # ========================================================================

    # EITC phase-in/phase-out rates and maximum credits by family composition.
    # Used in medicaid_elasticity.py to compute the marginal tax rate faced by
    # individuals considering increasing their earnings.
    eitc_yml_path = parent_dir / "parameters" / inputs_dict["eitc_params"]
    with open(eitc_yml_path, "r") as f:
        eitc_yml = yaml.safe_load(f)
    eitc_params = eitc_yml["params"]

    # Share of HIUs with children by Medicaid eligibility pathway (e.g., adults
    # newly eligible, previously eligible). Used to weight family-composition
    # elasticity adjustments for non-work-requirement policies.
    share_kids_yml_path = parent_dir / "parameters" / inputs_dict["share_kids_file"]
    with open(share_kids_yml_path, "r") as f:
        share_kids_yml = yaml.safe_load(f)
    share_with_kids = pd.Series(share_kids_yml["params"], name="shr_with_kids")
    share_with_kids.index.name = "medicaid_eligibility_type"

    # Dollar value of Medicaid benefits by eligibility pathway. Used 
    # in the income- and substitution-channel calculations.
    mdcd_value_yml_path = parent_dir / "parameters" / inputs_dict["mdcd_value_file"]
    with open(mdcd_value_yml_path, "r") as f:
        mdcd_value_yml = yaml.safe_load(f)
    mdcd_value_dict = mdcd_value_yml["params"]
    
    

    # ========================================================================
    # SECTION 5: Load parameter files that vary by policy
    # ========================================================================

    # Policy regime parameters: eligibility thresholds, work hours requirements, 
    # and whether children retain coverage if parents fail work requirements.
    # Contains subdictionaries showing how these parameters vary under current law,  
    # a proposed work requirement policy, and end_eligibility (a policy leading 
    # to coverage losses).
    policy_yml_path = parent_dir / "parameters" / inputs_dict["policy_param_file"]
    with open(policy_yml_path, "r") as f:
        yml_data = yaml.safe_load(f)
    policy_dict = yml_data["params"]
    
    # Share of people who lose Medicaid and gain coverage elsewhere (ESI or
    # Marketplace), by FPL bracket. Separate columns for work requirement vs.
    # ending-eligibility scenarios. Used in the income-channel calculation.
    alt_cov_yml_path = parent_dir / "parameters" / inputs_dict["alt_cov_file"]
    with open(alt_cov_yml_path, "r") as f:
        alt_cov_yml = yaml.safe_load(f)
    alt_cov_rates_dict = alt_cov_yml["params"]
      
    # Average earnings of affected units for each year of the budget window.
    # "ee": per HIU, by eligibility pathway (policies that lead to coverage losses).
    # "wr parents" / "wr childless adults": per adult (work requirement policies).
    avg_ee_yml_path = parent_dir / "parameters" / inputs_dict["avg_ee_earnings_file"]
    with open(avg_ee_yml_path, "r") as f:
        avg_ee_yml = yaml.safe_load(f)
    earnings_ee = pd.DataFrame.from_dict(avg_ee_yml["params"], orient="index")
    earnings_ee.index.name = "medicaid_eligibility_type"
    earnings_ee.columns = earnings_ee.columns.map(str)

    avg_wr_parents_yml_path = parent_dir / "parameters" / inputs_dict["avg_wr_earnings_file_parents"]
    with open(avg_wr_parents_yml_path, "r") as f:
        avg_wr_parents_yml = yaml.safe_load(f)
    earnings_wr_parents = pd.DataFrame([avg_wr_parents_yml["params"]])
    earnings_wr_parents.columns = earnings_wr_parents.columns.map(str)

    avg_wr_childless_yml_path = parent_dir / "parameters" / inputs_dict["avg_wr_earnings_file_childless"]
    with open(avg_wr_childless_yml_path, "r") as f:
        avg_wr_childless_yml = yaml.safe_load(f)
    earnings_wr_childless = pd.DataFrame([avg_wr_childless_yml["params"]])
    earnings_wr_childless.columns = earnings_wr_childless.columns.map(str)

    average_earnings = {
        "ee": earnings_ee,
        "wr parents": earnings_wr_parents, 
        "wr childless adults": earnings_wr_childless
    }

    # Number of affected units for each year of the budget window.
    # "ee": affected HIUs by eligibility pathway (policies that lead to coverage losses).
    # "wr parents" / "wr childless adults": affected adults (work requirement policies).
    num_ee_yml_path = parent_dir / "parameters" / inputs_dict["number_affected_ee_file"]
    with open(num_ee_yml_path, "r") as f:
        num_ee_yml = yaml.safe_load(f)
    number_affected_ee = pd.DataFrame.from_dict(num_ee_yml["params"], orient="index")
    number_affected_ee.index.name = "0"  # Preserve original CSV index column name
    number_affected_ee.columns = number_affected_ee.columns.map(str)

    num_wr_parents_yml_path = parent_dir / "parameters" / inputs_dict["number_affected_wr_file_parents"]
    with open(num_wr_parents_yml_path, "r") as f:
        num_wr_parents_yml = yaml.safe_load(f)
    number_affected_wr_parents = pd.DataFrame([num_wr_parents_yml["params"]])
    number_affected_wr_parents.columns = number_affected_wr_parents.columns.map(str)

    num_wr_childless_yml_path = parent_dir / "parameters" / inputs_dict["number_affected_wr_file_childless"]
    with open(num_wr_childless_yml_path, "r") as f:
        num_wr_childless_yml = yaml.safe_load(f)
    number_affected_wr_childless = pd.DataFrame([num_wr_childless_yml["params"]])
    number_affected_wr_childless.columns = number_affected_wr_childless.columns.map(str)

    number_affected = {
        "ee": number_affected_ee,
        "wr parents": number_affected_wr_parents, 
        "wr childless adults": number_affected_wr_childless
    }

    # Cleaned CPS microdata used in elasticity calculations. Contains observed and 
    # counterfactual wage/hours variables needed to compute individual-level 
    # labor supply responses.
    microdata = pd.read_csv(
        parent_dir / "inputs" / inputs_dict["microdata_file"],
        index_col = False    
    )
    
    return (
        main_dict, 
        general_dict,
        policy_dict, 
        mdcd_value_dict,
        alt_cov_rates_dict,
        wr,
        eitc_params,
        share_with_kids,
        average_earnings,
        number_affected,
        microdata,
    )

