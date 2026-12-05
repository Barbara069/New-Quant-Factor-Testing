# Archived reference snippet; not a standalone algorithm.
def rule(pairs):
    # The paper's bands on s (the value is -s): buy to open when s < -1.25, sell to open when s > 1.25, close a long when s > -0.50,
    # close a short when s < 0.75. No new trade, and an open one closed, while kappa is at most 252/30, and a pair starts flat again
    # after a date it isn't listed on (its stock left the ETF).
    order = np.lexsort((pairs.index.get_level_values("time").values, pairs.index.get_level_values("b").map(str).values, pairs.index.get_level_values("a").map(str).values))
    ordered = pairs.iloc[order]
    session_numbers = pd.Index(np.sort(pairs.index.get_level_values("time").unique())).get_indexer(ordered.index.get_level_values("time"))
    keys = (ordered.index.get_level_values("a").map(str) + "|" + ordered.index.get_level_values("b").map(str)).values
    scores, allowed = -ordered["value"].to_numpy(), ordered["kappa_ok"].to_numpy()
    positions = np.zeros(len(ordered))
    state, last_key, last_session = 0.0, None, -2
    for i in range(len(ordered)):
        if keys[i] != last_key or session_numbers[i] != last_session + 1:
            state = 0.0
        last_key, last_session = keys[i], session_numbers[i]
        s = scores[i]
        if not allowed[i] or not np.isfinite(s):
            state = 0.0
        elif state == 0.0:
            state = 1.0 if s < -1.25 else (-1.0 if s > 1.25 else 0.0)
        elif state == 1.0 and s > -0.50:
            state = 0.0
        elif state == -1.0 and s < 0.75:
            state = 0.0
        positions[i] = state
    return pd.Series(positions, index=ordered.index).reindex(pairs.index)
