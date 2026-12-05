# Archived reference snippet; not a standalone algorithm.
def rule(values):
    # The source gives no trading rule (it reports predictive regressions), so the position is AQR's expanding z-score of the value,
    # capped at 2 in size: (VRP - its mean so far) / its standard deviation so far, from 36 months of values on.
    mean = values.expanding(min_periods=36).mean()
    deviation = values.expanding(min_periods=36).std()
    return ((values - mean) / deviation).clip(-2, 2)
