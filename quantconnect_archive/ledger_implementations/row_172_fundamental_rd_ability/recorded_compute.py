# Archived reference snippet; not a standalone algorithm.
import gc
import time
from System import GC

def compute():
    # RDAbility, Cohen, Diether and Malloy (2013), OpenAP #113: the mean over lags n = 1..5 of the slope from regressing log(sale /
    # previous sale) on log(1 + xrd/sale) lagged n fiscal years, over the last 8 fiscal years (at least 6 pairs; missing when fewer than
    # half of the lagged R&D values are positive), kept for the top tercile of xrd/sale (xrd > 0) among the firms whose fiscal year
    # becomes available that month, as OpenAP's RDAbility.py, then used for 12 months. Fiscal years from Morningstar snapshots, first seen,
    # from 1998-06 (OpenAP: Compustat from 1950); terciles over that month's SPY constituents (OpenAP: all Compustat firms). SignalDoc
    # filter abs(prc) > 5 on Morningstar's snapshot price.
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
    first = pd.Timestamp(1998, 6, 1)
    spy = qb.history(research.spy, first - timedelta(days=40), research.end, Resolution.DAILY, fill_forward=False)
    sessions = pd.DatetimeIndex(sorted(set((pd.DatetimeIndex(spy.index.get_level_values("time")) - pd.Timedelta(nanoseconds=1)).normalize())))
    months = np.asarray(sessions.year * 12 + sessions.month)
    is_month_end = np.r_[months[1:] != months[:-1], False] & (sessions >= first)
    panel_months, stamps = months[is_month_end], sessions[is_month_end] + pd.Timedelta(days=1)
    fields = {
        "fy_end": "financial_statements.period_ending_date.twelve_months",
        "is_end": "financial_statements.income_statement.period_ending_date.twelve_months",
        "bs_end": "financial_statements.balance_sheet.period_ending_date.twelve_months",
        "xrd": "financial_statements.income_statement.research_and_development.twelve_months",
        "sale": "financial_statements.income_statement.total_revenue.twelve_months",
        "at": "financial_statements.balance_sheet.total_assets.twelve_months",
        "ni": "financial_statements.income_statement.net_income.twelve_months",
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
    for item, end_column in {'xrd': 'is_end', 'sale': 'is_end', 'at': 'bs_end', 'ni': 'is_end'}.items():
        years[item] = years[item].where(years[end_column] == years["fy_end"])
    for item in ['xrd']:  # Morningstar stores these outflows and expenses negative
        years[item] = years[item].abs()
    years = years[years["at"].notna() & years["ni"].notna()]
    available = np.asarray(years["fy_end"].dt.year * 12 + years["fy_end"].dt.month + 6)
    in_use = years.loc[years.index.repeat(12)].copy()
    in_use["use_month"] = np.repeat(available, 12) + np.tile(np.arange(12), len(years))
    in_use = in_use[in_use["use_month"] >= in_use["month"]]
    in_use = in_use.sort_values("fy_end").drop_duplicates(["symbol", "use_month"], keep="last").set_index(["use_month", "symbol"])
    A = {item: panel(in_use, item) for item in ['xrd', 'sale']}
    print(f"{len(years)} fiscal years")
    latest = records.drop_duplicates(["month", "symbol"], keep="last").set_index(["month", "symbol"])
    S = {item: panel(latest, item) for item in ['price']}
    # The signal on the monthly panel (OpenAP's code)
    current = pd.DataFrame(membership.reindex(stamps, method="ffill").reindex(columns=symbols).astype(float).fillna(0).to_numpy() > 0, index=panel_months, columns=symbols)  # that month's constituents
    fy = years[["symbol", "fy_end", "month", "xrd", "sale"]].copy()
    fy["key"] = fy["symbol"].astype(str)
    fy = fy.sort_values(["key", "fy_end"]).reset_index(drop=True)
    fy["xrd"] = fy["xrd"].mask(fy["xrd"] < 0)
    fy["sale"] = fy["sale"].mask(fy["sale"] < 0)
    by_firm = fy.groupby("key")
    previous_sale = by_firm["sale"].shift(1)
    fy["Y"] = np.log(fy["sale"] / previous_sale).where((previous_sale > 0) & (fy["sale"] > 0))
    fy["X"] = np.log1p(fy["xrd"] / fy["sale"]).where(fy["sale"] > 0)
    def rolling(series, window, minimum, how):
        return getattr(series.groupby(fy["key"]).rolling(window, min_periods=minimum), how)().reset_index(level=0, drop=True).sort_index()
    gammas = []
    for n in range(1, 6):
        lagged = fy.groupby("key")["X"].shift(n)
        valid = fy["Y"].notna() & lagged.notna()
        y0, x0 = fy["Y"].where(valid).fillna(0), lagged.where(valid).fillna(0)
        count = rolling(valid.astype(float), 8, 1, "sum")
        sx, sy = rolling(x0, 8, 1, "sum"), rolling(y0, 8, 1, "sum")
        sxx, sxy = rolling(x0 ** 2, 8, 1, "sum"), rolling(x0 * y0, 8, 1, "sum")
        slope = ((sxy - sx * sy / count) / (sxx - sx ** 2 / count)).where(count >= 6)
        positive_share = rolling((lagged > 0).astype(float), 8, 6, "mean")
        gammas.append(slope.mask(positive_share < 0.5))
    fy["ability"] = pd.concat(gammas, axis=1).replace([np.inf, -np.inf], np.nan).mean(axis=1)
    fy["intensity"] = (fy["xrd"] / fy["sale"]).where((fy["sale"] > 0) & (fy["xrd"] > 0))
    fy_month = np.asarray(fy["fy_end"].dt.year * 12 + fy["fy_end"].dt.month)
    fy["available"] = np.maximum(fy_month + 6, np.asarray(fy["month"]))  # first month the fiscal year is known
    fy["last"] = fy_month + 6 + 11
    member = current.stack(dropna=False)
    fy["member"] = member.reindex(pd.MultiIndex.from_arrays([fy["available"], fy["symbol"]])).fillna(False).to_numpy().astype(bool)
    pool = fy[fy["member"] & fy["intensity"].notna()]
    tercile = pool.groupby("available")["intensity"].transform(lambda x: pd.qcut(x, 3, labels=False, duplicates="drop") + 1 if len(x) >= 3 else x * np.nan)
    fy["top"] = False
    fy.loc[pool.index, "top"] = (tercile == 3).to_numpy()
    fy["value"] = fy["ability"].where(fy["top"])
    in_force = fy[fy["available"] <= fy["last"]]
    used = in_force.loc[in_force.index.repeat(12)].copy()
    used["use_month"] = np.repeat(np.asarray(in_force["last"]) - 11, 12) + np.tile(np.arange(12), len(in_force))
    used = used[used["use_month"] >= used["available"]]
    used = used.sort_values("fy_end").drop_duplicates(["key", "use_month"], keep="last")
    value = used.set_index(["use_month", "symbol"])["value"]
    signal = value.unstack("symbol").reindex(index=panel_months, columns=symbols)
    signal = signal.where(S["price"] > 5)  # SignalDoc filter abs(prc) > 5
    print(f"{int(fy['ability'].notna().sum())} fiscal years with an ability estimate, {int(fy['value'].notna().sum())} in the top R&D tercile")
    signal = signal.replace([np.inf, -np.inf], np.nan)
    # Formation: SignalDoc portfolio period 1 month, start month 6; sign +1
    month_of_year = (panel_months - 1) % 12 + 1
    formed = (1 * signal)[np.isin(month_of_year, sorted({(6 - 1 + k * 1) % 12 + 1 for k in range(13)}))]
    formed.index = stamps[np.isin(month_of_year, sorted({(6 - 1 + k * 1) % 12 + 1 for k in range(13)}))]
    members = membership.reindex(formed.index, method="ffill").reindex(columns=formed.columns).astype(float).fillna(0) > 0
    formed = formed.where(members)
    counts = formed.notna().sum(axis=1)
    ranked = formed.rank(axis=1, pct=True) - 0.5
    values = ranked.reindex(membership.index, method="ffill").reindex(columns=membership.columns).where(membership)
    print(f"{int((counts > 0).sum())} formations with values, from {counts[counts > 0].index[0]:%Y-%m-%d}; constituents with a value per formation: median {counts[counts > 0].median():.0f}, min {counts[counts > 0].min()}; total time {time.time() - started:.0f} s")
    return values
