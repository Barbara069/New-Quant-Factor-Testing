# Archived reference snippet; not a standalone algorithm.
def compute():
    # Simon and Campasano (2014), "The VIX Futures Basis: Evidence and Trading Strategies", Journal of Derivatives 21(3). The daily roll
    # is the VIX futures price minus the VIX, divided by the business days until the contract settles, for the nearest contract that
    # settles in 10 or more business days. Futures prices: VIX Central's daily curve (F1 is the front contract, its month in
    # `frontmonth`; F2 the next). Settlement: the Wednesday 30 days before the third Friday of the following month (that Friday moved
    # to the business day before it if it's a holiday, and the Wednesday likewise). Business days: sessions after the date up to and
    # including the settlement day, from SPY's exchange calendar. VIX: its close on the same session. Target: VIXY, ProShares' ETF of
    # short-term VIX futures, standing in for the futures (from January 2011). The value is minus the daily roll, so a higher value
    # means a longer position. Stamped at the midnight after each session.
    hours = qb.securities[research.spy].exchange.hours
    def is_open(day):
        return hours.is_date_open(day.to_pydatetime())
    def settlement(year, month):
        following = pd.Timestamp(year + month // 12, month % 12 + 1, 1)
        friday = following + pd.Timedelta(days=(4 - following.dayofweek) % 7 + 14)
        while not is_open(friday):
            friday -= pd.Timedelta(days=1)
        day = friday - pd.Timedelta(days=30)
        while not is_open(day):
            day -= pd.Timedelta(days=1)
        return day
    curve_symbol = qb.add_data(VIXCentralContango, "VX", Resolution.DAILY).symbol
    curve = qb.history(VIXCentralContango, curve_symbol, research.start, research.end, Resolution.DAILY, fill_forward=False).droplevel("symbol")
    curve.index = (pd.DatetimeIndex(curve.index) - pd.Timedelta(nanoseconds=1)).normalize()
    curve = curve[~curve.index.duplicated(keep="last")].sort_index()
    vix = qb.add_index("VIX", Resolution.DAILY).symbol
    vix_closes = qb.history(vix, research.start, research.end, Resolution.DAILY, fill_forward=False)["close"].droplevel("symbol")
    vix_closes.index = (pd.DatetimeIndex(vix_closes.index) - pd.Timedelta(nanoseconds=1)).normalize()
    vix_closes = vix_closes[~vix_closes.index.duplicated(keep="last")]
    calendar = pd.date_range(curve.index[0], curve.index[-1] + pd.Timedelta(days=120), freq="D")
    open_days = pd.DatetimeIndex([day for day in calendar if is_open(day)])
    def business_days(after, until):
        return open_days.searchsorted(until, side="right") - open_days.searchsorted(after, side="right")
    rolls = {}
    for day, row in curve.iterrows():
        if day not in vix_closes.index or not np.isfinite(row["frontmonth"]):
            continue
        front_month = int(row["frontmonth"])
        front_year = day.year if front_month >= day.month else day.year + 1
        days_to_settle = business_days(day, settlement(front_year, front_month))
        price = row["f1"]
        if days_to_settle < 10:
            next_year, next_month = front_year + front_month // 12, front_month % 12 + 1
            days_to_settle = business_days(day, settlement(next_year, next_month))
            price = row["f2"]
        if days_to_settle > 0 and np.isfinite(price):
            rolls[day + pd.Timedelta(days=1)] = (price - vix_closes[day]) / days_to_settle
    roll = pd.Series(rolls).sort_index()
    print(f"{len(roll)} sessions from {roll.index[0]:%Y-%m-%d}; daily roll above 0.10 on {(roll > 0.10).mean():.0%}, below -0.10 on {(roll < -0.10).mean():.0%}")
    vixy = qb.add_equity("VIXY", Resolution.DAILY).symbol
    return pd.DataFrame({vixy: -roll})
