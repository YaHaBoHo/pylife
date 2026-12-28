def clamp(v, vmin, vmax):
    """
    Brings a value back between two limits.

    :param v: Value to limit.
    :param vmin: Lowest value allowed.
    :param vmax: Highest value allowed.
    :return: The value, or the limit it exceeds.
    """
    return min(max(v, vmin), vmax)
