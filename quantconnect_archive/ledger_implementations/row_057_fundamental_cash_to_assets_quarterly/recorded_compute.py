# Archived reference snippet; not a standalone algorithm.
import gc
import time
from System import GC

def compute():
    # Cash, Palazzo (2012), OpenAP #127: quarterly cash and short-term investments over total assets, cheq / atq, for atq > 0,
    # as OpenAP's Cash.py builds it: each quarter is used from the month it is announced (rdq) for three months, the newest
    # announcement winning. CORRECTION of Sheet1 #34: OpenAP's DL_CompustatQuarterly.py sets a missing cheq to 0 before Cash.py
    # runs, so a quarter without cash counts as 0 here too (#34 left those firms out). Point in time: the quarters come from
    # Morningstar month-end snapshots (the latest daily snapshot stamped at or before each formation), each quarter's figures as
    # first seen, and the month a quarter is first seen stands in for its announcement month (Morningstar can carry a quarter a
    # few weeks after the announcement, never before). Morningstar fields, three_months (the latest quarter, the fourth from the
    # 10-K): balance_sheet.cash_cash_equivalents_and_marketable_securities and total_assets, kept only when the balance sheet's
    # period end matches the filing's. Formed at the close of each month's last session and carried forward, as #34.
    # Value: the signal times OpenAP's sign (+1), ranked among that session's SPY constituents with a value, minus 0.5.
    # Targets: SPY's constituents on each date; each universe row keeps its stamp, the midnight after the session it lists (V3).
    started = time.time()
    end = pd.Timestamp(research.end)
    constituents = qb.universe_history(qb.add_universe(qb.universe.etf(research.spy)), research.start, research.end, flatten=True)
    membership = constituents["weight"].unstack("symbol").notna()
    membership = membership[~membership.index.duplicated(keep="last")].sort_index()
    del constituents
    wanted = set(membership.columns)
    # Formations: each month's last SPY session, from 2005-12, except the latest session, whose month isn't over.
    # A formation is known at its session's close: stamp it at the midnight after.
    spy = qb.history(research.spy, datetime(2005, 11, 1), research.end, Resolution.DAILY, fill_forward=False)
    sessions = pd.DatetimeIndex(sorted(set((pd.DatetimeIndex(spy.index.get_level_values("time")) - pd.Timedelta(nanoseconds=1)).normalize())))
    months = np.asarray(sessions.year * 12 + sessions.month)
    is_formation = np.r_[months[1:] != months[:-1], False] & (sessions >= pd.Timestamp(2005, 12, 1))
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
                    statements = f.financial_statements
                    balance = statements.balance_sheet
                    rows.append((month, f.symbol, statements.period_ending_date.three_months, balance.period_ending_date.three_months,
                                 balance.cash_cash_equivalents_and_marketable_securities.three_months, balance.total_assets.three_months))
        del snapshot
    gc.collect()
    GC.Collect()
    print(f"{len(formation_months)} month-end snapshots, {len(rows)} rows, in {time.time() - started:.0f} s")
    records = pd.DataFrame(rows, columns=["month", "symbol", "period_end", "balance_end", "cash", "assets"])
    for column in ["period_end", "balance_end"]:
        records[column] = pd.to_datetime(records[column].map(lambda d: d if getattr(d, "year", 0) >= 1900 else None), errors="coerce")
    for column in ["cash", "assets"]:
        records[column] = pd.to_numeric(records[column], errors="coerce")
    # Each quarter as first seen, in use for three months from the month it was first seen; the newest wins.
    # Missing cash counts as 0, as in OpenAP.
    quarters = records[records["period_end"].notna() & (records["balance_end"] == records["period_end"]) & (records["assets"] > 0)]
    quarters = quarters.sort_values("month").drop_duplicates(["symbol", "period_end"], keep="first").copy()
    print(f"{len(quarters)} quarters; cash missing in {quarters['cash'].isna().mean():.1%} (counted as 0), negative in {(quarters['cash'] < 0).mean():.1%}")
    quarters["cash"] = quarters["cash"].fillna(0.0)
    in_use = quarters.loc[quarters.index.repeat(3)].copy()
    in_use["use_month"] = np.repeat(np.asarray(quarters["month"]), 3) + np.tile(np.arange(3), len(quarters))
    in_use = in_use.sort_values(["month", "period_end"]).drop_duplicates(["symbol", "use_month"], keep="last")
    in_use["signal"] = in_use["cash"] / in_use["assets"]
    formed = in_use.set_index(["use_month", "symbol"])["signal"].unstack("symbol").reindex(index=formation_months)
    formed.index = stamps
    # Each session's value: the latest formation before it, for that session's constituents, ranked among them
    values = formed.reindex(membership.index, method="ffill").reindex(columns=membership.columns).where(membership)
    counts = values.notna().sum(axis=1)
    print(f"constituents with a value per session: median {counts[counts > 0].median():.0f}, first session with one {counts[counts > 0].index[0]:%Y-%m-%d}; total time {time.time() - started:.0f} s")
    return (1 * values).rank(axis=1, pct=True) - 0.5
