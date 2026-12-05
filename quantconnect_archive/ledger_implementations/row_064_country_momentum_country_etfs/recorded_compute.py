# Archived reference snippet; not a standalone algorithm.
def compute():
    # Asness, Moskowitz and Pedersen (2013), "Value and Momentum Everywhere", Journal of Finance 68(3): momentum across country equity
    # indices. Targets: the paper's 18 developed markets, each through its iShares MSCI country ETF (SPY for the US; Norway ENOR from
    # 2012, Denmark EDEN from 2012, Portugal PGAL 2013-2024). Value: MOM2-12, the past 12-month cumulative raw return skipping the
    # most recent month, from each ETF's last adjusted close in each month. Each month the countries with a value are ranked and
    # weighted w = c (rank - mean rank), with c setting the book to $1 long and $1 short; the paper needs at least 8 indices. The value
    # is N x w, so the test's equal share per target gives each country the weight w. Formed at the close of each month's last session
    # (from SPY's exchange calendar), stamped at the midnight after it, and held through the next month.
    tickers = ["EWA", "EWO", "EWK", "EWC", "EDEN", "EWQ", "EWG", "EWH", "EWI", "EWJ", "EWN", "ENOR", "PGAL", "EWP", "EWD", "EWL", "EWU"]
    symbols = [qb.add_equity(ticker, Resolution.DAILY).symbol for ticker in tickers] + [research.spy]
    closes = qb.history(symbols, research.start - timedelta(days=430), research.end, Resolution.DAILY, fill_forward=False)["close"].unstack("symbol")
    closes.index = (pd.DatetimeIndex(closes.index) - pd.Timedelta(nanoseconds=1)).normalize()
    closes = closes[~closes.index.duplicated(keep="last")].sort_index().reindex(columns=symbols)
    # Each month's last session from the exchange calendar; a month counts once its last session's close is in the data
    hours = qb.securities[research.spy].exchange.hours
    days = pd.date_range(closes.index[0], closes.index[-1] + pd.offsets.MonthEnd(0), freq="D")
    open_days = pd.DatetimeIndex([day for day in days if hours.is_date_open(day.to_pydatetime())])
    month_ends = open_days.to_series().groupby(open_days.to_period("M")).max()
    month_ends = month_ends[month_ends <= closes.index[-1]]
    # Each ETF's last close in each month, for the months that are over
    monthly = closes.groupby(closes.index.to_period("M")).last().reindex(month_ends.index)
    momentum = monthly.shift(1) / monthly.shift(12) - 1
    momentum = momentum.where(monthly.notna())   # a country is held only once its ETF trades
    ranks = momentum.rank(axis=1)
    deviations = ranks.sub(ranks.mean(axis=1), axis=0)
    scale = 1 / deviations.where(deviations > 0).sum(axis=1)
    count = momentum.notna().sum(axis=1)
    values = deviations.mul(scale, axis=0).mul(count, axis=0)[count >= 8]
    values.index = pd.DatetimeIndex(month_ends.loc[values.index].to_numpy()) + pd.Timedelta(days=1)
    print(f"{len(values)} months from {values.index[0]:%Y-%m-%d}; countries per month {count[count >= 8].min()}-{count.max()}")
    return values
