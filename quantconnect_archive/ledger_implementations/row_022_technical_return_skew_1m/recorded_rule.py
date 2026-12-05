# Archived reference snippet; not a standalone algorithm.
def rule(values):
    # OpenAP's quintile sort for ReturnSkew (LS quantile 0.2): long the top fifth, short the bottom fifth
    return pd.DataFrame(np.select([values > 0.3, values <= -0.3], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna())
