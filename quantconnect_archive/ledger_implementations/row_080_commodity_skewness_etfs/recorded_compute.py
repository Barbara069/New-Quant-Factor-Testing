# Archived reference snippet; not a standalone algorithm.
def compute():
    # Fernandez-Perez, Frijns, Fuertes and Miffre (2018), "The Skewness of Commodity Futures Returns", Journal of Banking & Finance 86:
    # at each month end, each commodity's Pearson moment coefficient of skewness of its daily log returns over the past 12 months
    # (months t-11 to t), the mean cubed deviation over the cubed standard deviation. The commodities are sorted into quintiles; the
    # strategy is long the lowest-skewness quintile (Q1) and short the highest (Q5), equally weighted, held one month (R = 12, H = 1).
    # Targets: the 12 commodity ETFs of ledger #66, standing in for the source's 27 futures. With 12 or fewer commodities a quintile
    # holds round(N / 5) of them, at least one. A commodity needs a close in each of the 12 months, at least 200 daily returns, and a
    # close in month t. The value is N times the source's weight (+1/n long, -1/n short), so the test's equal share per target gives
    # each the weight. Formed at the close of each month's last session (SPY's exchange calendar), stamped at the midnight after it.
    tickers = ["GLD", "SLV", "USO", "UNG", "UGA", "CPER", "PPLT", "PALL", "CORN", "WEAT", "SOYB", "CANE"]
    symbols = [qb.add_equity(ticker, Resolution.DAILY).symbol for ticker in tickers]
    closes = qb.history(symbols, research.start - timedelta(days=400), research.end, Resolution.DAILY, fill_forward=False)["close"].unstack("symbol")
    closes.index = (pd.DatetimeIndex(closes.index) - pd.Timedelta(nanoseconds=1)).normalize()
    closes = closes[~closes.index.duplicated(keep="last")].sort_index().reindex(columns=symbols)
    log_returns = np.log(closes).diff()
    hours = qb.securities[research.spy].exchange.hours
    days = pd.date_range(closes.index[0], closes.index[-1] + pd.offsets.MonthEnd(0), freq="D")
    open_days = pd.DatetimeIndex([day for day in days if hours.is_date_open(day.to_pydatetime())])
    month_ends = open_days.to_series().groupby(open_days.to_period("M")).max()
    month_ends = month_ends[month_ends <= closes.index[-1]]
    months = closes.index.to_period("M")
    traded = closes.notna().groupby(months).any().reindex(month_ends.index, fill_value=False)
    rows = {}
    for period, month_end in month_ends.items():
        window = log_returns[(log_returns.index.to_period("M") > period - 12) & (log_returns.index <= month_end)]
        if len(window) == 0:
            continue
        eligible = traded.loc[period - 11:period].all() & (window.notna().sum() >= 200)
        deviations = window - window.mean()
        skewness = (deviations ** 3).mean() / ((deviations ** 2).mean() ** 1.5)
        skewness = skewness.where(eligible).dropna()
        count = len(skewness)
        if count < 2:
            continue
        per_leg = max(1, int(round(count / 5)))
        ranked = skewness.sort_values(kind="mergesort")
        weights = pd.Series(0.0, index=ranked.index)
        weights.iloc[:per_leg] = 1.0 / per_leg
        weights.iloc[-per_leg:] = -1.0 / per_leg
        rows[month_end + pd.Timedelta(days=1)] = weights * count
    values = pd.DataFrame(rows).T.reindex(columns=symbols)
    print(f"{len(values)} months from {values.index[0]:%Y-%m-%d}; commodities per month {values.notna().sum(axis=1).min()}-{values.notna().sum(axis=1).max()}")
    return values
