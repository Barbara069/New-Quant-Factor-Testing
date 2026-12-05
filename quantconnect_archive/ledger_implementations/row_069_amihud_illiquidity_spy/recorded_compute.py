# Archived reference snippet; not a standalone algorithm.
def compute():
    # The targets: SPY's constituents on each date. Each universe row lists the members of the
    # session before its stamp, which is when they're known.
    constituents = qb.universe_history(qb.add_universe(qb.universe.etf(research.spy)), research.start, research.end, flatten=True)
    membership = constituents["weight"].unstack("symbol").notna()
    first = membership.index[membership.any(axis=1)]
    if len(first) == 0:
        return pd.DataFrame(index=membership.index[:0], columns=list(membership.columns))
    symbols = list(membership.columns)
    # The constituents' adjusted closes, and their raw closes and volumes, from a year before the
    # universe's first date with members
    start = first[0] - timedelta(days=700)
    adjusted = qb.history(symbols, start, research.end, Resolution.DAILY, fill_forward=False, data_normalization_mode=DataNormalizationMode.ADJUSTED)
    raw = qb.history(symbols, start, research.end, Resolution.DAILY, fill_forward=False, data_normalization_mode=DataNormalizationMode.RAW)
    closes = adjusted["close"].unstack("symbol")
    dollar_volume = (raw["close"] * raw["volume"]).unstack("symbol")
    # Amihud's (2002) illiquidity measure: the year's average of |daily return| over dollar volume,
    # a year being 252 sessions
    illiq = (closes.pct_change(fill_method=None).abs() / dollar_volume).rolling(252).mean()
    # Only that session's constituents, before the cross-sectional rank, so a stock that joins SPY
    # later takes no part in earlier sessions' ranks
    illiq = illiq.reindex(membership.index, method="ffill").where(membership.reindex(columns=illiq.columns))
    # Each session's value: the measure ranked among that session's constituents, minus 0.5, so the
    # rule's sign is the source's long high-illiquidity, short low-illiquidity spread
    return illiq.rank(axis=1, pct=True) - 0.5
