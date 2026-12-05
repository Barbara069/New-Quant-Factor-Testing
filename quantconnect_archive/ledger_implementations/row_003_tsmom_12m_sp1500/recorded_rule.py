# Archived reference snippet; not a standalone algorithm.
def rule(values):
    # Long when the past 12 months' return is positive, short when it is negative
    return np.sign(values)
