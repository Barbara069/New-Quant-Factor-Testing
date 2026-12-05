# Archived reference snippet; not a standalone algorithm.
import gc
import time
from System import GC

def compute():
    # roaq, Balakrishnan, Bartov and Faurel (2010), OpenAP #27: quarterly income before extraordinary items over total assets three
    # months earlier on the monthly panel, ibq / l3.atq, as OpenAP's roaq.py. Morningstar (three_months): ibq is net_income less
    # net_income_discontinuous_operations (0 when missing), atq is total_assets. SignalDoc filter abs(prc) > 1.
    # Common construction (batch 9): SPY's constituents from the ETF-constituents listing (stamps kept; members from the listing, as
    # some rows lack weights); Morningstar month-end snapshots, each fiscal year or quarter used as first seen and only from then;
    # annual figures as OpenAP's m_aCompustat (from six months after the fiscal year's end month, for 12 months, the latest winning; an
    # item counts only when its statement's period end is the filing's; OpenAP's zero-fills; years without at or ni dropped), quarterly
    # as m_QCompustat (from the later of three months after the quarter's end month and first seen, for three months); market cap (0 as
    # missing), raw price, SIC. Formation per SignalDoc.csv's portfolio period and start month (Ringo, Nov 10): ranked at the close of
    # each formation month's last session among its constituents with a value, held until the next formation for stocks that stay.
    started = time.time()
    end = pd.Timestamp(research.end)
    listing = qb.universe_history(qb.add_universe(qb.universe.etf(research.spy)), research.start, research.end, flatten=True)
    membership = listing.assign(listed=True)["listed"].unstack("symbol", fill_value=False)
    membership = membership[~membership.index.duplicated(keep="last")].sort_index()
    del listing
    wanted = set(membership.columns)
    first = pd.Timestamp(2005, 6, 1)
    spy = qb.history(research.spy, first - timedelta(days=40), research.end, Resolution.DAILY, fill_forward=False)
    sessions = pd.DatetimeIndex(sorted(set((pd.DatetimeIndex(spy.index.get_level_values("time")) - pd.Timedelta(nanoseconds=1)).normalize())))
    months = np.asarray(sessions.year * 12 + sessions.month)
    is_month_end = np.r_[months[1:] != months[:-1], False] & (sessions >= first)
    panel_months, stamps = months[is_month_end], sessions[is_month_end] + pd.Timedelta(days=1)
    fields = {
        "q_end": "financial_statements.period_ending_date.three_months",
        "q_is_end": "financial_statements.income_statement.period_ending_date.three_months",
        "q_bs_end": "financial_statements.balance_sheet.period_ending_date.three_months",
        "q_ni": "financial_statements.income_statement.net_income.three_months",
        "q_disc": "financial_statements.income_statement.net_income_discontinuous_operations.three_months",
        "q_at": "financial_statements.balance_sheet.total_assets.three_months",
        "price": "price",
    }
    universe = qb.add_universe(lambda fundamentals: [f.symbol for f in fundamentals if f.symbol in wanted])
    def read(item, path):
        for part in path.split("."):
            item = getattr(item, part)
        return item
    rows = []
    for month, stamp in zip(panel_months, stamps):
        snapshot = qb.universe_history(universe, (stamp - timedelta(days=6)).to_pydatetime(), min(stamp + timedelta(days=1), end).to_pydatetime())
        latest_time, latest = None, None
        for (_, snapshot_time), fundamentals in snapshot.items():
            snapshot_time = pd.Timestamp(snapshot_time)
            if snapshot_time <= stamp and (latest_time is None or snapshot_time > latest_time):
                latest_time, latest = snapshot_time, fundamentals
        if latest is not None:
            rows += [[month, f.symbol] + [read(f, path) for path in fields.values()] for f in latest if f.symbol in wanted]
        del snapshot
    gc.collect()
    GC.Collect()
    records = pd.DataFrame(rows, columns=["month", "symbol"] + list(fields))
    for column in fields:
        if column.endswith("_end"):
            records[column] = pd.to_datetime(records[column].map(lambda d: d if getattr(d, "year", 0) >= 1900 else None), errors="coerce")
        elif column != "exchange":
            records[column] = pd.to_numeric(records[column], errors="coerce")
    symbols = pd.Index(records["symbol"].unique())
    def panel(frame, column):
        return frame[column].unstack("symbol").reindex(index=panel_months, columns=symbols)
    print(f"{len(panel_months)} month-end snapshots, {len(rows)} rows, in {time.time() - started:.0f} s")
    # Quarterly accounts (m_QCompustat)
    quarters = records[records["q_end"].notna()].sort_values("month").drop_duplicates(["symbol", "q_end"], keep="first").copy()
    for item, end_column in {'q_ni': 'q_is_end', 'q_disc': 'q_is_end', 'q_at': 'q_bs_end'}.items():
        quarters[item] = quarters[item].where(quarters[end_column] == quarters["q_end"])
    quarters["q_ib"] = quarters["q_ni"] - quarters["q_disc"].fillna(0)
    end_month = np.asarray(quarters["q_end"].dt.year * 12 + quarters["q_end"].dt.month)
    quarters["available"] = np.maximum(end_month + 3, np.asarray(quarters["month"]))
    quarters = quarters[np.asarray(quarters["month"]) - end_month <= 6]
    quarters = quarters.sort_values("q_end").drop_duplicates(["symbol", "available"], keep="last")
    q_use = quarters.loc[quarters.index.repeat(3)].copy()
    q_use["use_month"] = np.repeat(np.asarray(quarters["available"]), 3) + np.tile(np.arange(3), len(quarters))
    q_use = q_use.sort_values("q_end").drop_duplicates(["symbol", "use_month"], keep="last").set_index(["use_month", "symbol"])
    Q = {item: panel(q_use, "q_" + item[:-1]) for item in ['ibq', 'atq']}
    print(f"{len(quarters)} quarters")
    latest = records.drop_duplicates(["month", "symbol"], keep="last").set_index(["month", "symbol"])
    S = {item: panel(latest, item) for item in ['price']}
    # The signal on the monthly panel (OpenAP's code)
    signal = Q["ibq"] / Q["atq"].shift(3)
    signal = signal.replace([np.inf, -np.inf], np.nan)
    signal = signal.where(S["price"] > 1)  # SignalDoc filter abs(prc) > 1
    # Formation: SignalDoc portfolio period 1 month, start month 12; sign +1
    month_of_year = (panel_months - 1) % 12 + 1
    formed = (1 * signal)[np.isin(month_of_year, sorted({(12 - 1 + k * 1) % 12 + 1 for k in range(13)}))]
    formed.index = stamps[np.isin(month_of_year, sorted({(12 - 1 + k * 1) % 12 + 1 for k in range(13)}))]
    members = membership.reindex(formed.index, method="ffill").reindex(columns=formed.columns).astype(float).fillna(0) > 0
    formed = formed.where(members)
    counts = formed.notna().sum(axis=1)
    ranked = formed.rank(axis=1, pct=True) - 0.5
    values = ranked.reindex(membership.index, method="ffill").reindex(columns=membership.columns).where(membership)
    print(f"{int((counts > 0).sum())} formations with values, from {counts[counts > 0].index[0]:%Y-%m-%d}; constituents with a value per formation: median {counts[counts > 0].median():.0f}, min {counts[counts > 0].min()}; total time {time.time() - started:.0f} s")
    return values
