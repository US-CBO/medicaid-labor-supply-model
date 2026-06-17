def convert_str_to_float(dictionary):
    """
    Convert numeric string values in dictionary to floats.

    Non-numeric strings are left as-is. This handles parameter files
    where some values are numbers and others are file names.

    Parameters
    ----------
    dictionary : dictionary
        With potentially non-numeric values

    Returns
    -------
    dictionary : dictionary
        With all numeric values in float format

    """
    converted = {}
    for key, value in dictionary.items():
        try:
            converted[key] = float(value)
        except ValueError:
            converted[key] = value
    
    return converted