# Archived reference snippet; not a standalone algorithm.
def rule(values):
    # OpenAP's sort for BidAskSpread (LS quantile 1/7): long the top seventh, short the bottom seventh
    cut = 0.5 - 1 / 7
    return pd.DataFrame(np.select([values > cut, values <= -cut], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna())
