# Archived reference snippet; not a standalone algorithm.
import gc
from System import GC

def compute():
    # Hameed and Mian (2015), "Industries and Stock Return Reversals", Journal of Financial and Quantitative Analysis 50(1-2): the
    # intra-industry reversal strategy. At the end of month t-1 each stock's weight is proportional to minus its industry-relative
    # return, -(R_j - R_ind), where R_j is the stock's return in month t-1 and R_ind the equal-weighted average return of the stocks in
    # its industry that month; the weights are scaled to one dollar long and one dollar short (equal-weighted strategy), and held for
    # month t. Stocks with a month-end price below $5 are left out. The source's industries are Fama-French 17; here Morningstar's
    # sector code (11 sectors, the closest Morningstar level in size) stands in, from QC's Morningstar month-end snapshot. Targets:
    # SPY's constituents at each month end (universe rows keep their stamps). R_j: last adjusted close of month t-1 over that of month
    # t-2, minus 1. The price filter uses the snapshot's raw `price`. The value is N times the weight, so the test's equal share per
    # target gives each stock its weight. Formed at the close of each month's last session (SPY's exchange calendar), stamped at the
    # midnight after it.
    constituents = qb.universe_history(qb.add_universe(qb.universe.etf(research.spy)), research.start, research.end, flatten=True)
    membership = constituents["weight"].unstack("symbol").notna()
    membership.index = (pd.DatetimeIndex(membership.index) - pd.Timedelta(nanoseconds=1)).normalize()
    membership = membership[~membership.index.duplicated(keep="last")].sort_index()
    del constituents
    stocks = list(membership.columns)
    wanted = set(stocks)
    closes = qb.history(stocks, membership.index[0] - timedelta(days=70), research.end, Resolution.DAILY, fill_forward=False)["close"].unstack("symbol")
    closes.index = (pd.DatetimeIndex(closes.index) - pd.Timedelta(nanoseconds=1)).normalize()
    closes = closes[~closes.index.duplicated(keep="last")].sort_index().reindex(columns=stocks)
    gc.collect()
    GC.Collect()
    hours = qb.securities[research.spy].exchange.hours
    days = pd.date_range(closes.index[0], closes.index[-1] + pd.offsets.MonthEnd(0), freq="D")
    open_days = pd.DatetimeIndex([day for day in days if hours.is_date_open(day.to_pydatetime())])
    month_ends = open_days.to_series().groupby(open_days.to_period("M")).max()
    month_ends = month_ends[(month_ends <= closes.index[-1]) & (month_ends >= membership.index[0])]
    monthly = closes.groupby(closes.index.to_period("M")).last()
    monthly_return = (monthly / monthly.shift(1) - 1).reindex(month_ends.index)
    universe = qb.add_universe(lambda fundamentals: [f.symbol for f in fundamentals if f.symbol in wanted])
    rows, missing_members = {}, []
    end = pd.Timestamp(research.end)
    for period, month_end in month_ends.items():
        members_on_day = membership.loc[membership.index <= month_end]
        if not len(members_on_day) or members_on_day.index[-1] < month_end - pd.Timedelta(days=7):
            missing_members.append(f"{period}")
            continue
        members = members_on_day.iloc[-1]
        members = members[members].index
        stamp = month_end + pd.Timedelta(days=1)
        snapshot = qb.universe_history(universe, (stamp - timedelta(days=6)).to_pydatetime(), min(stamp + timedelta(days=1), end).to_pydatetime())
        latest_time, latest = None, None
        for (_, snapshot_time), fundamentals in snapshot.items():
            snapshot_time = pd.Timestamp(snapshot_time)
            if snapshot_time <= stamp and (latest_time is None or snapshot_time > latest_time):
                latest_time, latest = snapshot_time, fundamentals
        if latest is None:
            missing_members.append(f"{period} (no snapshot)")
            continue
        sector = {f.symbol: f.asset_classification.morningstar_sector_code for f in latest if f.symbol in wanted}
        price = {f.symbol: f.price for f in latest if f.symbol in wanted}
        frame = pd.DataFrame({"return": monthly_return.loc[period].reindex(members), "sector": pd.Series(sector).reindex(members), "price": pd.Series(price).reindex(members)})
        frame = frame[frame["return"].notna() & frame["sector"].notna() & (frame["sector"] > 0) & (frame["price"] >= 5)]
        if len(frame) < 10:
            continue
        relative = frame["return"] - frame.groupby("sector")["return"].transform("mean")
        weights = -relative / relative.where(relative < 0).abs().sum()
        rows[stamp] = weights * len(frame)
        del snapshot
    gc.collect()
    GC.Collect()
    values = pd.DataFrame(rows).T
    print(f"{len(values)} months from {values.index[0]:%Y-%m-%d}; stocks per month {values.notna().sum(axis=1).min()}-{values.notna().sum(axis=1).max()}; months without constituents rows: {missing_members}")
    return values
