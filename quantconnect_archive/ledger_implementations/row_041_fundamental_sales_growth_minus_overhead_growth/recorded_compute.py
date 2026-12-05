# Archived reference snippet; not a standalone algorithm.
import gc
import time
from System import GC

def compute():
    # GrSaleToGrOverhead, Abarbanell and Bushee (1998), OpenAP #128: sales growth minus overhead (xsga) growth, each relative
    # to the average of the values 12 and 24 months earlier on the monthly panel of annual accounts; where that is missing
    # (or its base is 0), the same growths relative to the value 12 months earlier, as OpenAP's GrSaleToGrOverhead.py builds
    # it. Compustat's xsga includes R&D and Morningstar's SG&A doesn't, so xsga is SG&A plus R&D (missing R&D as 0). As in
    # OpenAP's m_aCompustat, a fiscal year's accounts are used from six months after its end month, for twelve months, the
    # latest fiscal year winning. Point in time: the accounts come from Morningstar month-end snapshots (the latest daily
    # snapshot stamped at or before each formation), each fiscal year's figures as first seen, and a fiscal year is used only
    # from the formation it was first seen at. Morningstar fields, twelve_months (the latest 10-K): income_statement
    # total_revenue, selling_general_and_administration and research_and_development (expense lines are stored negative, so
    # their sizes are used), kept only when the income statement's period end matches the filing's. Formed at the close of
    # each month's last session and carried forward; the current month isn't over, so it isn't formed. Value: the signal
    # times OpenAP's sign (+1), ranked among that session's SPY constituents with a value, minus 0.5.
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
                    income = statements.income_statement
                    rows.append((month, f.symbol, statements.period_ending_date.twelve_months, income.period_ending_date.twelve_months,
                                 income.total_revenue.twelve_months, income.selling_general_and_administration.twelve_months,
                                 income.research_and_development.twelve_months))
        del snapshot
    gc.collect()
    GC.Collect()
    print(f"{len(formation_months)} month-end snapshots, {len(rows)} rows, in {time.time() - started:.0f} s")
    records = pd.DataFrame(rows, columns=["month", "symbol", "period_end", "income_end", "sales", "sga", "rd"])
    for column in ["period_end", "income_end"]:
        records[column] = pd.to_datetime(records[column].map(lambda d: d if getattr(d, "year", 0) >= 1900 else None), errors="coerce")
    for column in ["sales", "sga", "rd"]:
        records[column] = pd.to_numeric(records[column], errors="coerce")
    # Each fiscal year as first seen, in use from six months after its end month for twelve months, from the month it was
    # first seen; where several are in use, the latest fiscal year
    reports = records[records["period_end"].notna() & (records["income_end"] == records["period_end"])]
    reports = reports.sort_values("month").drop_duplicates(["symbol", "period_end"], keep="first").copy()
    reports["overhead"] = reports["sga"].abs() + reports["rd"].abs().fillna(0)
    print(f"{len(reports)} fiscal years; sales missing in {reports['sales'].isna().mean():.1%}, overhead missing in {reports['overhead'].isna().mean():.1%}")
    available = np.asarray(reports["period_end"].dt.year * 12 + reports["period_end"].dt.month + 6)
    in_use = reports.loc[reports.index.repeat(12)].copy()
    in_use["use_month"] = np.repeat(available, 12) + np.tile(np.arange(12), len(reports))
    in_use = in_use[in_use["use_month"] >= in_use["month"]]
    in_use = in_use.sort_values("period_end").drop_duplicates(["symbol", "use_month"], keep="last").set_index(["use_month", "symbol"])
    # The monthly panel (formation months are consecutive) and its values 12 and 24 months earlier
    sales = in_use["sales"].unstack("symbol").reindex(index=formation_months)
    overhead = in_use["overhead"].unstack("symbol").reindex(index=formation_months, columns=sales.columns)
    def growth(now, base):
        return ((now - base) / base.where(base != 0)).replace([np.inf, -np.inf], np.nan)
    two_year = growth(sales, 0.5 * (sales.shift(12) + sales.shift(24))) - growth(overhead, 0.5 * (overhead.shift(12) + overhead.shift(24)))
    one_year = growth(sales, sales.shift(12)) - growth(overhead, overhead.shift(12))
    formed = two_year.where(two_year.notna(), one_year)
    formed.index = stamps
    # Each session's value: the latest formation before it, for that session's constituents, ranked among them
    values = formed.reindex(membership.index, method="ffill").reindex(columns=membership.columns).where(membership)
    counts = values.notna().sum(axis=1)
    print(f"constituents with a value per session: median {counts[counts > 0].median():.0f}, first session with one {counts[counts > 0].index[0]:%Y-%m-%d}; total time {time.time() - started:.0f} s")
    return (1 * values).rank(axis=1, pct=True) - 0.5
