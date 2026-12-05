# Archived reference snippet; not a standalone algorithm.
def compute():
    # The targets: SPY's constituents on each date, known at the midnight after each session
    constituents = qb.universe_history(qb.add_universe(qb.universe.etf(research.spy)), research.start, research.end, flatten=True)
    membership = constituents["weight"].unstack("symbol").notna()
    # Each day's FINRA short sale volume file, stamped 18:00 of its trade date when FINRA publishes it
    finra = qb.history([qb.add_data(FINRAShortSaleVolume, s).symbol for s in membership.columns],
                       membership.index[0] - timedelta(days=30), research.end, Resolution.DAILY, fill_forward=False)
    if len(finra) == 0:
        return pd.DataFrame(index=membership.index[membership.index <= research.end], columns=membership.columns, dtype=float)
    # One row per stock per trade date: keep the last of the day's deliveries when the file was revised
    days = pd.DatetimeIndex(finra.index.get_level_values(1)).normalize()
    finra = finra[~pd.MultiIndex.from_arrays([finra.index.get_level_values(0), days]).duplicated(keep="last")]
    short = finra["shortvolume"].unstack(level=0)
    short.columns = [c.underlying for c in short.columns]
    total = finra["totalvolume"].unstack(level=0)
    total.columns = [c.underlying for c in total.columns]
    # Attribute each row to the session of its trade date, stamped at the midnight after that session
    stamps = pd.Series(membership.index, index=pd.DatetimeIndex(membership.index).normalize() - timedelta(days=1))
    mapped = stamps.reindex(short.index.normalize())
    short = short[mapped.notna().to_numpy()]
    total = total[mapped.notna().to_numpy()]
    short.index = pd.DatetimeIndex(mapped.dropna())
    total.index = short.index
    short = short.reindex(membership.index, columns=membership.columns)
    total = total.reindex(membership.index, columns=membership.columns)
    # The stock's short volume over the prior five sessions over its total volume, negated
    ratio = -(short.rolling(5, min_periods=5).sum() / total.rolling(5, min_periods=5).sum()).shift(1)
    # Each value: the stock's rank among that session's constituents, so heavily shorted stocks rank lowest
    return ratio.where(membership).rank(axis=1, pct=True)[lambda x: x.index <= research.end]
