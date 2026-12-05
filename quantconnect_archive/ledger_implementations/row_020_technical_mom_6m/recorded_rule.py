# Archived reference snippet; not a standalone algorithm.
def rule(values):
    # OpenAP's decile sort for Mom6m (LS quantile 0.1): long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna())
