# Archived reference snippet; not a standalone algorithm.
def compute():
    # Turn of the month, Lakonishok and Smidt (1988), "Are Seasonal Anomalies Real? A Ninety-Year Perspective", Review of
    # Financial Studies 1(4): returns concentrate in the turn-of-the-month window, the last trading day of a month and the first
    # three trading days of the next (days -1 to +3). Target: SPY. Value: 1 on those sessions, 0 on all others, the position.
    # Each session's value is stamped at the midnight that starts it: the window comes from the exchange's trading calendar,
    # which is fixed in advance, not from prices, so the position is held from that session's open to the next session's open.
    # (The source measures close-to-close returns over days -1 to +3; the tests' returns run open to open.)
    hours = qb.securities[research.spy].exchange.hours
    days = pd.date_range(pd.Timestamp(research.start).normalize() - timedelta(days=40), pd.Timestamp(research.end).normalize() + timedelta(days=40), freq="D")
    trading_days = pd.DatetimeIndex([d for d in days if hours.is_date_open(d.to_pydatetime())])
    month = pd.Index(trading_days.year * 12 + trading_days.month)
    counter = pd.Series(1, index=trading_days)
    from_start = counter.groupby(month).cumcount().to_numpy()
    from_end = counter.groupby(month).cumcount(ascending=False).to_numpy()
    in_window = (from_start < 3) | (from_end == 0)
    values = pd.Series(in_window.astype(float), index=trading_days)
    # Whole months only: drop the partial months at both ends of the calendar request, and keep the window's sessions
    whole = (month > month.min()) & (month < month.max())
    values = values[whole & (trading_days >= pd.Timestamp(research.start)) & (trading_days <= pd.Timestamp(research.end))]
    return pd.DataFrame({research.spy: values})
