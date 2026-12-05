# Archived reference snippet; not a standalone algorithm.
import gc
import time
from System import GC

def compute():
    # ChInv, Thomas and Zhang (2002), OpenAP #137: the 12-month change in inventory over the average of total assets now and
    # 12 months earlier, (invt - l12.invt) / ((at + l12.at) / 2), as OpenAP's ChInv.py builds it on its monthly panel of
    # annual accounts. CORRECTION of Sheet1 #30: OpenAP's DL_CompustatAnnual.py sets a missing invt to 0 before ChInv.py runs,
    # so a fiscal year without inventory counts as 0 here too (#30 left those firms out). As in OpenAP's m_aCompustat, a fiscal
    # year's accounts are used from six months after its end month, for twelve months, the latest fiscal year winning; the lag
    # is the panel's value 12 months earlier. Point in time: Morningstar month-end snapshots (the latest daily snapshot stamped
    # at or before each formation), each fiscal year's figures as first seen, used only from the formation it was first seen at.
    # Fields: balance_sheet.inventory and total_assets, twelve_months (the latest 10-K), kept only when the balance sheet's
    # period end matches the filing's. Formed at the close of each month's last session and carried forward, as #30.
    # Value: the signal times OpenAP's sign (-1), ranked among that session's SPY constituents with a value, minus 0.5.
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
                    rows.append((month, f.symbol, statements.period_ending_date.twelve_months, balance.period_ending_date.twelve_months,
                                 balance.inventory.twelve_months, balance.total_assets.twelve_months))
        del snapshot
    gc.collect()
    GC.Collect()
    print(f"{len(formation_months)} month-end snapshots, {len(rows)} rows, in {time.time() - started:.0f} s")
    records = pd.DataFrame(rows, columns=["month", "symbol", "period_end", "balance_end", "inventory", "assets"])
    for column in ["period_end", "balance_end"]:
        records[column] = pd.to_datetime(records[column].map(lambda d: d if getattr(d, "year", 0) >= 1900 else None), errors="coerce")
    for column in ["inventory", "assets"]:
        records[column] = pd.to_numeric(records[column], errors="coerce")
    # Each fiscal year as first seen, in use from six months after its end month for twelve months, from the month it was
    # first seen; where several are in use, the latest fiscal year. Missing inventory counts as 0, as in OpenAP.
    reports = records[records["period_end"].notna() & (records["balance_end"] == records["period_end"])]
    reports = reports.sort_values("month").drop_duplicates(["symbol", "period_end"], keep="first").copy()
    print(f"{len(reports)} fiscal years; inventory missing in {reports['inventory'].isna().mean():.1%} (counted as 0), zero in {(reports['inventory'] == 0).mean():.1%}")
    reports["inventory"] = reports["inventory"].fillna(0.0)
    available = np.asarray(reports["period_end"].dt.year * 12 + reports["period_end"].dt.month + 6)
    in_use = reports.loc[reports.index.repeat(12)].copy()
    in_use["use_month"] = np.repeat(available, 12) + np.tile(np.arange(12), len(reports))
    in_use = in_use[in_use["use_month"] >= in_use["month"]]
    in_use = in_use.sort_values("period_end").drop_duplicates(["symbol", "use_month"], keep="last").set_index(["use_month", "symbol"])
    # The monthly panel (formation months are consecutive) and its values 12 months earlier
    inventory = in_use["inventory"].unstack("symbol").reindex(index=formation_months)
    assets = in_use["assets"].unstack("symbol").reindex(index=formation_months, columns=inventory.columns)
    signal = ((inventory - inventory.shift(12)) / ((assets + assets.shift(12)) / 2)).replace([np.inf, -np.inf], np.nan)
    formed = signal.copy()
    formed.index = stamps
    # Each session's value: the latest formation before it, for that session's constituents, ranked among them
    values = formed.reindex(membership.index, method="ffill").reindex(columns=membership.columns).where(membership)
    counts = values.notna().sum(axis=1)
    print(f"constituents with a value per session: median {counts[counts > 0].median():.0f}, first session with one {counts[counts > 0].index[0]:%Y-%m-%d}; total time {time.time() - started:.0f} s")
    return (-1 * values).rank(axis=1, pct=True) - 0.5
