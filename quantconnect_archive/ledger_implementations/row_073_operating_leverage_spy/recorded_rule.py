# Archived reference snippet; not a standalone algorithm.
def rule(values):
    # The value's sign: long the high-operating-leverage half, short the low half
    return np.sign(values)
