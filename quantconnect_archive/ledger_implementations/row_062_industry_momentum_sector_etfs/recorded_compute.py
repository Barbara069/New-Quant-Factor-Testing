# Archived reference snippet; not a standalone algorithm.
def compute():
    # Industry momentum, Moskowitz and Grinblatt (1999), "Do Industries Explain Momentum?", Journal of Finance 54(4): rank
    # industries by their past six-month return, buy the top three and sell the bottom three, equally weighted, and hold for six
    # months (the 6/6 strategy; 20 industries in the source). Here the industries are the SPDR sector ETFs, 9 from 1998-12,
    # XLRE from 2015-10 and XLC from 2018-06, so three per side is a larger share than in the source.
    # Each month's last session (stamped at the midnight after its close) forms a cohort: +1 for the three ETFs with the highest
    # return over the past 126 sessions, -1 for the three lowest, 0 for the others with a return. The six-month holding period is
    # carried by overlapping cohorts as in Jegadeesh and Titman: the value is the sum of the latest six cohorts divided by six,
    # from the sixth formation on; an ETF that hasn't started trading has no value. The value is the position (rule = None).
    tickers = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY", "XLRE", "XLC"]
    symbols = [qb.add_equity(t, Resolution.DAILY).symbol for t in tickers]
    closes = qb.history(symbols, research.start - timedelta(days=30), research.end, Resolution.DAILY, fill_forward=False)["close"].unstack("symbol")
    closes.index = (pd.DatetimeIndex(closes.index) - pd.Timedelta(nanoseconds=1)).normalize()
    closes = closes[~closes.index.duplicated(keep="last")].sort_index()
    sessions = closes.index
    months = np.asarray(sessions.year * 12 + sessions.month)
    # A month's last session is known to be one once the next session is in a new month; the latest session isn't formed
    is_formation = np.r_[months[1:] != months[:-1], False]
    past = closes / closes.shift(126) - 1
    formed = past[is_formation]
    from_top = formed.rank(axis=1, ascending=False, method="first")
    from_bottom = formed.rank(axis=1, ascending=True, method="first")
    cohorts = pd.DataFrame(np.select([from_top <= 3, from_bottom <= 3], [1.0, -1.0], 0.0), index=formed.index, columns=formed.columns).where(formed.notna())
    values = cohorts.fillna(0.0).rolling(6).sum() / 6
    values = values.where(closes.loc[formed.index].notna())
    values.index = values.index + pd.Timedelta(days=1)
    print(f"{len(formed)} formations; ETFs ranked per formation: {formed.notna().sum(axis=1).min()}-{formed.notna().sum(axis=1).max()}; first value {values.dropna(how='all').index[0]:%Y-%m-%d}")
    return values.dropna(how="all")
