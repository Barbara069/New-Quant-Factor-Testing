# Archived reference snippet; not a standalone algorithm.
import gc
import time
from System import GC

def compute():
    # NumEarnIncrease, Loh and Warachka (2012), OpenAP #149: the number of consecutive quarters, up to 8, whose income before
    # extraordinary items (ibq) rose from the same quarter a year earlier, as OpenAP's NumEarnIncrease.py builds it on its
    # monthly panel of quarterly accounts: chearn = ibq - l12.ibq; the value is k when chearn and its lags 3, ..., 3(k-1) months
    # are positive or missing and its lag 3k is not positive (0 otherwise; a missing change counts as positive), for every month a
    # quarter is in use. Price at or below $5 is left out (SignalDoc filter abs(prc) > 5). As in OpenAP's m_QCompustat, a quarter
    # is used from the later of three months after its end month and its announcement month, for three months, the latest quarter
    # winning, and a quarter announced more than six months after its end is dropped. Point in time: Morningstar month-end
    # snapshots (the latest daily snapshot stamped at or before each formation), each quarter's figures as first seen, and the
    # month a quarter is first seen stands in for its announcement month.
    # CORRECTIONS of Sheet1 #37 (code mistakes): (1) ibq is Morningstar's income_statement net_income less
    # net_income_discontinuous_operations (0 when missing), three_months; #37 also subtracted net_income_extraordinary, which isn't
    # extraordinary items. (2) Ties: #37's average ranks put the 46% tied at 0 in neither tenth, so it never went short. Here the
    # sort is OpenAP's (01_PortfolioFunction.R single_sort): a tied group that reaches the bottom or top tenth belongs to it, a
    # session where one group reaches both tenths has no cut and no positions, and the long and short legs are equally weighted,
    # as OpenAP's long-short. With unequal legs the positions are set here: +N / (long count) on the long leg and -N / (short
    # count) on the short leg, N the session's count of valued constituents, 0 in between, so each leg holds all the capital.
    # Formed at the close of each month's last session and carried forward (SignalDoc period 1). Sign +1.
    # Targets: SPY's constituents on each date; each universe row keeps its stamp, the midnight after the session it lists (V3).
    started = time.time()
    end = pd.Timestamp(research.end)
    constituents = qb.universe_history(qb.add_universe(qb.universe.etf(research.spy)), research.start, research.end, flatten=True)
    membership = constituents["weight"].unstack("symbol").notna()
    membership = membership[~membership.index.duplicated(keep="last")].sort_index()
    del constituents
    wanted = set(membership.columns)
    # Formations: each month's last SPY session, from 2004-01 (five years of quarters before the targets start), except the
    # latest session, whose month isn't over. A formation is known at its session's close: stamp it at the midnight after.
    spy = qb.history(research.spy, datetime(2003, 12, 1), research.end, Resolution.DAILY, fill_forward=False)
    sessions = pd.DatetimeIndex(sorted(set((pd.DatetimeIndex(spy.index.get_level_values("time")) - pd.Timedelta(nanoseconds=1)).normalize())))
    months = np.asarray(sessions.year * 12 + sessions.month)
    is_formation = np.r_[months[1:] != months[:-1], False] & (sessions >= pd.Timestamp(2004, 1, 1))
    formation_months, stamps = months[is_formation], sessions[is_formation] + pd.Timedelta(days=1)
    # Month-end Morningstar snapshots of the constituents, each request ending by research.end
    universe = qb.add_universe(lambda fundamentals: [f.symbol for f in fundamentals if f.symbol in wanted])
    rows = []
    for month, stamp in zip(formation_months, stamps):
        snapshot = qb.universe_history(universe, (stamp - timedelta(days=6)).to_pydatetime(), min(stamp + timedelta(days=1), end).to_pydatetime())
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
                                 income.net_income_discontinuous_operations.three_months))
        del snapshot
    gc.collect()
    GC.Collect()
    print(f"{len(formation_months)} month-end snapshots, {len(rows)} rows, in {time.time() - started:.0f} s")
    records = pd.DataFrame(rows, columns=["month", "symbol", "price", "period_end", "net_income", "discontinued"])
    records["period_end"] = pd.to_datetime(records["period_end"].map(lambda d: d if getattr(d, "year", 0) >= 1900 else None), errors="coerce")
    for column in ["price", "net_income", "discontinued"]:
        records[column] = pd.to_numeric(records[column], errors="coerce")
    records["income"] = records["net_income"] - records["discontinued"].fillna(0)
    price = records.drop_duplicates(["month", "symbol"], keep="last").set_index(["month", "symbol"])["price"].unstack("symbol")
    # Each quarter as first seen; usable from the later of three months after its end month and the month first seen,
    # dropped if first seen more than six months after its end month; in use for three months, the latest quarter winning
    quarters = records[records["period_end"].notna()]
    quarters = quarters.sort_values("month").drop_duplicates(["symbol", "period_end"], keep="first").copy()
    print(f"{len(quarters)} quarters; net income missing in {quarters['net_income'].isna().mean():.1%}, discontinued operations nonzero in {(quarters['discontinued'].fillna(0) != 0).mean():.1%}")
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
    # Each session's value: the latest formation before it, for that session's constituents
    values = 1 * formed.reindex(membership.index, method="ffill").reindex(columns=membership.columns).where(membership)
    shares = pd.Series(values.stack().value_counts(normalize=True)).sort_index()
    print("share of constituent-sessions at each streak length: " + ", ".join(f"{int(k)}: {v:.1%}" for k, v in shares.items()))
    # OpenAP's sort with deciles: a tied group in the bottom (top) tenth if any of its places is
    low = values.rank(axis=1, pct=True, method="min")
    high = values.rank(axis=1, pct=True, method="max")
    is_short, is_long = (low <= 0.1) & values.notna(), (high > 0.9) & values.notna()
    degenerate = (is_short & is_long).any(axis=1)
    valued = values.notna().sum(axis=1)
    long_count, short_count = is_long.sum(axis=1), is_short.sum(axis=1)
    positions = pd.DataFrame(0.0, index=values.index, columns=values.columns).where(values.notna())
    positions = positions.mask(is_long, (valued / long_count.replace(0, np.nan)).to_numpy()[:, None] * np.ones(values.shape))
    positions = positions.mask(is_short, -(valued / short_count.replace(0, np.nan)).to_numpy()[:, None] * np.ones(values.shape))
    positions.loc[degenerate] = np.nan
    on = valued > 0
    print(f"sessions with values {int(on.sum())}, without a cut {int(degenerate[on].sum())}; long {(long_count / valued)[on].mean():.1%} and short {(short_count / valued)[on].mean():.1%} of valued constituents on average; total time {time.time() - started:.0f} s")
    return positions
