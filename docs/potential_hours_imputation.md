
# Imputation Rules for Potential Hours Worked

This file summarizes the rules used for imputing potential hours in CBO's Medicaid labor supply model. 

Potential hours (`uhrswork_wr1` for work requirements, `uhrswork1` for other policies that lead to coverage changes, like ending eligibility) are assigned based on observed hours under current law. The two policy types use different thresholds for what counts as "full-time":

- **Work requirements**: full-time threshold is **≥ 20 hours per week**
- **Ending eligibility**: full-time threshold is **≥ 35 hours per week**

### Single-Adult HIUs

| Current law hours | Imputed potential hours |
|---|---|
| Not working (0 hours) | Imputed from the distribution of hours among all employed individuals |
| Working part-time | Imputed from the distribution of hours among full-time employed individuals |
| Working full-time | No change (potential hours = observed hours) |

### Two-Adult HIUs

At most **one adult** in a two-adult HIU is assigned potential hours higher than current law hours. Hours are determined jointly for the HIU. The primary worker is used as the reference individual when neither adult is working.

| Current law situation | Imputed potential hours |
|---|---|
| Neither adult working | Primary worker's hours imputed from distribution of all employed individuals |
| One adult working part-time | That adult's hours imputed to full-time |
| One adult working full-time, one not working | Non-working adult's hours imputed from distribution of all employed individuals |
| Both adults working part-time | Primary worker's hours imputed to full-time |
| One adult working full-time, one part-time | Part-time worker's hours imputed to full-time |
| Both adults working full-time | No change (potential hours = observed hours for both) |

