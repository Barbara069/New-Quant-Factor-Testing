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
                    statements = f.financial_statements
                    income, balance = statements.income_statement, statements.balance_sheet
                    cash_flow = statements.cash_flow_statement
                    rows.append((month, f.symbol, statements.period_ending_date.twelve_months,
                                 income.period_ending_date.twelve_months, balance.period_ending_date.twelve_months,
                                 cash_flow.period_ending_date.twelve_months,
                                 income.net_income_continuous_operations.twelve_months,
                                 cash_flow.operating_cash_flow.twelve_months,
                                 balance.total_assets.twelve_months, balance.long_term_debt.twelve_months,
                                 balance.current_assets.twelve_months, balance.current_liabilities.twelve_months,
                                 balance.ordinary_shares_number.twelve_months,
                                 income.gross_profit.twelve_months, income.total_revenue.twelve_months))
        del snapshot
    gc.collect()
    GC.Collect()
    print(f"{len(formation_months)} month-end snapshots, {len(rows)} rows, in {time.time() - started:.0f} s")
    records = pd.DataFrame(rows, columns=["month", "symbol", "period_end", "income_end", "balance_end", "cash_end",
                                          "ni", "cfo", "ta", "ltd", "ca", "cl", "sh", "gp", "rev"])
    for column in ["period_end", "income_end", "balance_end", "cash_end"]:
        records[column] = pd.to_datetime(records[column].map(lambda d: d if getattr(d, "year", 0) >= 1900 else None), errors="coerce")
    for column in ["ni", "cfo", "ta", "ltd", "ca", "cl", "sh", "gp", "rev"]:
        records[column] = pd.to_numeric(records[column], errors="coerce")
    # Each fiscal year as first seen, with the three statements' period ends matching the filing's
    reports = records[records["period_end"].notna() & (records["income_end"] == records["period_end"]) &
                      (records["balance_end"] == records["period_end"]) & (records["cash_end"] == records["period_end"])]
    reports = reports.sort_values("month").drop_duplicates(["symbol", "period_end"], keep="first")
    # The previous fiscal year on file, per symbol: the latest period_end before the current one,
    # first seen by the current one's first-seen month
    r = reports.reset_index().rename(columns={"index": "rid"})
    pairs = r.merge(r, on="symbol", suffixes=("", "_p"))
    pairs = pairs[(pairs["period_end_p"] < pairs["period_end"]) & (pairs["month_p"] <= pairs["month"])]
    best = pairs.loc[pairs.groupby("rid")["period_end_p"].idxmax(), ["rid", "rid_p", "ni_p", "ta_p", "ltd_p", "ca_p", "cl_p", "sh_p", "gp_p", "rev_p"]]
    # The total assets of the fiscal year before the previous one, for ROA and asset turnover of the year before
    pmap = best[["rid", "rid_p", "ta_p"]]
    pmap2 = pmap.merge(pmap, left_on="rid_p", right_on="rid", suffixes=("", "_gp"))
    pmap2 = pmap2[["rid", "ta_p_gp"]].drop_duplicates("rid")
    best = best.merge(pmap2, on="rid", how="left").rename(columns={"ta_p_gp": "ta_p2"})
    reports = r.merge(best[["rid", "ni_p", "ta_p", "ltd_p", "ca_p", "cl_p", "sh_p", "gp_p", "rev_p", "ta_p2"]], on="rid", how="left")
    # Piotroski's (2000) nine signals, all on that fiscal year and the years before it
    ta_p = reports["ta_p"].where(reports["ta_p"] > 0)
    ta_p2 = reports["ta_p2"].where(reports["ta_p2"] > 0)
    roa = reports["ni"] / ta_p
    roa_p = reports["ni_p"] / ta_p2
    avg_ta = (reports["ta"] + reports["ta_p"]) / 2
    avg_ta_p = (reports["ta_p"] + reports["ta_p2"]) / 2
    lev = reports["ltd"] / avg_ta.where(avg_ta > 0)
    lev_p = reports["ltd_p"] / avg_ta_p.where(avg_ta_p > 0)
    cr = reports["ca"] / reports["cl"].where(reports["cl"] != 0)
    cr_p = reports["ca_p"] / reports["cl_p"].where(reports["cl_p"] != 0)
    gm = reports["gp"] / reports["rev"].where(reports["rev"] != 0)
    gm_p = reports["gp_p"] / reports["rev_p"].where(reports["rev_p"] != 0)
    turn = reports["rev"] / ta_p
    turn_p = reports["rev_p"] / ta_p2
    s1 = (roa > 0).where(roa.notna()).astype(float)
    s2 = (reports["cfo"] > 0).where(reports["cfo"].notna()).astype(float)
    s3 = (roa > roa_p).where(roa.notna() & roa_p.notna()).astype(float)
    s4 = (reports["cfo"] > reports["ni"]).where(reports["cfo"].notna() & reports["ni"].notna()).astype(float)
    s5 = (lev < lev_p).where(lev.notna() & lev_p.notna()).astype(float)
    s6 = (cr > cr_p).where(cr.notna() & cr_p.notna()).astype(float)
    s7 = (reports["sh"] <= reports["sh_p"]).where(reports["sh"].notna() & reports["sh_p"].notna()).astype(float)
    s8 = (gm > gm_p).where(gm.notna() & gm_p.notna()).astype(float)
    s9 = (turn > turn_p).where(turn.notna() & turn_p.notna()).astype(float)
    reports["fscore"] = s1 + s2 + s3 + s4 + s5 + s6 + s7 + s8 + s9
    # In use from four months after the fiscal year's end month, for twelve months, from the month
    # it was first seen; where several are in use, the latest fiscal year
    in_use = reports.loc[reports.index.repeat(12)].copy()
    available = np.asarray(reports["period_end"].dt.year * 12 + reports["period_end"].dt.month + 4)
    in_use["use_month"] = np.repeat(available, 12) + np.tile(np.arange(12), len(reports))
    in_use = in_use[in_use["use_month"] >= in_use["month"]]
    in_use = in_use.sort_values("period_end").drop_duplicates(["symbol", "use_month"], keep="last")
    signal = in_use.set_index(["use_month", "symbol"])["fscore"].unstack("symbol").reindex(index=formation_months)
    signal.index = stamps
    # Each session's value: the latest formation's F-score, minus that session's constituents'
    # average F-score, so the rule's sign is long above-average, short below-average
    values = signal.reindex(membership.index, method="ffill").reindex(columns=membership.columns).where(membership)
    return values.sub(values.mean(axis=1), axis=0)
