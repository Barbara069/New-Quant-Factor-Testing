# Archived reference snippet; not a standalone algorithm.
def rule(values):
    # The value's sign: long the more illiquid half, short the less illiquid half
    return np.sign(values)
