# Archived reference snippet; not a standalone algorithm.
def compute():
    import gc
    start, end = pd.Timestamp(research.start), pd.Timestamp(research.end)
    if start.tzinfo is not None:
        start = start.tz_convert("America/New_York").tz_localize(None)
    if end.tzinfo is not None:
        end = end.tz_convert("America/New_York").tz_localize(None)
    constituents = qb.universe_history(
        qb.add_universe(qb.universe.etf(research.spy)),
        start.to_pydatetime(), end.to_pydatetime(), flatten=True
    )
    if constituents.empty:
        raise ValueError("No historical SPY membership")
    membership = constituents["weight"].unstack("symbol").notna()
    membership.index = pd.DatetimeIndex(membership.index)
    if membership.index.tz is not None:
        membership.index = membership.index.tz_convert("America/New_York").tz_localize(None)
    membership.index = membership.index - timedelta(days=1)
    membership = membership[~membership.index.duplicated(keep="last")].sort_index()
    del constituents
    symbols = list(membership.columns)
    wanted = set(symbols)
    history_start = max(pd.Timestamp("1998-01-01"), (membership.index[0].to_period("M") - 31).start_time)
    spy_bars = qb.history(research.spy, history_start.to_pydatetime(), end.to_pydatetime(), Resolution.DAILY)
    if spy_bars.empty:
        raise ValueError("No SPY calendar history")
    times = pd.DatetimeIndex(spy_bars.index.get_level_values("time"))
    if times.tz is not None:
        times = times.tz_convert("America/New_York").tz_localize(None)
    sessions = (times - pd.Timedelta(nanoseconds=1)).normalize()
    last_sessions = pd.Series(sessions, index=sessions.to_period("M")).groupby(level=0).max()
    last_sessions = last_sessions[[((month + 1).start_time <= end) for month in last_sessions.index]]
    del spy_bars
    universe = qb.add_universe(lambda fundamentals: [f.symbol for f in fundamentals if f.symbol in wanted])
    annual_reports = {symbol: {} for symbol in symbols}
    monthly_assets = {}
    monthly_equity = {}
    monthly_tax = {}
    outputs = {}
    annual_count, quarterly_count, rejected_metadata = 0, 0, 0
    def number(field, period):
        if not field.has_period_value(period):
            return np.nan
        value = field.twelve_months if period == "12M" else field.three_months
        value = float(value) if value is not None else np.nan
        return value if np.isfinite(value) else np.nan
    def local_stamp(value):
        stamp = pd.Timestamp(value)
        return stamp.tz_convert("America/New_York").tz_localize(None) if stamp.tzinfo is not None else stamp
    quarterly_reports = {symbol: {} for symbol in symbols}
    for month, last_session in last_sessions.items():
        cutoff = (month + 1).start_time
        snapshots = qb.universe_history(
            universe, pd.Timestamp(last_session).to_pydatetime(),
            (pd.Timestamp(last_session) + timedelta(days=1)).to_pydatetime()
        )
        for (_, stamp), fundamentals in snapshots.items():
            known = local_stamp(stamp)
            if known > cutoff:
                continue
            for f in fundamentals:
                if f.symbol not in wanted or not f.has_fundamental_data:
                    continue
                fs, bs = f.financial_statements, f.financial_statements.balance_sheet
                annual_end = local_stamp(bs.period_ending_date.twelve_months)
                annual_file = local_stamp(bs.bs_file_date.twelve_months)
                statement_end = local_stamp(fs.period_ending_date.twelve_months)
                statement_file = local_stamp(fs.file_date.twelve_months)
                annual_form = str(fs.form_type.twelve_months).upper().replace("-", "")
                annual_type = str(fs.period_type.twelve_months).lower()
                valid_annual = (
                    annual_end.year > 1900 and annual_file.year > 1900
                    and statement_end == annual_end and statement_file.year > 1900
                    and annual_end <= annual_file <= known
                    and annual_end <= statement_file <= known
                    and annual_form in ("10K", "20F", "40F") and annual_type == "annual"
                )
                if valid_annual and annual_end not in annual_reports[f.symbol]:
                    annual_reports[f.symbol][annual_end] = (
                        number(bs.total_assets, "12M"), number(bs.common_stock_equity, "12M"), known
                    )
                    annual_count += 1
                elif not valid_annual:
                    rejected_metadata += 1
                income = fs.income_statement
                quarter_end = local_stamp(income.period_ending_date.three_months)
                quarter_file = local_stamp(income.is_file_date.three_months)
                tax = number(income.tax_provision, "3M")
                valid_quarter = (
                    quarter_end.year > 1900 and quarter_file.year > 1900
                    and quarter_end <= quarter_file <= known and np.isfinite(tax)
                    and 0 <= quarter_file.to_period("M").ordinal - quarter_end.to_period("M").ordinal <= 6
                )
                if valid_quarter and quarter_end not in quarterly_reports[f.symbol]:
                    first_available = max(quarter_end.to_period("M") + 3, quarter_file.to_period("M"))
                    quarterly_reports[f.symbol][quarter_end] = (tax, first_available, known)
                    quarterly_count += 1
        assets, equity = pd.Series(np.nan, index=symbols), pd.Series(np.nan, index=symbols)
        for symbol in symbols:
            candidates = [
                period for period in annual_reports[symbol]
                if 6 <= month.ordinal - period.to_period("M").ordinal <= 17
            ]
            if candidates:
                record = annual_reports[symbol][max(candidates)]
                assets.loc[symbol], equity.loc[symbol] = record[0], record[1]
        monthly_assets[month], monthly_equity[month] = assets, equity
        taxes = pd.Series(np.nan, index=symbols)
        for symbol in symbols:
            candidates = [
                period for period, record in quarterly_reports[symbol].items()
                if 0 <= month.ordinal - record[1].ordinal <= 2
            ]
            if candidates:
                taxes.loc[symbol] = quarterly_reports[symbol][max(candidates)][0]
        monthly_tax[month] = taxes
        if month.month not in (3, 6, 9, 12):
            del snapshots
            gc.collect()
            continue
        prior_tax = monthly_tax.get(month - 12, pd.Series(np.nan, index=symbols))
        prior_assets = monthly_assets.get(month - 12, pd.Series(np.nan, index=symbols))
        signal = ((taxes - prior_tax) / prior_assets.where(prior_assets > 0)).replace([np.inf, -np.inf], np.nan)
        past_members = membership.loc[:pd.Timestamp(last_session)]
        if past_members.empty:
            continue
        signal = signal.where(past_members.iloc[-1].reindex(symbols).fillna(False))
        valid_signal = signal.dropna()
        group = pd.Series(np.nan, index=symbols)
        if not valid_signal.empty:
            lower, upper = valid_signal.quantile([0.1, 0.9]).to_numpy()
            # Source portfolio function removes degenerate extreme breakpoints.
            if upper > lower:
                group.loc[valid_signal.index] = 0.0
                group.loc[valid_signal.index[valid_signal <= lower]] = -1.0
                group.loc[valid_signal.index[valid_signal >= upper]] = 1.0
        outputs[cutoff] = group.to_numpy(dtype=float)
        del snapshots
        gc.collect()
    if not outputs:
        raise ValueError("No completed formation snapshots")
    formed = pd.DataFrame.from_dict(outputs, orient="index", columns=symbols).sort_index()
    values = formed.reindex(membership.index, method="ffill").where(membership)
    valid = values.notna().any(axis=1)
    if not valid.any():
        raise ValueError("No valid factor classifications")
    print({
        "catalog": 3, "definition": "ChTax positive calendar lag12 quarterly tax change / lag12 annual assets; quarter formations Mar Jun Sep Dec; source deciles",
        "formation_count": len(formed), "annual_first_seen": annual_count,
        "quarterly_first_seen": quarterly_count, "rejected_metadata": rejected_metadata,
        "targets_with_values": int(values.notna().any().sum()),
        "first_valid": str(values.index[valid][0]), "last_valid": str(values.index[valid][-1]),
        "valid_factor_cells": int(values.notna().sum().sum()),
        "limitation": "PIT SPY formula/portfolio adaptation, not original CRSP sample; IC tests fixed source portfolio classification"
    })
    return values
