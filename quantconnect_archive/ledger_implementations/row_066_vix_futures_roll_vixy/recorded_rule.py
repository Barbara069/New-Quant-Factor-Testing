# Archived reference snippet; not a standalone algorithm.
def rule(values):
    # The source's base case: sell when the daily roll is above 0.10 (a value below -0.10), buy when it's below -0.10 (a value above
    # 0.10), hold each trade for 5 business days, and after an exit enter the next trade on a later day the condition holds. Each row's
    # position is held over the next session, so a trade entered at a session's close is held for the 5 sessions after it.
    positions = pd.DataFrame(np.nan, index=values.index, columns=values.columns)
    for column in values.columns:
        state, held, out = 0, 0, []
        for value in values[column].to_numpy():
            if state != 0 and held == 5:
                state, held = 0, 0
                out.append(0.0)
                continue
            if state == 0 and np.isfinite(value):
                state = -1 if value < -0.10 else (1 if value > 0.10 else 0)
            if state != 0:
                held += 1
            out.append(float(state))
        positions[column] = out
    return positions.where(values.notna() | (positions != 0))
