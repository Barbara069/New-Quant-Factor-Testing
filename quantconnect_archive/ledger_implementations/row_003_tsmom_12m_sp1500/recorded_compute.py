# Archived reference snippet; not a standalone algorithm.
def compute():
    # The targets: the stocks in SPY, MDY or IJR on each date. Each row lists the members of the session before its stamp, so stamp it at the start of that session.
    memberships = []
    for ticker in ["SPY", "MDY", "IJR"]:
        etf = qb.add_equity(ticker, Resolution.DAILY).symbol
        constituents = qb.universe_history(qb.add_universe(qb.universe.etf(etf)), research.start, research.end, flatten=True)
        membership = constituents["weight"].unstack("symbol").notna().astype(float)
        membership.index = membership.index - timedelta(days=1)
        memberships.append(membership)
    # On every date any of the three lists, each ETF's latest list; a stock is a target when it is in at least one of them
    dates = memberships[0].index.union(memberships[1].index).union(memberships[2].index)
    is_member = pd.concat([membership.reindex(dates, method="ffill") for membership in memberships], axis=1).fillna(0)
    is_member = is_member.T.groupby(level=0).max().T
    closes = qb.history(list(is_member.columns), is_member.index[0] - timedelta(days=400), research.end, Resolution.DAILY)["close"].unstack("symbol")
    # Each session's value: the stock's return over the past 252 sessions, to the close of the session before
    returns = (closes / closes.shift(252) - 1).reindex(is_member.index, method="ffill")
    # A column per stock that was ever a constituent, so each is a target. A stock gets a value only on the sessions it's a constituent.
    return returns.where(is_member.reindex(columns=returns.columns).fillna(0) > 0)
