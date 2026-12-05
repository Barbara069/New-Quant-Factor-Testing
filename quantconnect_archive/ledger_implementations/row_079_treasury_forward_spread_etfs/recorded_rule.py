# Archived reference snippet; not a standalone algorithm.
def rule(values):
    # The source gives regressions, not a rule, so the position is AQR's expanding z-score of each ETF's own spread, capped at 2 in
    # size: (spread - its mean so far) / its standard deviation so far, from 36 months of values on.
    mean = values.expanding(min_periods=36).mean()
    deviation = values.expanding(min_periods=36).std()
    return ((values - mean) / deviation).clip(-2, 2)
