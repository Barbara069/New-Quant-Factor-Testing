# Archived reference snippet; not a standalone algorithm.
def rule(values):
    # OpenAP SignalDoc: equal-weight monthly long/short quintiles (LS Quantile=0.2).
    # Values are centered ranks: low short interest is high value.
    return pd.DataFrame(
        np.select([values >= 0.3, values <= -0.3], [1.0, -1.0], 0.0),
        index=values.index, columns=values.columns
    ).where(values.notna())
