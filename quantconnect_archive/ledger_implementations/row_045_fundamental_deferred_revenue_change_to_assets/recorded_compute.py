# Archived reference snippet; not a standalone algorithm.
import gc
import time
from System import GC

def compute():
    # DelDRC, Prakash and Sinha (2013), OpenAP #81: the 12-month change in current deferred revenue over the average of total
    # assets now and 12 months earlier, (drc - l12.drc) / ((at + l12.at) / 2), as OpenAP's DelDRC.py builds it on its
    # monthly panel of annual accounts. Left without a value, as there: book equity (ceq) at or below 0, deferred revenue
    # of 0 with no change, revenue below $5 million, SIC 6000-6999. As in OpenAP's m_aCompustat, a fiscal year's accounts
    # are used from six months after its end month, for twelve months, the latest fiscal year winning, and a missing drc
    # counts as 0; the lag is the panel's value 12 months earlier. Point in time: the accounts come from Morningstar
    # month-end snapshots (the latest daily snapshot stamped at or before each formation), each fiscal year's figures as
    # first seen, and a fiscal year is used only from the formation it was first seen at. Morningstar fields: balance_sheet
    # current_deferred_revenue, total_assets and common_stock_equity, and income_statement total_revenue, twelve_months (the
    # latest 10-K), kept only when the statements' period ends match the filing's; SIC from asset_classification.sic in the
    # formation's snapshot. Formed at the close of each month's last session and carried forward; the current month isn't
    # over, so it isn't formed. Value: the signal times OpenAP's sign (+1), ranked among that session's SPY constituents
    # with a value, minus 0.5.
    # Targets: SPY's constituents on each date. Each universe row lists the members of the session before its stamp,
    # so stamp it at the start of that session, as the template does.
    started = time.time()
    constituents = qb.universe_history(qb.add_universe(qb.universe.etf(research.spy)), research.start, research.end, flatten=True)
    membership = constituents["weight"].unstack("symbol").notna()
    membership.index = membership.index - timedelta(days=1)
    membership = membership[~membership.index.duplicated(keep="last")].sort_index()
    del constituents
    wanted = set(membership.columns)
    # Formations: each month's last SPY session, from 2005-12, except the latest session, whose month isn't over.
    # A formation is known at its session's close: stamp it at the midnight after.
    spy = qb.history(research.spy, datetime(2005, 11, 1), research.end, Resolution.DAILY)
    sessions = pd.DatetimeIndex(sorted(set((pd.DatetimeIndex(spy.index.get_level_values("time")) - pd.Timedelta(nanoseconds=1)).normalize())))
    months = np.asarray(sessions.year * 12 + sessions.month)
    is_formation = np.r_[months[1:] != months[:-1], False] & (sessions >= pd.Timestamp(2005, 12, 1))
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
                    statements = f.financial_statements
                    income, balance = statements.income_statement, statements.balance_sheet
                    rows.append((month, f.symbol, f.asset_classification.sic, statements.period_ending_date.twelve_months,
                                 income.period_ending_date.twelve_months, balance.period_ending_date.twelve_months,
                                 balance.current_deferred_revenue.twelve_months, balance.total_assets.twelve_months,
                                 balance.common_stock_equity.twelve_months, income.total_revenue.twelve_months))
        del snapshot
    gc.collect()
    GC.Collect()
    print(f"{len(formation_months)} month-end snapshots, {len(rows)} rows, in {time.time() - started:.0f} s")
    records = pd.DataFrame(rows, columns=["month", "symbol", "sic", "period_end", "income_end", "balance_end", "deferred", "assets", "equity", "revenue"])
    for column in ["period_end", "income_end", "balance_end"]:
        records[column] = pd.to_datetime(records[column].map(lambda d: d if getattr(d, "year", 0) >= 1900 else None), errors="coerce")
    for column in ["sic", "deferred", "assets", "equity", "revenue"]:
        records[column] = pd.to_numeric(records[column], errors="coerce")
    sic = records.drop_duplicates(["month", "symbol"], keep="last").set_index(["month", "symbol"])["sic"].unstack("symbol")
    # Each fiscal year as first seen, in use from six months after its end month for twelve months, from the month it was
    # first seen; where several are in use, the latest fiscal year
    reports = records[records["period_end"].notna() & (records["income_end"] == records["period_end"]) & (records["balance_end"] == records["period_end"])]
    reports = reports.sort_values("month").drop_duplicates(["symbol", "period_end"], keep="first").copy()
    print(f"{len(reports)} fiscal years; current deferred revenue missing in {reports['deferred'].isna().mean():.1%} (counted as 0), zero in {(reports['deferred'] == 0).mean():.1%}")
    reports["deferred"] = reports["deferred"].fillna(0)
    available = np.asarray(reports["period_end"].dt.year * 12 + reports["period_end"].dt.month + 6)
    in_use = reports.loc[reports.index.repeat(12)].copy()
    in_use["use_month"] = np.repeat(available, 12) + np.tile(np.arange(12), len(reports))
    in_use = in_use[in_use["use_month"] >= in_use["month"]]
    in_use = in_use.sort_values("period_end").drop_duplicates(["symbol", "use_month"], keep="last").set_index(["use_month", "symbol"])
    # The monthly panel (formation months are consecutive) and its values 12 months earlier
    deferred = in_use["deferred"].unstack("symbol").reindex(index=formation_months)
    assets, equity, revenue = (in_use[column].unstack("symbol").reindex(index=formation_months, columns=deferred.columns) for column in ["assets", "equity", "revenue"])
    sic = sic.reindex(index=formation_months, columns=deferred.columns)
    signal = ((deferred - deferred.shift(12)) / ((assets + assets.shift(12)) / 2)).replace([np.inf, -np.inf], np.nan)
    excluded = (equity <= 0) | ((deferred == 0) & (signal == 0)) | (revenue < 5e6) | ((sic >= 6000) & (sic < 7000))
    print(f"firm-months with a change: {signal.notna().sum().sum()}; left out by the filters: {(signal.notna() & excluded).sum().sum()}, of which deferred revenue 0 with no change {(signal.notna() & (deferred == 0) & (signal == 0)).sum().sum()}")
    formed = signal.mask(excluded)
    formed.index = stamps
    # Each session's value: the latest formation before it, for that session's constituents, ranked among them
    values = formed.reindex(membership.index, method="ffill").reindex(columns=membership.columns).where(membership)
    counts = values.notna().sum(axis=1)
    print(f"constituents with a value per session: median {counts[counts > 0].median():.0f}, first session with one {counts[counts > 0].index[0]:%Y-%m-%d}; total time {time.time() - started:.0f} s")
    return (1 * values).rank(axis=1, pct=True) - 0.5
