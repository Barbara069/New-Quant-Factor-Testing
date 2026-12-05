# Archived reference snippet; not a standalone algorithm.
import gc
import time
from System import GC

def compute():
    # NumEarnIncrease, Loh and Warachka (2012), OpenAP #149: the number of consecutive quarters, up to 8, whose income before
    # extraordinary items (ibq) rose from the same quarter a year earlier, as OpenAP's NumEarnIncrease.py builds it on its
    # monthly panel of quarterly accounts: chearn = ibq - l12.ibq; the value is k when chearn and its lags 3, ..., 3(k-1)
    # months are positive or missing and its lag 3k is not positive (0 otherwise; a missing change counts as positive,
    # a missing end of the streak doesn't end it), for every month a quarter is in use. Price at or below $5 is left out
    # (OpenAP's SignalDoc filter abs(prc) > 5). As in OpenAP's m_QCompustat, a quarter is used from the later of three months
    # after its end month and its announcement month, for three months, the latest quarter winning, and a quarter announced
    # more than six months after its end is dropped. Point in time: the quarters come from Morningstar month-end snapshots
    # (the latest daily snapshot stamped at or before each formation), each quarter's figures as first seen, and the month a
    # quarter is first seen stands in for its announcement month. ibq (after minority interest, before extraordinary items
    # and discontinued operations) is Morningstar's income_statement net_income less net_income_discontinuous_operations and
    # net_income_extraordinary (each 0 when missing), three_months, with its period end; the raw price in the formation's
    # snapshot. Formed at the close of each month's last session and carried forward; the current month isn't over, so it
    # isn't formed. Value: the signal times OpenAP's sign (+1), ranked among that session's SPY constituents with a value,
    # minus 0.5.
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
                    income = f.financial_statements.income_statement
                    rows.append((month, f.symbol, f.price, income.period_ending_date.three_months, income.net_income.three_months,
                                 income.net_income_discontinuous_operations.three_months, income.net_income_extraordinary.three_months))
        del snapshot
    gc.collect()
    GC.Collect()
    print(f"{len(formation_months)} month-end snapshots, {len(rows)} rows, in {time.time() - started:.0f} s")
    records = pd.DataFrame(rows, columns=["month", "symbol", "price", "period_end", "net_income", "discontinued", "extraordinary"])
    records["period_end"] = pd.to_datetime(records["period_end"].map(lambda d: d if getattr(d, "year", 0) >= 1900 else None), errors="coerce")
    for column in ["price", "net_income", "discontinued", "extraordinary"]:
        records[column] = pd.to_numeric(records[column], errors="coerce")
    records["income"] = records["net_income"] - records["discontinued"].fillna(0) - records["extraordinary"].fillna(0)
    price = records.drop_duplicates(["month", "symbol"], keep="last").set_index(["month", "symbol"])["price"].unstack("symbol")
    # Each quarter as first seen; usable from the later of three months after its end month and the month first seen,
    # dropped if first seen more than six months after its end month; in use for three months, the latest quarter winning
    quarters = records[records["period_end"].notna()]
    quarters = quarters.sort_values("month").drop_duplicates(["symbol", "period_end"], keep="first").copy()
    print(f"{len(quarters)} quarters; net income missing in {quarters['net_income'].isna().mean():.1%}, discontinued operations nonzero in {(quarters['discontinued'].fillna(0) != 0).mean():.1%}, extraordinary nonzero in {(quarters['extraordinary'].fillna(0) != 0).mean():.1%}")
    end_month = np.asarray(quarters["period_end"].dt.year * 12 + quarters["period_end"].dt.month)
    quarters["available"] = np.maximum(end_month + 3, np.asarray(quarters["month"]))
    quarters = quarters[np.asarray(quarters["month"]) - end_month <= 6]
    quarters = quarters.sort_values("period_end").drop_duplicates(["symbol", "available"], keep="last")
    in_use = quarters.loc[quarters.index.repeat(3)].copy()
    in_use["use_month"] = np.repeat(np.asarray(quarters["available"]), 3) + np.tile(np.arange(3), len(quarters))
    in_use = in_use.sort_values("period_end").drop_duplicates(["symbol", "use_month"], keep="last").set_index(["use_month", "symbol"])
    # The monthly panel (formation months are consecutive); a month is observed when a quarter is in use
    income = in_use["income"].unstack("symbol").reindex(index=formation_months)
    observed = in_use["period_end"].unstack("symbol").reindex(index=formation_months, columns=income.columns).notna()
    change = income - income.shift(12)
    def rose(lag):
        lagged = change.shift(lag)
        return (lagged > 0) | lagged.isna()
    def fell(lag):
        return change.shift(lag) <= 0
    streak = pd.DataFrame(0.0, index=income.index, columns=income.columns)
    rising = rose(0)
    for k in range(1, 9):
        streak = streak.mask(rising & fell(3 * k), float(k))
        rising = rising & rose(3 * k)
    signal = streak.where(observed)
    price = price.reindex(index=formation_months, columns=signal.columns)
    formed = signal.where(price > 5)
    formed.index = stamps
    # Each session's value: the latest formation before it, for that session's constituents, ranked among them
    values = formed.reindex(membership.index, method="ffill").reindex(columns=membership.columns).where(membership)
    counts = values.notna().sum(axis=1)
    shares = pd.Series(values.stack().value_counts(normalize=True)).sort_index()
    print("share of constituent-sessions at each streak length: " + ", ".join(f"{int(k)}: {v:.1%}" for k, v in shares.items()))
    print(f"constituents with a value per session: median {counts[counts > 0].median():.0f}, first session with one {counts[counts > 0].index[0]:%Y-%m-%d}; total time {time.time() - started:.0f} s")
    return (1 * values).rank(axis=1, pct=True) - 0.5
