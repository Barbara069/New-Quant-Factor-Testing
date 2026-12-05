# Archived reference snippet; not a standalone algorithm.
def compute():
    # Bollerslev, Tauchen and Zhou (2009), "Expected Stock Returns and Variance Risk Premia", Review of Financial Studies 22(11):
    # VRP_t = IV_t - RV_t. IV_t = VIX_t^2 / 12, the VIX at the close of the month's last session. RV_t = the month's realized variance,
    # the sum of the squared five-minute log returns of the S&P 500 (here SPY's minute bars) on each session of the month: the 77 returns
    # from 9:35 to 16:00 plus the return from the previous session's 16:00 close to 9:35, in percent squared. A higher VRP predicts a
    # higher market return over the next quarter. Target: SPY. Formed at the close of each month's last session (from SPY's exchange
    # calendar), stamped at the midnight after it, and held through the next month.
    vix = qb.add_index("VIX", Resolution.DAILY).symbol
    vix_closes = qb.history(vix, research.start - timedelta(days=45), research.end, Resolution.DAILY, fill_forward=False)["close"].droplevel("symbol")
    vix_closes.index = (pd.DatetimeIndex(vix_closes.index) - pd.Timedelta(nanoseconds=1)).normalize()
    vix_closes = vix_closes[~vix_closes.index.duplicated(keep="last")]
    # Five-minute prices from SPY's minute bars, a year at a time: the last close at or before each mark from 9:35 to 16:00
    days = []
    chunk_start = pd.Timestamp(research.start - timedelta(days=45))
    while chunk_start < pd.Timestamp(research.end):
        chunk_end = min(chunk_start + pd.DateOffset(years=1), pd.Timestamp(research.end))
        bars = qb.history(research.spy, chunk_start.to_pydatetime(), chunk_end.to_pydatetime(), Resolution.MINUTE, fill_forward=False)
        chunk_start = chunk_end
        if bars.empty:
            continue
        minute_closes = bars["close"].droplevel("symbol")
        marks = minute_closes.resample("5min", label="right", closed="right").last()
        minute_of_day = marks.index.hour * 60 + marks.index.minute
        marks = marks[(minute_of_day >= 9 * 60 + 35) & (minute_of_day <= 16 * 60)]
        marks = marks.groupby(marks.index.normalize()).ffill().dropna()
        log_prices = np.log(marks)
        session = log_prices.index.normalize()
        intraday = log_prices.groupby(session).diff()
        days.append(pd.DataFrame({"intraday": (intraday ** 2).groupby(session).sum(), "first": log_prices.groupby(session).first(), "last": log_prices.groupby(session).last()}))
    days = pd.concat(days)
    days = days[~days.index.duplicated(keep="last")].sort_index()
    overnight = days["first"] - days["last"].shift(1)
    daily_variance = 10000 * (days["intraday"] + overnight ** 2)
    # Each month's last session; a month counts once its last session's close is in the data
    hours = qb.securities[research.spy].exchange.hours
    calendar = pd.date_range(days.index[0], days.index[-1] + pd.offsets.MonthEnd(0), freq="D")
    open_days = pd.DatetimeIndex([day for day in calendar if hours.is_date_open(day.to_pydatetime())])
    month_ends = open_days.to_series().groupby(open_days.to_period("M")).max()
    month_ends = month_ends[month_ends <= days.index[-1]]
    month = daily_variance.index.to_period("M")
    realized = daily_variance.groupby(month).sum(min_count=1).reindex(month_ends.index)
    sessions_with_bars = daily_variance.groupby(month).count().reindex(month_ends.index)
    implied = vix_closes.reindex(pd.DatetimeIndex(month_ends.to_numpy())).to_numpy() ** 2 / 12
    vrp = pd.Series(implied - realized.to_numpy(), index=pd.DatetimeIndex(month_ends.to_numpy()) + pd.Timedelta(days=1))
    # A month needs SPY's bars on all but at most two of its sessions (the first month of the request is partial)
    complete = (sessions_with_bars.to_numpy() >= open_days.to_series().groupby(open_days.to_period("M")).count().reindex(month_ends.index).to_numpy() - 2)
    vrp = vrp[complete].dropna()
    print(f"{len(vrp)} months from {vrp.index[0]:%Y-%m-%d}; VRP median {vrp.median():.1f}, 5th-95th percentile {vrp.quantile(0.05):.1f} to {vrp.quantile(0.95):.1f}")
    return pd.DataFrame({research.spy: vrp})
