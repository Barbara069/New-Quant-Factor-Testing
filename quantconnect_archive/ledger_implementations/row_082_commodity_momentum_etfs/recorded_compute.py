# Archived reference snippet; not a standalone algorithm.
def compute():
    # Miffre and Rallis (2007), "Momentum Strategies in Commodity Futures Markets", Journal of Banking & Finance 31(6): at each month
    # end the commodities are sorted into quintiles on their average return over the past R months, with returns the change in log
    # prices and no month skipped; long the top quintile (winners) and short the bottom (losers), equally weighted, held H months.
    # The source's 12-1 strategy (R = 12, H = 1), its best short-term momentum strategy (14.60% a year, t = 2.84), so no overlapping
    # portfolios are needed. Targets: the 12 commodity ETFs of ledger #66, standing in for the source's 31 futures. With 12 or fewer
    # commodities a quintile holds round(N / 5), at least one. The average monthly log return over 12 months ranks as the 12-month log
    # return, from each ETF's last close of month t-12 to that of month t; a commodity needs both closes. The value is N times the
    # source's weight (+1/n winners, -1/n losers). Formed at the close of each month's last session (SPY's exchange calendar), stamped
    # at the midnight after it, and held through the next month.
    tickers = ["GLD", "SLV", "USO", "UNG", "UGA", "CPER", "PPLT", "PALL", "CORN", "WEAT", "SOYB", "CANE"]
    symbols = [qb.add_equity(ticker, Resolution.DAILY).symbol for ticker in tickers]
    closes = qb.history(symbols, research.start - timedelta(days=430), research.end, Resolution.DAILY, fill_forward=False)["close"].unstack("symbol")
    closes.index = (pd.DatetimeIndex(closes.index) - pd.Timedelta(nanoseconds=1)).normalize()
    closes = closes[~closes.index.duplicated(keep="last")].sort_index().reindex(columns=symbols)
    hours = qb.securities[research.spy].exchange.hours
    days = pd.date_range(closes.index[0], closes.index[-1] + pd.offsets.MonthEnd(0), freq="D")
    open_days = pd.DatetimeIndex([day for day in days if hours.is_date_open(day.to_pydatetime())])
    month_ends = open_days.to_series().groupby(open_days.to_period("M")).max()
    month_ends = month_ends[month_ends <= closes.index[-1]]
    monthly = closes.groupby(closes.index.to_period("M")).last().reindex(month_ends.index)
    average_return = (np.log(monthly) - np.log(monthly.shift(12))) / 12
    rows = {}
    for period, month_end in month_ends.items():
        ranking = average_return.loc[period].dropna()
        count = len(ranking)
        if count < 2:
            continue
        per_leg = max(1, int(round(count / 5)))
        ranked = ranking.sort_values(kind="mergesort")
        weights = pd.Series(0.0, index=ranked.index)
        weights.iloc[-per_leg:] = 1.0 / per_leg
        weights.iloc[:per_leg] = -1.0 / per_leg
        rows[month_end + pd.Timedelta(days=1)] = weights * count
    values = pd.DataFrame(rows).T.reindex(columns=symbols)
    print(f"{len(values)} months from {values.index[0]:%Y-%m-%d}; commodities per month {values.notna().sum(axis=1).min()}-{values.notna().sum(axis=1).max()}")
    return values
