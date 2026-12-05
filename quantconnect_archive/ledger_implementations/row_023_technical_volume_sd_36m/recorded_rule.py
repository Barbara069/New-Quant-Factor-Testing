# Archived reference snippet; not a standalone algorithm.
def rule(values):
    # OpenAP's default quintile sort for VolSD (LS quantile blank): long the top fifth, short the bottom fifth
    return pd.DataFrame(np.select([values > 0.3, values <= -0.3], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna())
