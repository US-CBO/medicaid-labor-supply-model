"""
Description: Estimate the change in earnings (in millions of dollars) in 
response to changes in Medicaid policies
"""  

from pathlib import Path
from readin_parameters import readin_params 
from elasticity_adjustments import elasticity_adjustments
from export_results import export

parent_dir = Path(__file__).parent.parent

# =======================================================================
# Main model 
# =======================================================================

(main_dict, 
general_dict,
policy_dict, 
mdcd_value_dict, 
alt_cov_rates_dict,
wr, 
eitc_params,
shr_with_kids,
average_earnings,
number_affected,
microdata, 
) = readin_params(parent_dir)

# Get labor supply response parameter
# elasticity_adjustments() applies dhoursworked_calc() to each microdata row
# under two scenarios (work requirements or ending eligibility, both relative to current law),
# computes weighted-average hours responses by subgroup, and returns scaling
# factors that translate the base literature elasticity to the specific policy
# and population being analyzed.
elasticity_adjustment, df = elasticity_adjustments(
    general_dict=general_dict,
    param_dict=main_dict,
    policy_dict=policy_dict,
    alt_cov_rates_dict=alt_cov_rates_dict,
    mdcd_val_dict=mdcd_value_dict,
    eitc_params=eitc_params,
    shr_with_kids=shr_with_kids,
    wr=wr,
    microdata=microdata,
)

percent_earnings_change = general_dict["mdcd_base_elasticity"] * elasticity_adjustment

# Calculate aggregate change in earnings and export to CSVs
export(
    parent_dir,
    main_dict,
    percent_earnings_change,
    average_earnings,
    number_affected,
    wr,
)