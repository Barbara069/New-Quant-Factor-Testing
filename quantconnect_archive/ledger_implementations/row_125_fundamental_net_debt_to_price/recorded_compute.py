# Archived reference snippet; not a standalone algorithm.
import gc
import time
from System import GC

def compute():
    # NetDebtPrice, Penman, Richardson and Tuna (2007), OpenAP #125: (dltt + dlc + pstk + dvpa - tstkp - che) / market value, excluding
    # SIC 6000-6999 and firms missing at, ib, csho, ceq or prcc_f, kept only in the 3rd to 5th quintile of log(ceq / market value)
    # that month, as OpenAP's NetDebtPrice.py (quintiles among that month's SPY constituents). Morningstar has neither dvpa nor tstkp
    # (OpenAP zero-fills both: 0). Morningstar (twelve_months): long_term_debt_and_capital_lease_obligation,
    # current_debt_and_capital_lease_obligation, preferred_stock, cash_cash_equivalents_and_marketable_securities, net income less
    # discontinued operations, common_stock_equity; shares outstanding for csho, raw price for prcc_f; market cap; SIC.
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
        "dltt": "financial_statements.balance_sheet.long_term_debt_and_capital_lease_obligation.twelve_months",
        "dlc": "financial_statements.balance_sheet.current_debt_and_capital_lease_obligation.twelve_months",
        "pstk": "financial_statements.balance_sheet.preferred_stock.twelve_months",
        "che": "financial_statements.balance_sheet.cash_cash_equivalents_and_marketable_securities.twelve_months",
        "ni": "financial_statements.income_statement.net_income.twelve_months",
        "disc": "financial_statements.income_statement.net_income_discontinuous_operations.twelve_months",
        "ceq": "financial_statements.balance_sheet.common_stock_equity.twelve_months",
        "at": "financial_statements.balance_sheet.total_assets.twelve_months",
        "mcap": "market_cap",
        "sic": "asset_classification.sic",
        "shares": "company_profile.shares_outstanding",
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
    # Annual accounts (m_aCompustat)
    years = records[records["fy_end"].notna()].sort_values("month").drop_duplicates(["symbol", "fy_end"], keep="first").copy()
    for item, end_column in {'dltt': 'bs_end', 'dlc': 'bs_end', 'pstk': 'bs_end', 'che': 'bs_end', 'ni': 'is_end', 'disc': 'is_end', 'ceq': 'bs_end', 'at': 'bs_end'}.items():
        years[item] = years[item].where(years[end_column] == years["fy_end"])
    for item in ['che']:  # OpenAP's zero-fills
        years[item] = years[item].fillna(0.0)
    years["ib"] = years["ni"] - years["disc"].fillna(0)
    years = years[years["at"].notna() & years["ni"].notna()]
    available = np.asarray(years["fy_end"].dt.year * 12 + years["fy_end"].dt.month + 6)
    in_use = years.loc[years.index.repeat(12)].copy()
    in_use["use_month"] = np.repeat(available, 12) + np.tile(np.arange(12), len(years))
    in_use = in_use[in_use["use_month"] >= in_use["month"]]
    in_use = in_use.sort_values("fy_end").drop_duplicates(["symbol", "use_month"], keep="last").set_index(["use_month", "symbol"])
    A = {item: panel(in_use, item) for item in ['dltt', 'dlc', 'pstk', 'che', 'ib', 'ceq', 'at']}
    print(f"{len(years)} fiscal years")
    latest = records.drop_duplicates(["month", "symbol"], keep="last").set_index(["month", "symbol"])
    S = {item: panel(latest, item) for item in ['mcap', 'sic', 'shares', 'price']}
    S["mcap"] = S["mcap"].where(S["mcap"] > 0)
    # The signal on the monthly panel (OpenAP's code)
    signal = (A["dltt"] + A["dlc"] + A["pstk"] - A["che"]) / S["mcap"]
    signal = signal.where(~((S["sic"] >= 6000) & (S["sic"] <= 6999)))
    signal = signal.where(A["at"].notna() & A["ib"].notna() & S["shares"].notna() & A["ceq"].notna() & S["price"].notna())
    current = pd.DataFrame(membership.reindex(stamps, method="ffill").reindex(columns=symbols).astype(float).fillna(0).to_numpy() > 0, index=panel_months, columns=symbols)
    book_to_market = np.log(A["ceq"].where(A["ceq"] > 0) / S["mcap"]).where(current)
    quintile = book_to_market.rank(axis=1, pct=True).mul(5).apply(np.ceil)
    signal = signal.where(quintile > 2)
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
