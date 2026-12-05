# Archived reference snippet; not a standalone algorithm.
def compute():
    constituents = qb.universe_history(
        qb.add_universe(qb.universe.etf(research.spy)),
        research.start, research.end, flatten=True
    )
    membership = constituents["weight"].unstack("symbol").notna()
    membership.index = pd.DatetimeIndex(membership.index)
    if membership.index.tz is not None:
        membership.index = membership.index.tz_convert("America/New_York").tz_localize(None)
    membership.index = membership.index - timedelta(days=1)
    membership = membership.sort_index()
    symbols = list(membership.columns)
    month_ends = membership.index.to_series().groupby(
        membership.index.to_period("M")
    ).max()
    parts = []
    for i in range(0, len(symbols), 200):
        bars = qb.history(
            symbols[i:i+200],
            membership.index[0] - timedelta(days=250),
            research.end, Resolution.DAILY, fill_forward=False
        )
        if bars.empty:
            continue
        closes = bars["close"].unstack("symbol")
        times = pd.DatetimeIndex(closes.index)
        if times.tz is not None:
            times = times.tz_convert("America/New_York").tz_localize(None)
        closes.index = (times - pd.Timedelta(nanoseconds=1)).normalize()
        closes = closes[~closes.index.duplicated()].sort_index()
        daily_ret = closes.pct_change(fill_method=None)
        monthly_max = daily_ret.reindex(membership.index).groupby(
            membership.index.to_period("M")
        ).max()
        parts.append(monthly_max.reindex(month_ends.index))
    monthly_max = pd.concat(parts, axis=1)
    signal = -monthly_max
    signal.index = pd.DatetimeIndex([
        (month + 1).start_time for month in month_ends.index
    ])
    return signal.reindex(membership.index, method="ffill").where(membership)
