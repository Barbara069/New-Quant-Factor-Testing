# Archived reference snippet; not a standalone algorithm.
def rule(values):
    # Source EW deciles: long highest seasonal-return tenth, short lowest tenth.
    return pd.DataFrame(
        np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0),
        index=values.index, columns=values.columns
    ).where(values.notna())
