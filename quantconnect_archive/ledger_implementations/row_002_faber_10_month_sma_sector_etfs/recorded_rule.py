# Archived reference snippet; not a standalone algorithm.
def rule(values):
    # Long when the monthly price is above its 10-month moving average, in cash when below
    return (values > 0).astype(float).where(values.notna())
