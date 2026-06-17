import logging


def export(parent_dir, 
           param_dict, 
           percent_earnings_change,
           average_earnings,
           number_affected, 
           wr):
    
    """
    Calculates the total change in earnings and exports the results to a CSV

    Total change in earnings is calculated as the product of the average earnings,
    the number of affected units, and the percent change in earnings.

    Parameters
    ----------
    parent_dir : str
        File pathway to main repo folder.
        
    param_dict : dictionary 
        Main modeling parameters and relevant file names for the relevant policy
        
    percent_earnings_change : float or series
        Percent change in earnings applied to the policy. Float for work 
        requirements, series for other policies that lead to coverage changes. 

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
     
    wr : float 
        Equal to 1 if evaluating as a work requirement, 0 if another policy
    
    Returns
    -------
    Not applicable. Exports results to csv. 
    
    """

    
    if wr == 1:

        label = param_dict["export_label"]

        if label == "Childless adults":
            avg_earnings = average_earnings["wr childless adults"]
            num_affected = number_affected["wr childless adults"]

        elif label == "Parents":
            avg_earnings = average_earnings["wr parents"]
            num_affected = number_affected["wr parents"]

        else:
            raise ValueError(f"Unrecognized export_label '{label}'. Expected 'Childless adults' or 'Parents'.")

        earnings_change = (
            (avg_earnings * num_affected)
            .mul(percent_earnings_change, axis=0)
            .fillna(0)
        )
        
        with open(parent_dir / "outputs" / param_dict["export_file"], "w") as f: 
            f.write("Change in earnings from Medicaid work requirement policy for " + param_dict["export_label"] + "\n")
            f.write("Percent change in earnings used: " + str(round(100*percent_earnings_change,3)) + " \n")
            f.write(" \n")
            f.write("Average earnings per affected adult \n")
            avg_earnings.to_csv(f, float_format = "%.2f", lineterminator="\n", index=False)
            f.write("Number of adults affected (millions) \n")
            num_affected.to_csv(f, float_format = "%.2f", lineterminator="\n", index=False)
            f.write("Change in earnings (millions) \n")
            earnings_change.to_csv(f, float_format = "%.2f", lineterminator="\n", index=False)
            
    else: 

        avg_earnings = average_earnings["ee"]
        num_affected = number_affected["ee"]

        raw = (avg_earnings * num_affected).mul(percent_earnings_change, axis=0)
        """earnings_change = (
            (avg_earnings * num_affected)
            .mul(percent_earnings_change, axis=0)
            .fillna(0)
        )"""
        if raw.isnull().any().any():
            logging.warning(
                f"NaN values found in earnings change calculation for {param_dict['export_label']}."
                f"before fillna -- check index alignment between avg_earnings, num_affected, and percent_earnings_change."
            )

        earnings_change = raw.fillna(0)
        
        avg_earnings.index.name = None
        num_affected.index.name = None
        earnings_change.index.name = None
        percent_earnings_change.index.name = None
        avg_earnings = avg_earnings.sort_index()
        num_affected = num_affected.sort_index()
        earnings_change = earnings_change.sort_index()
        
        with open(parent_dir / "outputs" / param_dict["export_file"], "w") as f: 
            f.write("Change in earnings from Medicaid policy \n")
            f.write("Percent change in earnings used: \n")
            f.write(round(100*percent_earnings_change,3).to_string(dtype=False) + " \n")
            f.write(" \n")
            f.write("Average earnings per affected HIU \n")
            avg_earnings.to_csv(f, float_format = "%.2f", lineterminator="\n")
            f.write("Number of affected HIUs (millions) \n")
            num_affected.to_csv(f, float_format = "%.2f", lineterminator="\n")
            f.write("Change in earnings (millions) \n")
            earnings_change.to_csv(f, float_format = "%.2f", lineterminator="\n")
