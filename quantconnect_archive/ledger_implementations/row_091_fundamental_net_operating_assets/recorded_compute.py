# Archived reference snippet; not a standalone algorithm.
import gc
import time
from System import GC

def compute():
    # NOA, Hirshleifer, Hou, Teoh and Zhang (2004), OpenAP #14: net operating assets over lagged total assets, as OpenAP's NOA.py:
    # operating assets at - che less operating liabilities at - dltt - mib - dc - ceq, over total assets 12 months earlier (OpenAP's dc
    # is convertible debt, built in its annual download; it and che and mib are zero-filled there). Morningstar: total_assets,
    # cash_cash_equivalents_and_marketable_securities, long_term_debt_and_capital_lease_obligation, minority_interest,
    # convertible_loans_total, common_stock_equity (twelve_months).
    # Common construction (batch 9): targets are SPY's constituents on each date, from the ETF-constituents listing (rows keep their
    # stamps, the midnight after the session they list; members come from the listing, since some rows carry no weights). Inputs come
    # from Morningstar month-end snapshots (the latest daily snapshot stamped at or before each month's last session's midnight); each
    # fiscal year or quarter is used as first seen and only from the month it was first seen. Annual figures follow OpenAP's
    # m_aCompustat: usable from six months after the fiscal year's end month, for twelve months, the latest fiscal year winning; an
    # item counts only when its statement's period end is the filing's; OpenAP's zero-fills; fiscal years without total assets or net
    # income are dropped (OpenAP also needs prcc_c, which Morningstar lacks). Quarterly figures follow m_QCompustat: usable from the
    # later of three months after the quarter's end month and the month first seen, for three months, dropped when first seen more than
    # six months after the quarter's end. Market value is Morningstar's market cap (0 as missing), price its raw price, SIC its code.
    # Formation follows SignalDoc.csv's portfolio period and start month (Ringo, Nov 10): the signal is ranked at the close of the
    # last session of each formation month among that session's constituents with a value, and the ranks are held until the next
    # formation for the stocks that stay constituents (OpenAP fills the assignment forward the same way).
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
        "at": "financial_statements.balance_sheet.total_assets.twelve_months",
        "che": "financial_statements.balance_sheet.cash_cash_equivalents_and_marketable_securities.twelve_months",
        "dltt": "financial_statements.balance_sheet.long_term_debt_and_capital_lease_obligation.twelve_months",
        "mib": "financial_statements.balance_sheet.minority_interest.twelve_months",
        "dc": "financial_statements.balance_sheet.convertible_loans_total.twelve_months",
        "ceq": "financial_statements.balance_sheet.common_stock_equity.twelve_months",
        "ni": "financial_statements.income_statement.net_income.twelve_months",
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
    for item, end_column in {'at': 'bs_end', 'che': 'bs_end', 'dltt': 'bs_end', 'mib': 'bs_end', 'dc': 'bs_end', 'ceq': 'bs_end', 'ni': 'is_end'}.items():
        years[item] = years[item].where(years[end_column] == years["fy_end"])
    for item in ['che', 'mib', 'dc']:  # OpenAP's zero-fills
        years[item] = years[item].fillna(0.0)
    years = years[years["at"].notna() & years["ni"].notna()]
    available = np.asarray(years["fy_end"].dt.year * 12 + years["fy_end"].dt.month + 6)
    in_use = years.loc[years.index.repeat(12)].copy()
    in_use["use_month"] = np.repeat(available, 12) + np.tile(np.arange(12), len(years))
    in_use = in_use[in_use["use_month"] >= in_use["month"]]
    in_use = in_use.sort_values("fy_end").drop_duplicates(["symbol", "use_month"], keep="last").set_index(["use_month", "symbol"])
    A = {item: panel(in_use, item) for item in ['at', 'che', 'dltt', 'mib', 'dc', 'ceq']}
    print(f"{len(years)} fiscal years")
    # The signal on the monthly panel (OpenAP's code)
    signal = ((A["at"] - A["che"]) - (A["at"] - A["dltt"] - A["mib"] - A["dc"] - A["ceq"])) / A["at"].shift(12)
    signal = signal.replace([np.inf, -np.inf], np.nan)
    # Formation: SignalDoc portfolio period 1 month, start month 6; sign -1
    month_of_year = (panel_months - 1) % 12 + 1
    formed = (-1 * signal)[np.isin(month_of_year, sorted({(6 - 1 + k * 1) % 12 + 1 for k in range(13)}))]
    formed.index = stamps[np.isin(month_of_year, sorted({(6 - 1 + k * 1) % 12 + 1 for k in range(13)}))]
    members = membership.reindex(formed.index, method="ffill").reindex(columns=formed.columns).fillna(False).astype(bool)
    formed = formed.where(members)
    counts = formed.notna().sum(axis=1)
    ranked = formed.rank(axis=1, pct=True) - 0.5
    values = ranked.reindex(membership.index, method="ffill").reindex(columns=membership.columns).where(membership)
    print(f"{int((counts > 0).sum())} formations with values, from {counts[counts > 0].index[0]:%Y-%m-%d}; constituents with a value per formation: median {counts[counts > 0].median():.0f}, min {counts[counts > 0].min()}; total time {time.time() - started:.0f} s")
    return values
