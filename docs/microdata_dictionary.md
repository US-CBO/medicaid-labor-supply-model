# Microdata Dictionary: Potential Wages and Hours Worked for Medicaid Enrollees

This file describes the microdata inputs used in CBO's Medicaid labor supply model. This file is defined by the parameter `microdata_file` in `specification_params.yml`. This is used in `elasticity_adjustments.py`.

---

## Source and Sample

All samples are drawn from the 2022-2024 outgoing rotation groups of the [Current Population Survey (CPS) Annual Social and Economic Supplements (ASEC)](https://www.census.gov/data/datasets/time-series/demo/cps/cps-asec.html), limited to adults ages 19 to 64. The data are downloaded from IPUMS CPS, with the underlying source data provided by the United States Census Bureau and the Bureau of Labor Statistics. 

The microdata used in this analysis are a subsample of the IPUMS CPS data available from [cps.ipums.org](https://cps.ipums.org/cps/):

Sarah Flood, Miriam King, Renae Rodgers, Steven Ruggles, J. Robert Warren, Daniel Backman, Etienne Breton, Grace Cooper, Julia A. Rivera Drew, Stephanie Richards, David Van Riper, and Kari C. Williams. IPUMS CPS: Version 13.0 [dataset]. Minneapolis, MN: IPUMS, 2025. [https://doi.org/10.18128/D030.V13.0](https://doi.org/10.18128/D030.V13.0). 

The attached data file is intended only for replication purposes. Individuals are not to redistribute the data without permission. Contact ipums@umn.edu for redistribution requests. For all other uses of these data, please access data directly via cps.ipums.org. 

## Variable Descriptions

### Identifying Variables

| Variable | Description |
|---|---|
| `year` | Survey year |
| `cpsidv` | CPS individual identifier. Together with `year`, uniquely identifies an individual. |
| `serial` | CPS household serial number |
| `hiuid` | Health Insurance Unit (HIU) identifier. Together with `year` and `serial`, uniquely identifies an HIU. |

---

### Work Requirement Exemption Variables

| Variable | Description |
|---|---|
| `exempt_wr` | Indicator: individual is exempt from work requirements for any reason (= 1 if exempt) |
| `spouse_exempt_wr` | Indicator: the other adult in the HIU is exempt from work requirements. Calculated as the sum of `exempt_wr` across all members of the HIU minus the individual's own `exempt_wr`. Equals 0 for single-adult HIUs. Passed to `income_calc()` as `spouse_exempt` to determine the spouse's Medicaid eligibility under a work requirement. |

---

### Labor Supply Variables

All wages are expressed in **2025 dollars**. See [`/docs/potential_hours_imputation.md`](/docs/potential_hours_imputation.md) for more on how potential hours were imputed.

| Variable | Description |
|---|---|
| `uhrswork` | Usual weekly hours worked under current law (observed) |
| `uhrswork_wr1` | Potential weekly hours worked under a **work requirement** policy (imputed) |
| `uhrswork1` | Potential weekly hours worked under **ending eligibility** (e.g., non-work requirement policies that lead to coverage changes) (imputed) |
| `wage` | Hourly wage under current law (observed) |
| `wage1` | Potential hourly wage under policy (imputed) |
| `mrgnlworker_wr` | Indicator: HIU member who might increase labor supply in response to a **work requirement** |
| `mrgnlworker` | Indicator: HIU member who might increase labor supply in response to **ending eligibility** |
| `hiuhrs_obs` |  Total weekly hours worked in HIU under current law (observed) |
| `hiuhrs_imp` | Total weekly hours worked in HIU under the **ending eligibility** counterfactual |
| `hiuhrs_impwr`  | Total weekly hours worked in HIU under the **work-requirement** counterfactual |
| `hiuinc_obs`  | Total weekly HIU earnings under observed current-law hours and wages |
| `hiuinc_imp` | Total weekly HIU earnings under the **ending eligibility** counterfactual |
| `hiuinc_impwr` |  Total weekly HIU earnings under the **work-requirement** counterfactual |

> **There is at most one marginal worker per HIU**: There may be none if all non-disabled workers are already working full time or enough to satisfy a work requirement. 

---

### Household Composition Variables

These variables are used `elasticity_adjustments.py` to determine Medicaid eligibility and health insurance value based on household size, composition and income relative to the FPL.

| Variable | Description |
|---|---|
| `tadults` | Total number of adults in the HIU. For the adult eligibility category, this equals the number of adults enrolled in Medicaid. |
| `tadults_mcaid` | Total number of adults enrolled in Medicaid in the HIU |
| `tkids_mcaid_hiu` | Total number of own children under age 19 enrolled in Medicaid in the HIU. Generally captures all children in the HIU. |
| `tdisabledadt_hiu` | Total number of adults who are disabled and enrolled in Medicaid in the HIU. Only non-zero when `subgrp_calc ==  "disabled"`. |
| `tdisabledkids_hiu` | Total number of own children under age 19 who are disabled and enrolled in Medicaid in the HIU. Only non-zero when `subgrp_calc ==  "disabled"`. |

---

### Demographic Variables

| Variable | Description |
|---|---|
| `earnwt` | Individual survey weight. Used to compute weighted average hours responses for work requirement elasticity adjustments. |
| `parent` | Indicator: individual lives with a child under age 19. |
| `subgrp_calc` | String indicator for the Medicaid eligibility subgroup the observation belongs to. Assigned at load time based on which input file the row came from. Values: `"adults"`, `"children"`, `"disabled"`. Used throughout `elasticity_adjustments.py` to route observations to the correct income calculation. |