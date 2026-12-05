# Archived reference snippet; not a standalone algorithm.
def compute():
    # Asness, Moskowitz and Pedersen (2013), "Value and Momentum Everywhere", Journal of Finance 68(3): commodity value is the log of
    # the average spot price from 4.5 to 5.5 years ago divided by the most recent spot price. Each month the commodities with a value
    # are ranked and weighted w = c (rank - mean rank), with c setting the book to $1 long and $1 short. Targets: the commodity ETFs with
    # an Oanda CFD on the same commodity, which supplies the spot price: GLD (XAUUSD), SLV (XAGUSD), PPLT (XPTUSD), PALL (XPDUSD), CPER
    # (XCUUSD), USO (WTICOUSD), UNG (NATGASUSD), CORN (CORNUSD), WEAT (WHEATUSD), SOYB (SOYBNUSD), CANE (SUGARUSD); UGA has no gasoline
    # CFD. Spot price: the CFD's daily mid close (the mean of the bid and ask closes; Oanda's daily bars end at 00:00 UTC, before the
    # midnight New York stamp). At each month end (the month's last SPY session, from the exchange calendar), the current price is the
    # last mid close by the stamp, within the past week, and the past price is the mean of the mid closes from 66 to 54 months before the
    # month end, used only when the CFD's data start by the window's start. A commodity is held only once its ETF trades. As for ledger
    # #63 (country momentum from the same paper), the cross-section is used only when it reaches the paper's smallest, 10 commodities.
    # The value is N x w, so the test's equal share per target gives each commodity the weight w. Formed at the close of each month's
    # last session, stamped at the midnight after it, and held through the next month.
    pairs = {"GLD": "XAUUSD", "SLV": "XAGUSD", "PPLT": "XPTUSD", "PALL": "XPDUSD", "CPER": "XCUUSD", "USO": "WTICOUSD", "UNG": "NATGASUSD", "CORN": "CORNUSD", "WEAT": "WHEATUSD", "SOYB": "SOYBNUSD", "CANE": "SUGARUSD"}
    etfs = [qb.add_equity(ticker, Resolution.DAILY).symbol for ticker in pairs]
    spot = {}
    for etf, cfd_ticker in zip(etfs, pairs.values()):
        cfd = qb.add_cfd(cfd_ticker, Resolution.DAILY, Market.OANDA).symbol
        history = qb.history(cfd, datetime(2002, 1, 1), research.end, Resolution.DAILY, fill_forward=False)
        if not len(history):
            continue
        mid = (history["bidclose"] + history["askclose"]) / 2
        times = pd.DatetimeIndex(mid.index.get_level_values("time")).tz_localize(str(qb.securities[cfd].exchange.time_zone)).tz_convert("America/New_York").tz_localize(None)
        spot[etf] = pd.Series(mid.to_numpy(), index=times).sort_index()
    closes = qb.history(etfs, research.start - timedelta(days=40), research.end, Resolution.DAILY, fill_forward=False)["close"].unstack("symbol")
    closes.index = (pd.DatetimeIndex(closes.index) - pd.Timedelta(nanoseconds=1)).normalize()
    closes = closes[~closes.index.duplicated(keep="last")].sort_index().reindex(columns=etfs)
    hours = qb.securities[research.spy].exchange.hours
    days = pd.date_range(closes.index[0], closes.index[-1] + pd.offsets.MonthEnd(0), freq="D")
    open_days = pd.DatetimeIndex([day for day in days if hours.is_date_open(day.to_pydatetime())])
    month_ends = open_days.to_series().groupby(open_days.to_period("M")).max()
    month_ends = month_ends[month_ends <= closes.index[-1]]
    traded = closes.groupby(closes.index.to_period("M")).last().reindex(month_ends.index).notna()
    value = pd.DataFrame(np.nan, index=month_ends.index, columns=etfs)
    for period, month_end in month_ends.items():
        stamp = month_end + pd.Timedelta(days=1)
        window_start, window_end = month_end - pd.DateOffset(months=66), month_end - pd.DateOffset(months=54)
        for etf, series in spot.items():
            if series.index[0] > window_start or not traded.loc[period, etf]:
                continue
            current = series[(series.index <= stamp) & (series.index > stamp - pd.Timedelta(days=7))]
            past = series[(series.index >= window_start) & (series.index <= window_end)]
            if len(current) and len(past):
                value.loc[period, etf] = np.log(past.mean() / current.iloc[-1])
    ranks = value.rank(axis=1)
    deviations = ranks.sub(ranks.mean(axis=1), axis=0)
    scale = 1 / deviations.where(deviations > 0).sum(axis=1)
    count = value.notna().sum(axis=1)
    values = deviations.mul(scale, axis=0).mul(count, axis=0)[count >= 10]
    if len(values):
        values.index = pd.DatetimeIndex(month_ends.loc[values.index].to_numpy()) + pd.Timedelta(days=1)
        print(f"{len(values)} months from {values.index[0]:%Y-%m-%d}; commodities per month {count[count >= 10].min()}-{count.max()}; months with 3 or more values {(count >= 3).sum()}, first {count[count >= 3].index.min()}; CFD data from {({str(k): f'{v.index[0]:%Y-%m-%d}' for k, v in spot.items()})}")
    else:
        values = pd.DataFrame(index=pd.DatetimeIndex([]), columns=etfs, dtype=float)
        print(f"no month with 10 commodities; at most {count.max()}")
    return values
