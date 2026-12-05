# Archived reference snippet; not a standalone algorithm.
import gc
import time
from System import GC

def compute():
    started = time.time()
    # The targets: SPY's constituents on each date. Each universe row lists the members of the
    # session before its stamp, which is when they're known; stamp it at that session itself.
    constituents = qb.universe_history(qb.add_universe(qb.universe.etf(research.spy)), research.start, research.end, flatten=True)
    membership = constituents["weight"].unstack("symbol").notna()
    membership.index = membership.index - timedelta(days=1)
    membership = membership[~membership.index.duplicated(keep="last")].sort_index()
    del constituents
    wanted = set(membership.columns)
    # Formations: each month's last SPY session, except the latest, whose month isn't over.
    # A formation is known at its session's close: stamp it at the midnight after.
    spy = qb.history(research.spy, datetime(2005, 11, 1), research.end, Resolution.DAILY)
    sessions = pd.DatetimeIndex(sorted(set((pd.DatetimeIndex(spy.index.get_level_values("time")) - pd.Timedelta(nanoseconds=1)).normalize())))
    months = np.asarray(sessions.year * 12 + sessions.month)
    is_formation = np.r_[months[1:] != months[:-1], False] & (sessions >= pd.Timestamp(2005, 12, 1))
    formation_months, stamps = months[is_formation], sessions[is_formation] + pd.Timedelta(days=1)
    # The latest Morningstar snapshot at or before each formation stamp, for the constituents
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
                    rows.append((month, f.symbol, f.financial_statements.period_ending_date.twelve_months,
                                 f.company_profile.total_employee_number))
        del snapshot
    gc.collect()
    GC.Collect()
    print(f"{len(formation_months)} month-end snapshots, {len(rows)} rows, in {time.time() - started:.0f} s")
    records = pd.DataFrame(rows, columns=["month", "symbol", "period_end", "employees"])
    records["period_end"] = pd.to_datetime(records["period_end"].map(lambda d: d if getattr(d, "year", 0) >= 1900 else None), errors="coerce")
    employees = pd.to_numeric(records["employees"], errors="coerce")
    records["employees"] = employees.where(employees > 0)
    reports = records[records["period_end"].notna() & records["employees"].notna()]
    reports = reports.sort_values("month").drop_duplicates(["symbol", "period_end"], keep="first")
    # Belo, Lin and Bazdresch's (2014) hiring rate: the annual change in employees over their
    # average, each fiscal year paired with its prior year only from records first seen by then
    reports2 = reports.reset_index().rename(columns={"index": "rid"})
    pairs = reports2.merge(reports2, on="symbol", suffixes=("", "_prev"))
    pairs = pairs[(pairs["period_end_prev"] < pairs["period_end"]) & (pairs["month_prev"] <= pairs["month"])]
    best = pairs.loc[pairs.groupby("rid")["period_end_prev"].idxmax(), ["rid", "employees_prev"]]
    reports = reports2.merge(best, on="rid", how="left")
    hiring = (reports["employees"] - reports["employees_prev"]) / (0.5 * (reports["employees"] + reports["employees_prev"]))
    reports["signal"] = -hiring
    # In use from four months after the fiscal year's end month, for twelve months, from the month
    # it was first seen; where several are in use, the latest fiscal year
    in_use = reports.loc[reports.index.repeat(12)].copy()
    available = np.asarray(reports["period_end"].dt.year * 12 + reports["period_end"].dt.month + 4)
    in_use["use_month"] = np.repeat(available, 12) + np.tile(np.arange(12), len(reports))
    in_use = in_use[in_use["use_month"] >= in_use["month"]]
    in_use = in_use.sort_values("period_end").drop_duplicates(["symbol", "use_month"], keep="last")
    signal = in_use.set_index(["use_month", "symbol"])["signal"].unstack("symbol").reindex(index=formation_months)
    signal.index = stamps
    # Each session's value: the latest formation before it, for that session's constituents, ranked
    # among them, minus 0.5; firms that hire more earn less, so the value is the hiring rate's negative
    values = signal.reindex(membership.index, method="ffill").reindex(columns=membership.columns).where(membership)
    return values.rank(axis=1, pct=True) - 0.5
