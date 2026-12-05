# Archived reference snippet; not a standalone algorithm.
import gc
import time
from System import GC

def compute():
    # AbnormalAccruals, Xie (2001), OpenAP #15: the residual of the modified Jones model, as OpenAP's
    # ZZ2_AbnormalAccruals_AbnormalAccrualsPercent.py: accruals (ib - oancf) / lagged at regressed on 1 / lagged at, the change in sale /
    # lagged at and ppegt / lagged at, with an intercept, by 2-digit SIC with 6 or more firms, each variable trimmed at 0.1/99.9%.
    # OpenAP runs the regressions over all firms of a fiscal year, which uses filings made after the formation date; here they run at
    # each June formation over that month's SPY constituents, on the fiscal years in use then (lagged values from the year before).
    # ib = Morningstar net income - discontinued operations; Morningstar has no fopt, so OpenAP's fallback when oancf is missing is not
    # used; SIC from Morningstar's snapshot (OpenAP: Compustat sic).
    # Common construction (batches 9-10): SPY's constituents from the ETF-constituents listing (stamps kept; members from the listing, as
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
    first = pd.Timestamp(2007, 6, 1)
    spy = qb.history(research.spy, first - timedelta(days=40), research.end, Resolution.DAILY, fill_forward=False)
    sessions = pd.DatetimeIndex(sorted(set((pd.DatetimeIndex(spy.index.get_level_values("time")) - pd.Timedelta(nanoseconds=1)).normalize())))
    months = np.asarray(sessions.year * 12 + sessions.month)
    is_month_end = np.r_[months[1:] != months[:-1], False] & (sessions >= first)
    panel_months, stamps = months[is_month_end], sessions[is_month_end] + pd.Timedelta(days=1)
    fields = {
        "fy_end": "financial_statements.period_ending_date.twelve_months",
        "is_end": "financial_statements.income_statement.period_ending_date.twelve_months",
        "cf_end": "financial_statements.cash_flow_statement.period_ending_date.twelve_months",
        "bs_end": "financial_statements.balance_sheet.period_ending_date.twelve_months",
        "ni": "financial_statements.income_statement.net_income.twelve_months",
        "disc": "financial_statements.income_statement.net_income_discontinuous_operations.twelve_months",
        "oancf": "financial_statements.cash_flow_statement.operating_cash_flow.twelve_months",
        "sale": "financial_statements.income_statement.total_revenue.twelve_months",
        "ppegt": "financial_statements.balance_sheet.gross_ppe.twelve_months",
        "at": "financial_statements.balance_sheet.total_assets.twelve_months",
        "sic": "asset_classification.sic",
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
    for item, end_column in {'ni': 'is_end', 'disc': 'is_end', 'oancf': 'cf_end', 'sale': 'is_end', 'ppegt': 'bs_end', 'at': 'bs_end'}.items():
        years[item] = years[item].where(years[end_column] == years["fy_end"])
    years["ib"] = years["ni"] - years["disc"].fillna(0)
    years = years[years["at"].notna() & years["ni"].notna()]
    available = np.asarray(years["fy_end"].dt.year * 12 + years["fy_end"].dt.month + 6)
    in_use = years.loc[years.index.repeat(12)].copy()
    in_use["use_month"] = np.repeat(available, 12) + np.tile(np.arange(12), len(years))
    in_use = in_use[in_use["use_month"] >= in_use["month"]]
    in_use = in_use.sort_values("fy_end").drop_duplicates(["symbol", "use_month"], keep="last").set_index(["use_month", "symbol"])
    A = {item: panel(in_use, item) for item in ['ib', 'oancf', 'sale', 'ppegt', 'at']}
    print(f"{len(years)} fiscal years")
    latest = records.drop_duplicates(["month", "symbol"], keep="last").set_index(["month", "symbol"])
    S = {item: panel(latest, item) for item in ['sic']}
    # The signal on the monthly panel (OpenAP's code)
    current = pd.DataFrame(membership.reindex(stamps, method="ffill").reindex(columns=symbols).astype(float).fillna(0).to_numpy() > 0, index=panel_months, columns=symbols)  # that month's constituents
    lag_at = A["at"].shift(12)
    lag_at = lag_at.where(lag_at != 0)
    parts = {"y": (A["ib"] - A["oancf"]) / lag_at, "a": 1 / lag_at, "d": (A["sale"] - A["sale"].shift(12)) / lag_at, "p": A["ppegt"] / lag_at}
    sic2 = S["sic"] // 100
    signal = pd.DataFrame(np.nan, index=panel_months, columns=symbols)
    groups_run = 0
    for i, month in enumerate(panel_months):
        if (month - 1) % 12 + 1 != 6:
            continue
        frame = pd.DataFrame({k: v.iloc[i] for k, v in parts.items()}).replace([np.inf, -np.inf], np.nan)
        frame["sic2"] = sic2.iloc[i]
        frame = frame[current.iloc[i].to_numpy()]
        for column in ["y", "a", "d", "p"]:
            known = frame[column].dropna()
            if len(known):
                low, high = np.percentile(known, [0.1, 99.9])
                frame.loc[(frame[column] < low) | (frame[column] > high), column] = np.nan
        for _, group in frame.dropna(subset=["sic2"]).groupby("sic2"):
            if group["y"].notna().sum() < 6:
                continue
            complete = group[["y", "a", "d", "p"]].dropna()
            if len(complete) < 4:
                continue
            X = np.column_stack([np.ones(len(complete)), complete[["a", "d", "p"]].to_numpy()])
            coef = np.linalg.lstsq(X, complete["y"].to_numpy(), rcond=None)[0]
            signal.loc[month, complete.index] = complete["y"].to_numpy() - X @ coef
            groups_run += 1
    print(f"{groups_run} industry-year regressions")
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
