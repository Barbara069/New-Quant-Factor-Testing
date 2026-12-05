# Archived reference snippet; not a standalone algorithm.
import gc
import time
from System import GC

def compute():
    # EquityDuration, Dechow, Sloan and Soliman (2004), OpenAP #64: Macaulay duration of equity from a 10-year forecast of cash
    # distributions (ROE autocorrelation 0.57, cost of equity 0.12, sales-growth autocorrelation 0.24, long-run growth 0.06) plus a
    # terminal term, over market value at the fiscal year's end, as OpenAP's EquityDuration.py. The previous fiscal year is the value 12
    # months earlier on the monthly panel (OpenAP: the previous annual row). Morningstar (twelve_months): common_stock_equity (ceq), net
    # income less discontinued operations (ib), total_revenue (sale); market cap at the fiscal year's end month for prcc_f x csho.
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
    first = pd.Timestamp(2005, 12, 1)
    spy = qb.history(research.spy, first - timedelta(days=40), research.end, Resolution.DAILY, fill_forward=False)
    sessions = pd.DatetimeIndex(sorted(set((pd.DatetimeIndex(spy.index.get_level_values("time")) - pd.Timedelta(nanoseconds=1)).normalize())))
    months = np.asarray(sessions.year * 12 + sessions.month)
    is_month_end = np.r_[months[1:] != months[:-1], False] & (sessions >= first)
    panel_months, stamps = months[is_month_end], sessions[is_month_end] + pd.Timedelta(days=1)
    fields = {
        "fy_end": "financial_statements.period_ending_date.twelve_months",
        "bs_end": "financial_statements.balance_sheet.period_ending_date.twelve_months",
        "is_end": "financial_statements.income_statement.period_ending_date.twelve_months",
        "ceq": "financial_statements.balance_sheet.common_stock_equity.twelve_months",
        "ni": "financial_statements.income_statement.net_income.twelve_months",
        "disc": "financial_statements.income_statement.net_income_discontinuous_operations.twelve_months",
        "sale": "financial_statements.income_statement.total_revenue.twelve_months",
        "at": "financial_statements.balance_sheet.total_assets.twelve_months",
        "mcap": "market_cap",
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
    # Annual accounts (m_aCompustat)
    years = records[records["fy_end"].notna()].sort_values("month").drop_duplicates(["symbol", "fy_end"], keep="first").copy()
    for item, end_column in {'ceq': 'bs_end', 'ni': 'is_end', 'disc': 'is_end', 'sale': 'is_end', 'at': 'bs_end'}.items():
        years[item] = years[item].where(years[end_column] == years["fy_end"])
    years["ib"] = years["ni"] - years["disc"].fillna(0)
    years = years[years["at"].notna() & years["ni"].notna()]
    available = np.asarray(years["fy_end"].dt.year * 12 + years["fy_end"].dt.month + 6)
    in_use = years.loc[years.index.repeat(12)].copy()
    in_use["use_month"] = np.repeat(available, 12) + np.tile(np.arange(12), len(years))
    in_use = in_use[in_use["use_month"] >= in_use["month"]]
    in_use = in_use.sort_values("fy_end").drop_duplicates(["symbol", "use_month"], keep="last").set_index(["use_month", "symbol"])
    A = {item: panel(in_use, item) for item in ['ceq', 'ib', 'sale', 'fy_end']}
    print(f"{len(years)} fiscal years")
    latest = records.drop_duplicates(["month", "symbol"], keep="last").set_index(["month", "symbol"])
    S = {item: panel(latest, item) for item in ['mcap']}
    S["mcap"] = S["mcap"].where(S["mcap"] > 0)
    # The signal on the monthly panel (OpenAP's code)
    fy_month = A["fy_end"].apply(lambda column: column.dt.year * 12 + column.dt.month)
    me = pd.DataFrame({column: S["mcap"][column].reindex(pd.Index(fy_month[column].fillna(-1).astype(int))).to_numpy() for column in fy_month.columns}, index=fy_month.index)
    roe = A["ib"] / A["ceq"].shift(12)
    growth = (A["sale"] / A["sale"].shift(12) - 1).replace([np.inf, -np.inf], np.nan)
    roe_t = 0.57 * roe + 0.12 * (1 - 0.57)
    growth_t = 0.24 * growth.fillna(0) + 0.06 * (1 - 0.24)
    book = A["ceq"] * (1 + growth_t)
    distribution = A["ceq"] - book + A["ceq"] * roe_t
    md_part, pv_part = distribution / 1.12, distribution / 1.12
    for year in range(2, 11):
        roe_t = 0.57 * roe_t + 0.12 * (1 - 0.57)
        growth_t = 0.24 * growth_t + 0.06 * (1 - 0.24)
        next_book = book * (1 + growth_t)
        distribution = book - next_book + book * roe_t
        md_part = md_part + year * distribution / 1.12 ** year
        pv_part = pv_part + distribution / 1.12 ** year
        book = next_book
    signal = md_part / me + (10 + 1.12 / 0.12) * (1 - pv_part / me)
    signal = signal.replace([np.inf, -np.inf], np.nan)
    # Formation: SignalDoc portfolio period 12 months, start month 6; sign -1
    month_of_year = (panel_months - 1) % 12 + 1
    formed = (-1 * signal)[np.isin(month_of_year, sorted({(6 - 1 + k * 12) % 12 + 1 for k in range(13)}))]
    formed.index = stamps[np.isin(month_of_year, sorted({(6 - 1 + k * 12) % 12 + 1 for k in range(13)}))]
    members = membership.reindex(formed.index, method="ffill").reindex(columns=formed.columns).astype(float).fillna(0) > 0
    formed = formed.where(members)
    counts = formed.notna().sum(axis=1)
    ranked = formed.rank(axis=1, pct=True) - 0.5
    values = ranked.reindex(membership.index, method="ffill").reindex(columns=membership.columns).where(membership)
    print(f"{int((counts > 0).sum())} formations with values, from {counts[counts > 0].index[0]:%Y-%m-%d}; constituents with a value per formation: median {counts[counts > 0].median():.0f}, min {counts[counts > 0].min()}; total time {time.time() - started:.0f} s")
    return values
