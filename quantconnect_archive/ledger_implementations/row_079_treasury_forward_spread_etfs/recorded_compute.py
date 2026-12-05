# Archived reference snippet; not a standalone algorithm.
def compute():
    # Fama and Bliss (1987), "The Information in Long-Maturity Forward Rates", American Economic Review 77(4): the forward-spot spread,
    # the one-year forward rate from year n-1 to n minus the one-year spot rate, f(n) - y(1) with f(n) = n y(n) - (n-1) y(n-1),
    # forecasts the n-year bond's excess return over the next year. Targets: Treasury ETFs, each timed by its own maturity's spread:
    # SHY n = 2, IEI n = 5, IEF n = 10, TLT n = 20. Adaptation: Fama and Bliss use zero-coupon yields; here the Treasury's par curve
    # (USTreasuryYieldCurveRate, in percent) stands in for them, with y(n-1) interpolated linearly in maturity where the curve has no
    # point (y4 between 3 and 5 years, y9 between 7 and 10, y19 between 10 and 20). The source uses month-end data, so the value is the
    # spread on each month's last curve date, once the month's last session (SPY's exchange calendar) has a curve. QC stamps a curve at
    # 16:30 on its date; the value is stamped at the midnight after that date. The 20-year point starts in October 1993.
    curve_symbol = qb.add_data(USTreasuryYieldCurveRate, "USTYCR", Resolution.DAILY).symbol
    curve = qb.history(USTreasuryYieldCurveRate, curve_symbol, datetime(1990, 1, 1), research.end, Resolution.DAILY, fill_forward=False).droplevel("symbol")
    curve.index = pd.DatetimeIndex(curve.index).normalize()
    curve = curve[~curve.index.duplicated(keep="last")].sort_index()
    y1, y2, y3, y5, y7, y10, y20 = (curve[column] for column in ["oneyear", "twoyear", "threeyear", "fiveyear", "sevenyear", "tenyear", "twentyyear"])
    forwards = {
        "SHY": 2 * y2 - 1 * y1,
        "IEI": 5 * y5 - 4 * (y3 + (y5 - y3) * 1 / 2),
        "IEF": 10 * y10 - 9 * (y7 + (y10 - y7) * 2 / 3),
        "TLT": 20 * y20 - 19 * (y10 + (y20 - y10) * 9 / 10),
    }
    spreads = pd.DataFrame({qb.add_equity(ticker, Resolution.DAILY).symbol: forward - y1 for ticker, forward in forwards.items()})
    # Each month's last curve date, for the months whose last session (from the exchange calendar) has a curve
    hours = qb.securities[research.spy].exchange.hours
    days = pd.date_range(curve.index[0], curve.index[-1] + pd.offsets.MonthEnd(0), freq="D")
    open_days = pd.DatetimeIndex([day for day in days if hours.is_date_open(day.to_pydatetime())])
    last_sessions = open_days.to_series().groupby(open_days.to_period("M")).max()
    complete = last_sessions[last_sessions <= curve.index[-1]].index
    last_curve_dates = curve.index.to_series().groupby(curve.index.to_period("M")).max().reindex(complete).dropna()
    values = spreads.loc[pd.DatetimeIndex(last_curve_dates.to_numpy())]
    values.index = values.index + pd.Timedelta(days=1)
    print(f"{len(values)} months from {values.index[0]:%Y-%m-%d}; spreads (percentage points) median {values.median().round(2).to_dict()}")
    return values
