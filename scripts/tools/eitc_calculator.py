import logging
from tools.constants import WEEKS_IN_YEAR

def eitc_calc(hhinc, eitc_params, adults = 1, kids = 0):
    
    """ This function calculates the amount of annual EITC someone is eligible for 
    based on wages, hours worked per week, and household composition.
    
    If earnings are below the value for starting the phase out, the 
    EITC is the smaller of the max benefit or earnings times the phase-in 
    rate. If earnings are above the start of the phase-out, the EITC is the 
    the larger of 0 or the maximum credit minus the phase-out rate times 
    the difference between earnings and the beginning of the phase-out region.

    Parameters
    ----------
    hhinc : float
        Weekly income of all adults.
    eitc_params : dict 
        Dictionary of dictionaries by household composition of EITC phase-in
        rates, phase-out rates, maximum benefits, and where the phase-out starts           
    adults : {1, 2}
        Number of adults in the household.             
    kids : int
        Number of children in the household. 

    Returns
    -------
    eitc : float
        The dollar value of EITC.

    """
    if kids > 3: 
        kids = 3
    
    if adults > 2: 
        adults = 2
        logging.warning(
            f"eitc_calculator(): Number of adults exceeds 2. Capping at 2."
        )
        
    adults_key = str(int(adults))
    kids_key = str(int(kids))

    if hhinc < 0: 
        logging.warning(
            f"eitc_calculator(): Negative household income ({hhinc}). Setting EITC to 0."
        )
        eitc = 0

    else: 
        ann_earn = WEEKS_IN_YEAR * hhinc

        if ann_earn <= eitc_params["Start phase-out"][f"{adults_key} adults, {kids_key} kids"]:
            eitc = min(
                ann_earn * eitc_params["Phase-in"][f"{adults_key} adults, {kids_key} kids"],
                eitc_params["Max credit"][f"{adults_key} adults, {kids_key} kids"],
            )
            
        else:
            eitc = max(
                eitc_params["Max credit"][f"{adults_key} adults, {kids_key} kids"]
                - eitc_params["Phase-out"][f"{adults_key} adults, {kids_key} kids"]
                * (ann_earn - eitc_params["Start phase-out"][f"{adults_key} adults, {kids_key} kids"]),
                0,
            )

    return eitc
