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
                    rows.append((month, f.symbol, f.earning_reports.file_date.value))
        del snapshot
    gc.collect()
    GC.Collect()
    print(f"{len(formation_months)} month-end snapshots, {len(rows)} rows, in {time.time() - started:.0f} s")
    records = pd.DataFrame(rows, columns=["month", "symbol", "fd"])
    records["fd"] = pd.to_datetime(records["fd"].map(lambda d: d if getattr(d, "year", 0) >= 1900 else None), errors="coerce")
    records = records[records["fd"].notna()]
    records["ann_month"] = records["fd"].dt.year * 12 + records["fd"].dt.month
    # The calendar months in which each symbol filed an earnings report, dated by the file date's
    # own month; one flag per month it filed in
    filed = records[["ann_month", "symbol"]].copy()
    filed["value"] = 1.0
    filed_wide = filed.pivot_table(index="ann_month", columns="symbol", values="value", aggfunc="max")
    # A symbol is expected to announce in a month if it filed in the same calendar month a year
    # earlier; its schedule is known from its first snapshot
    first_month = records.groupby("symbol")["month"].min()
    lookup = formation_months - 12
    expected = filed_wide.reindex(lookup)
    expected.index = stamps
    first = first_month.reindex(filed_wide.columns).to_numpy()
    covered = pd.DataFrame(np.greater_equal.outer(lookup, first), index=stamps, columns=filed_wide.columns)
    expected = expected.fillna(0.0).where(covered).reindex(columns=membership.columns)
    # Each session's value: the latest formation's expected-to-announce flag, minus that session's
    # constituents' average flag, so the rule's sign is long expected announcers, short the rest
    values = expected.reindex(membership.index, method="ffill").where(membership)
    return values.sub(values.mean(axis=1), axis=0)
