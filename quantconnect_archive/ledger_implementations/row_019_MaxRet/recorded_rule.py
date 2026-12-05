# Archived reference snippet; not a standalone algorithm.
def rule(values):
    avg = values.expanding(min_periods=126).mean()
    sd = values.expanding(min_periods=126).std()
    positions = ((values - avg) / sd.where(sd > 0)).clip(-2, 2)
    return positions.where(values.notna())
