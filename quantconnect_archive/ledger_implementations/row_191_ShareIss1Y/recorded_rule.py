# Archived reference snippet; not a standalone algorithm.
def rule(values):
    # Preset own-target expanding z-score, source orientation already in compute.
    average = values.expanding(min_periods=126).mean()
    deviation = values.expanding(min_periods=126).std(ddof=1)
    positions = ((values - average) / deviation.where(deviation > 0)).clip(-2.0, 2.0)
    return positions.where(values.notna())
