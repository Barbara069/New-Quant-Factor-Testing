# Archived reference snippet; not a standalone algorithm.
def rule(values):
    # Preset sign fallback (Moskowitz, Ooi and Pedersen, 2012); high values are long.
    return np.sign(values)
