# Archived reference snippet; not a standalone algorithm.
def compute():
    # The targets: SPY's constituents on each date. Each row lists the members of the session before its stamp, which is when they're known.
    constituents = qb.universe_history(qb.add_universe(qb.universe.etf(research.spy)), research.start, research.end, flatten=True)
    membership = constituents["weight"].unstack("symbol").notna()
    closes = qb.history(list(membership.columns), membership.index[0] - timedelta(days=14), research.end, Resolution.DAILY, fill_forward=False)["close"].unstack("symbol")
    closes = closes.groupby(closes.index.normalize()).last()
    # Lo and MacKinlay (1988) weekly returns: Wednesday to Wednesday, Thursday when Wednesday isn't a session, then Tuesday
    sessions = closes.index.to_series()
    preference = sessions.dt.dayofweek.map({2: 0, 3: 1, 1: 2}).dropna()
    formation_dates = preference.groupby(sessions.dt.to_period("W-SUN")).idxmin().sort_values()
    weekly_closes = closes.loc[formation_dates.to_numpy()]
    weekly_returns = weekly_closes / weekly_closes.shift(1) - 1
    # Each week's returns are known at the midnight after its last session, the stamp of that session's members
    weekly_returns.index = weekly_returns.index + timedelta(days=1)
    is_member = membership.reindex(index=weekly_returns.index, columns=weekly_returns.columns, fill_value=False).astype(bool)
    member_returns = weekly_returns.where(is_member)
    # Lo and MacKinlay (1990), eq. 3.1 with k = 1: minus the stock's return in excess of the equal-weighted return of the members
    market_return = member_returns.mean(axis=1)
    return -member_returns.sub(market_return, axis=0)
