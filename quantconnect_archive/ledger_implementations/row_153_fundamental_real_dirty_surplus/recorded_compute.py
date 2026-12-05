# Archived reference snippet; not a standalone algorithm.
import gc
import time
from System import GC

def compute():
    # RDS, Landsman et al. (2011), OpenAP #34: real dirty surplus, as OpenAP's RDS.py: the change in ceq, minus dirty surplus (the
    # changes in msa and recta, each 0 if missing, + 0.65 x the change in min(pcupsu - paddml, 0)), minus (ni - dvp), plus dvc, minus the
    # fiscal-year-end price times the change in csho; changes over 12 months; missing when recta and msa are missing in both years.
    # Morningstar fields: recta = foreign_currency_translation_adjustments, msa = unrealized_gain_loss, csho = ordinary_shares_number,
    # dvp = preferred_stock_dividend_paid, dvc = common_stock_dividend_paid; dvp and dvc are blank for non-payers, so 0 there (Compustat
    # reports 0). No pension data in Morningstar: the pension term is 0, as OpenAP sets it when pcupsu or paddml is missing.
    # Morningstar's share counts are restated for later splits, so the fiscal-year-end price is QC's split-adjusted close on that date,
    # on the same basis.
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
        "bs_end": "financial_statements.balance_sheet.period_ending_date.twelve_months",
        "is_end": "financial_statements.income_statement.period_ending_date.twelve_months",
        "cf_end": "financial_statements.cash_flow_statement.period_ending_date.twelve_months",
        "ceq": "financial_statements.balance_sheet.common_stock_equity.twelve_months",
        "ni": "financial_statements.income_statement.net_income.twelve_months",
        "dvc": "financial_statements.cash_flow_statement.common_stock_dividend_paid.twelve_months",
        "dvp": "financial_statements.cash_flow_statement.preferred_stock_dividend_paid.twelve_months",
        "recta": "financial_statements.balance_sheet.foreign_currency_translation_adjustments.twelve_months",
        "msa": "financial_statements.balance_sheet.unrealized_gain_loss.twelve_months",
        "csho": "financial_statements.balance_sheet.ordinary_shares_number.twelve_months",
        "at": "financial_statements.balance_sheet.total_assets.twelve_months",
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
    for item, end_column in {'ceq': 'bs_end', 'ni': 'is_end', 'dvc': 'cf_end', 'dvp': 'cf_end', 'recta': 'bs_end', 'msa': 'bs_end', 'csho': 'bs_end', 'at': 'bs_end'}.items():
        years[item] = years[item].where(years[end_column] == years["fy_end"])
    for item in ['dvc', 'dvp']:  # Morningstar stores these outflows and expenses negative
        years[item] = years[item].abs()
    years = years[years["at"].notna() & years["ni"].notna()]
    available = np.asarray(years["fy_end"].dt.year * 12 + years["fy_end"].dt.month + 6)
    in_use = years.loc[years.index.repeat(12)].copy()
    in_use["use_month"] = np.repeat(available, 12) + np.tile(np.arange(12), len(years))
    in_use = in_use[in_use["use_month"] >= in_use["month"]]
    in_use = in_use.sort_values("fy_end").drop_duplicates(["symbol", "use_month"], keep="last").set_index(["use_month", "symbol"])
    A = {item: panel(in_use, item) for item in ['ceq', 'ni', 'dvc', 'dvp', 'recta', 'msa', 'csho', 'fy_end']}
    print(f"{len(years)} fiscal years")
    # The signal on the monthly panel (OpenAP's code)
    recta, msa = A["recta"].fillna(0), A["msa"].fillna(0)
    dirty = (msa - msa.shift(12)) + (recta - recta.shift(12))  # pension term 0
    split = qb.history(list(wanted), first - timedelta(days=550), research.end, Resolution.DAILY, fill_forward=False, data_normalization_mode=DataNormalizationMode.SPLIT_ADJUSTED)
    split_close = split["close"].copy()
    split_close.index = pd.MultiIndex.from_arrays([split.index.get_level_values("symbol"), (pd.DatetimeIndex(split.index.get_level_values("time")) - pd.Timedelta(nanoseconds=1)).normalize()])
    del split
    year_end_price = pd.DataFrame(np.nan, index=panel_months, columns=symbols)
    for symbol, closes in split_close.groupby(level=0):
        if symbol not in year_end_price.columns:
            continue
        closes = closes.droplevel(0).sort_index()
        closes = closes[~closes.index.duplicated(keep="last")].dropna()
        dates = pd.to_datetime(A["fy_end"][symbol])
        known = dates.notna().to_numpy()
        if known.any() and len(closes):
            year_end_price.loc[known, symbol] = closes.asof(pd.DatetimeIndex(dates[known])).to_numpy()
    dvp, dvc = A["dvp"].fillna(0), A["dvc"].fillna(0)
    rds = (A["ceq"] - A["ceq"].shift(12)) - dirty - (A["ni"] - dvp) + dvc - year_end_price * (A["csho"] - A["csho"].shift(12))
    missing = A["recta"].isna() & A["recta"].shift(12).isna() & A["msa"].isna() & A["msa"].shift(12).isna()
    signal = rds.mask(missing)
    print(f"RDS values for {int(signal.notna().sum().sum())} stock-months")
    signal = signal.replace([np.inf, -np.inf], np.nan)
    # Formation: SignalDoc portfolio period 12 months, start month 6; sign +1
    month_of_year = (panel_months - 1) % 12 + 1
    formed = (1 * signal)[np.isin(month_of_year, sorted({(6 - 1 + k * 12) % 12 + 1 for k in range(13)}))]
    formed.index = stamps[np.isin(month_of_year, sorted({(6 - 1 + k * 12) % 12 + 1 for k in range(13)}))]
    members = membership.reindex(formed.index, method="ffill").reindex(columns=formed.columns).astype(float).fillna(0) > 0
    formed = formed.where(members)
    counts = formed.notna().sum(axis=1)
    ranked = formed.rank(axis=1, pct=True) - 0.5
    values = ranked.reindex(membership.index, method="ffill").reindex(columns=membership.columns).where(membership)
    print(f"{int((counts > 0).sum())} formations with values, from {counts[counts > 0].index[0]:%Y-%m-%d}; constituents with a value per formation: median {counts[counts > 0].median():.0f}, min {counts[counts > 0].min()}; total time {time.time() - started:.0f} s")
    return values
