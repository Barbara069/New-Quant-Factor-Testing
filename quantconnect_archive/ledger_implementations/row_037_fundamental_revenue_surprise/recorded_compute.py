# Archived reference snippet; not a standalone algorithm.
import gc
import time
import warnings
from System import GC

def compute():
    # RevenueSurprise, Jegadeesh and Livnat (2006), OpenAP #143: standardized revenue surprise, as OpenAP's
    # RevenueSurprise.py builds it on its monthly panel of quarterly accounts: revenue per share revps = revtq / cshprq;
    # surprise = revps - l12.revps - drift, where drift is the mean of (revps - l12.revps) at lags 3, 6, ..., 24 months; the
    # signal is the surprise over the standard deviation (n - 1) of the surprise at lags 3, 6, ..., 24 (means and deviations
    # over the lags present; a deviation of 1e-8 or less leaves it missing). Price below $5 is left out (the list's
    # filter). As in OpenAP's m_QCompustat, a quarter is used from the later of three months after its end month and its
    # announcement month, for three months, the latest quarter winning, and a quarter announced more than six months after
    # its end is dropped. Point in time: the quarters come from Morningstar month-end snapshots (the latest daily snapshot
    # stamped at or before each formation), each quarter's figures as first seen, and the month a quarter is first seen
    # stands in for its announcement month (Morningstar can carry a quarter a few weeks after the announcement, never
    # before). Morningstar fields, three_months (the latest quarter, the fourth from the 10-K): income_statement
    # total_revenue and earning_reports basic_average_shares (Compustat's cshprq, the shares behind basic EPS), kept only
    # when both period ends match; the raw price in the formation's snapshot. Formed at the close of each month's last
    # session and carried forward; the current month isn't over, so it isn't formed. Value: the signal times OpenAP's sign
    # (+1), ranked among that session's SPY constituents with a value, minus 0.5.
    # Targets: SPY's constituents on each date. Each universe row lists the members of the session before its stamp,
    # so stamp it at the start of that session, as the template does.
    started = time.time()
    constituents = qb.universe_history(qb.add_universe(qb.universe.etf(research.spy)), research.start, research.end, flatten=True)
    membership = constituents["weight"].unstack("symbol").notna()
    membership.index = membership.index - timedelta(days=1)
    membership = membership[~membership.index.duplicated(keep="last")].sort_index()
    del constituents
    wanted = set(membership.columns)
    # Formations: each month's last SPY session, from 2004-01 (five years of quarters before the targets start), except
    # the latest session, whose month isn't over. A formation is known at its session's close: stamp it at the midnight after.
    spy = qb.history(research.spy, datetime(2003, 12, 1), research.end, Resolution.DAILY)
    sessions = pd.DatetimeIndex(sorted(set((pd.DatetimeIndex(spy.index.get_level_values("time")) - pd.Timedelta(nanoseconds=1)).normalize())))
    months = np.asarray(sessions.year * 12 + sessions.month)
    is_formation = np.r_[months[1:] != months[:-1], False] & (sessions >= pd.Timestamp(2004, 1, 1))
    formation_months, stamps = months[is_formation], sessions[is_formation] + pd.Timedelta(days=1)
    # Month-end Morningstar snapshots of the constituents
    universe = qb.add_universe(lambda fundamentals: [f.symbol for f in fundamentals if f.symbol in wanted])
    rows = []
    for month, stamp in zip(formation_months, stamps):
        snapshot = qb.universe_history(universe, (stamp - timedelta(days=6)).to_pydatetime(), (stamp + timedelta(days=1)).to_pydatetime())
        latest_time, latest = None, None
        for (_, snapshot_time), fundamentals in snapshot.items():
            snapshot_time = pd.Timestamp(snapshot_time)
            if snapshot_time <= stamp and (latest_time is None or snapshot_time > latest_time):
                latest_time, latest = snapshot_time, fundamentals
        if latest is not None:
            for f in latest:
                if f.symbol in wanted:
                    income, reports = f.financial_statements.income_statement, f.earning_reports
                    rows.append((month, f.symbol, f.price, income.period_ending_date.three_months, reports.period_ending_date.three_months,
                                 income.total_revenue.three_months, reports.basic_average_shares.three_months))
        del snapshot
    gc.collect()
    GC.Collect()
    print(f"{len(formation_months)} month-end snapshots, {len(rows)} rows, in {time.time() - started:.0f} s")
    records = pd.DataFrame(rows, columns=["month", "symbol", "price", "period_end", "reports_end", "revenue", "shares"])
    for column in ["period_end", "reports_end"]:
        records[column] = pd.to_datetime(records[column].map(lambda d: d if getattr(d, "year", 0) >= 1900 else None), errors="coerce")
    for column in ["price", "revenue", "shares"]:
        records[column] = pd.to_numeric(records[column], errors="coerce")
    price = records.drop_duplicates(["month", "symbol"], keep="last").set_index(["month", "symbol"])["price"].unstack("symbol")
    # Each quarter as first seen; usable from the later of three months after its end month and the month first seen,
    # dropped if first seen more than six months after its end month; in use for three months, the latest quarter winning
    quarters = records[records["period_end"].notna() & (records["reports_end"] == records["period_end"])]
    quarters = quarters.sort_values("month").drop_duplicates(["symbol", "period_end"], keep="first").copy()
    quarters["revps"] = (quarters["revenue"] / quarters["shares"]).replace([np.inf, -np.inf], np.nan)
    print(f"{len(quarters)} quarters; revenue missing in {quarters['revenue'].isna().mean():.1%}, shares missing in {quarters['shares'].isna().mean():.1%}")
    end_month = np.asarray(quarters["period_end"].dt.year * 12 + quarters["period_end"].dt.month)
    quarters["available"] = np.maximum(end_month + 3, np.asarray(quarters["month"]))
    quarters = quarters[np.asarray(quarters["month"]) - end_month <= 6]
    quarters = quarters.sort_values("period_end").drop_duplicates(["symbol", "available"], keep="last")
    in_use = quarters.loc[quarters.index.repeat(3)].copy()
    in_use["use_month"] = np.repeat(np.asarray(quarters["available"]), 3) + np.tile(np.arange(3), len(quarters))
    in_use = in_use.sort_values("period_end").drop_duplicates(["symbol", "use_month"], keep="last")
    # The monthly panel (formation months are consecutive) and its lags in months
    revps = in_use.set_index(["use_month", "symbol"])["revps"].unstack("symbol").reindex(index=formation_months)
    growth = revps - revps.shift(12)
    lags = range(3, 25, 3)
    with np.errstate(invalid="ignore", divide="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore", category=RuntimeWarning)
        drift = np.nanmean(np.stack([growth.shift(lag).to_numpy() for lag in lags]), axis=0)
        surprise = growth - pd.DataFrame(drift, index=revps.index, columns=revps.columns)
        past = np.stack([surprise.shift(lag).to_numpy() for lag in lags])
        counts = np.sum(~np.isnan(past), axis=0)
        deviation = np.where(counts >= 2, np.nanstd(past, axis=0, ddof=1), np.nan)
    deviation = pd.DataFrame(deviation, index=revps.index, columns=revps.columns)
    signal = (surprise / deviation.where(deviation > 1e-8)).replace([np.inf, -np.inf], np.nan)
    price = price.reindex(index=formation_months, columns=signal.columns)
    formed = signal.where(price >= 5)
    formed.index = stamps
    # Each session's value: the latest formation before it, for that session's constituents, ranked among them
    values = formed.reindex(membership.index, method="ffill").reindex(columns=membership.columns).where(membership)
    counts = values.notna().sum(axis=1)
    print(f"constituents with a value per session: median {counts[counts > 0].median():.0f}, first session with one {counts[counts > 0].index[0]:%Y-%m-%d}; total time {time.time() - started:.0f} s")
    return (1 * values).rank(axis=1, pct=True) - 0.5
