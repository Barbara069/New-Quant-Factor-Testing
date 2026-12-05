# Archived reference snippet; not a standalone algorithm.
def compute():
    # Menkhoff, Sarno, Schmeling and Schrimpf (2012), "Currency Momentum Strategies", Journal of Financial Economics 106(3): each month
    # currencies are sorted on their excess return over the previous f months into six portfolios (the sixth with the lowest returns in
    # the first, the highest in the sixth), and the strategy is long the sixth portfolio and short the first, held h months, from
    # end-of-month rates (last trading day). The paper focuses on h = 1, and f = 1, h = 1 is its strongest case (9.46% a year, Table
    # 1). Targets: the CurrencyShares trusts QC prices: FXA (AUD), FXB (GBP), FXC (CAD), FXE (EUR), FXF (CHF), FXY (JPY), FXS (SEK, to
    # 2020-02), FXM (MXN, to 2012-03), FXSG (SGD, 2013-2020), FXCH (CNY, 2011-2020), FXRU (RUB, 2008-2012). A trust holds the currency
    # on deposit and pays out the interest, so its adjusted return is the spot change plus the deposit rate less the fee: the paper's
    # excess return (spot change plus interest differential) plus the US rate, which is the same for every currency and drops out of the
    # sort. Value: f = 1, each trust's adjusted return over the month just ended (its last close in the month over its last close in the
    # month before; a last close more than four sessions before the month's last session is stale and gives no value). Each month the
    # N currencies with a value are ranked; the lowest k and highest k form the first and sixth portfolios, k = max(1, floor(N / 6)),
    # which is one each for N = 6 to 11; a month needs N >= 6 for six portfolios. Positions: +N/k for the sixth portfolio, -N/k for the
    # first, 0 for the rest, so the test's equal share per target gives each leg $1, equally weighted. Formed at the close of each
    # month's last session (SPY's exchange calendar), stamped at the midnight after it, and held through the next month (h = 1).
    tickers = ["FXA", "FXB", "FXC", "FXE", "FXF", "FXY", "FXS", "FXM", "FXSG", "FXCH", "FXRU"]
    symbols = [qb.add_equity(ticker, Resolution.DAILY).symbol for ticker in tickers]
    closes = qb.history(symbols, research.start - timedelta(days=70), research.end, Resolution.DAILY, fill_forward=False)["close"].unstack("symbol")
    closes.index = (pd.DatetimeIndex(closes.index) - pd.Timedelta(nanoseconds=1)).normalize()
    closes = closes[~closes.index.duplicated(keep="last")].sort_index().reindex(columns=symbols)
    hours = qb.securities[research.spy].exchange.hours
    days = pd.date_range(closes.index[0], closes.index[-1] + pd.offsets.MonthEnd(0), freq="D")
    open_days = pd.DatetimeIndex([day for day in days if hours.is_date_open(day.to_pydatetime())])
    by_month = open_days.to_series().groupby(open_days.to_period("M"))
    month_ends = by_month.max()
    fresh_from = by_month.apply(lambda month: month.iloc[-5] if len(month) >= 5 else month.iloc[0])
    month_ends = month_ends[month_ends <= closes.index[-1]]
    monthly = closes.groupby(closes.index.to_period("M")).last().reindex(month_ends.index)
    trade_dates = pd.DataFrame(np.repeat(closes.index.to_numpy()[:, None], closes.shape[1], axis=1), index=closes.index, columns=closes.columns).where(closes.notna())
    last_trade = trade_dates.groupby(closes.index.to_period("M")).max().reindex(month_ends.index)
    monthly = monthly.where(last_trade.ge(fresh_from.reindex(month_ends.index), axis=0))
    momentum = monthly / monthly.shift(1) - 1
    count = momentum.notna().sum(axis=1)
    ranks = momentum.rank(axis=1, method="first")
    k = (count // 6).clip(lower=1)
    is_long, is_short = ranks.gt(count - k, axis=0), ranks.le(k, axis=0)
    size = (count / k).to_numpy()[:, None] * np.ones(momentum.shape)
    positions = pd.DataFrame(0.0, index=momentum.index, columns=momentum.columns).where(momentum.notna())
    positions = positions.mask(is_long, size).mask(is_short, -size)
    values = positions[count >= 6]
    values.index = pd.DatetimeIndex(month_ends.loc[values.index].to_numpy()) + pd.Timedelta(days=1)
    print(f"{len(values)} months from {values.index[0]:%Y-%m-%d}; currencies per month {count[count >= 6].min()}-{count.max()}; months per currency {momentum.notna().sum().to_dict()}")
    return values
