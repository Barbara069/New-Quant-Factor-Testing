# Archived reference snippet; not a standalone algorithm.
def rule(values):
    # The value's sign: long the above-average scores, short the below-average, the average out
    return np.sign(values)
