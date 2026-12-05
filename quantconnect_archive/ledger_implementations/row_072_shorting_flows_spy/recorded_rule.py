# Archived reference snippet; not a standalone algorithm.
def rule(values):
    # Each session's portfolio: long the lowest-shorting quintile, short the highest
    quintile = pd.DataFrame(np.select([values >= 0.8, values <= 0.2], [1.0, -1.0], 0.0), index=values.index, columns=values.columns)
    # The position on a session is the average of the 20 portfolios formed over the 20 sessions before it, skipping the most recent day
    position = sum(quintile.shift(k) for k in range(1, 21)) / 20
    # Nothing is held before the first formation, and a target with no value for 20 sessions holds nothing
    history = values.notna().shift(1).fillna(False)
    for k in range(2, 21):
        history = history | values.notna().shift(k).fillna(False)
    return position.where(history)
