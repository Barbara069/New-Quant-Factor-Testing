# Archived reference snippet; not a standalone algorithm.
def compute():
    # Hirshleifer, Hou, Teoh & Zhang (2004), OpenSourceAP dNoa.py.
    # Annual preprocessing uses a 6-month fiscal-period embargo and 12-month carry.
    # Source-negative orientation is fixed before testing; monthly availability lag12.
    start = pd.Timestamp(research.start)
    end = pd.Timestamp(research.end)
    if start.tzinfo is not None:
        start = start.tz_convert("America/New_York").tz_localize(None)
    if end.tzinfo is not None:
        end = end.tz_convert("America/New_York").tz_localize(None)
    constituents = qb.universe_history(
        qb.add_universe(qb.universe.etf(research.spy)),
        start.to_pydatetime(), end.to_pydatetime(), flatten=True,
    )
    if constituents.empty:
        raise ValueError("No historical SPY constituent history")
    membership = constituents.assign(listed=True)["listed"].unstack("symbol", fill_value=False)
    # Membership is inclusion in the supplied listing; a missing weight is not an exit.
    _membership_missing_weight = constituents["weight"].isna()
    _membership_weight_any = constituents["weight"].notna().groupby(level="time").any()
    print({"membership_coverage": "listed members; original known-at stamps retained",
           "listed_rows": len(constituents),
           "missing_weight_listed_rows": int(_membership_missing_weight.sum()),
           "missing_weight_stamps": [str(t) for t in constituents.index.get_level_values("time")[_membership_missing_weight].unique()],
           "previous_all_empty_weight_stamps": [str(t) for t in _membership_weight_any.index[~_membership_weight_any]],
           "listing_all_empty_stamps": [str(t) for t in membership.index[~membership.any(axis=1)]]})
    del _membership_missing_weight, _membership_weight_any
    membership.index = pd.DatetimeIndex(membership.index)
    if membership.index.tz is not None:
        membership.index = membership.index.tz_convert("America/New_York").tz_localize(None)
    # Each row describes the preceding session but is known only at its supplied stamp.
    # V3: keep original next-midnight membership availability stamps.
    membership = membership[~membership.index.duplicated(keep="last")].sort_index()
    symbols = list(membership.columns)
    wanted = set(symbols)
    column = {symbol: i for i, symbol in enumerate(symbols)}
    # 31 calendar months cover source 6-month embargo, annual carry, and lag12.
    history_start = max(pd.Timestamp("1998-01-01"), (membership.index[0].to_period("M") - 31).start_time)
    spy_bars = qb.history(research.spy, history_start.to_pydatetime(), end.to_pydatetime(), Resolution.DAILY, fill_forward=False)
    if spy_bars.empty:
        raise ValueError("No SPY calendar history")
    bar_times = pd.DatetimeIndex(spy_bars.index.get_level_values("time"))
    if bar_times.tz is not None:
        bar_times = bar_times.tz_convert("America/New_York").tz_localize(None)
    # Same session-label convention as the unmodified template, without reading helpers.
    sessions = (bar_times - pd.Timedelta(nanoseconds=1)).normalize()
    month_sessions = pd.Series(sessions, index=sessions).groupby(sessions.to_period("M")).max()
    month_sessions = month_sessions[[((period + 1).start_time <= end) for period in month_sessions.index]]
    universe = qb.add_universe(lambda fundamentals: [f.symbol for f in fundamentals if f.symbol in wanted])
    annual_records = {symbol: {} for symbol in symbols}
    monthly_assets = {}
    monthly_operating = {}
    monthly_scores = {}
    monthly_known_at = {}
    def annual_number(field, optional_zero=False):
        # Period absence and NaN are source-missing. Required fields remain missing.
        # No missing-period proxy, retired-field substitute, or quarterly accessor.
        if not field.has_period_value("12M"):
            return 0.0 if optional_zero else np.nan
        raw = field.twelve_months
        if raw is None:
            return 0.0 if optional_zero else np.nan
        number = float(raw)
        if np.isnan(number):
            return 0.0 if optional_zero else np.nan
        # Infinity is invalid data, not a missing optional balance to zero-fill.
        return number if np.isfinite(number) else np.nan

    observed = 0
    rejected_metadata = 0
    summary_checks = []
    for period, last_session in month_sessions.items():
        cutoff = (period + 1).start_time
        last_stamp = None
        # One session's filtered fundamentals per month; don't materialize daily histories.
        snapshots = qb.universe_history(
            universe, pd.Timestamp(last_session).to_pydatetime(),
            min(pd.Timestamp(last_session) + timedelta(days=2), end).to_pydatetime(),
        )
        for (_, stamp), fundamentals in snapshots.items():
            known = pd.Timestamp(stamp)
            if known.tzinfo is not None:
                known = known.tz_convert("America/New_York").tz_localize(None)
            if known > cutoff:
                continue
            snapshot_known = known
            for f in fundamentals:
                if f.symbol not in wanted or not f.has_fundamental_data:
                    continue
                # V3 clock audit: measure this completed month's final session,
                # and never stamp a value before the underlying record's EndTime.
                known = snapshot_known
                fundamental_time = pd.Timestamp(f.time)
                fundamental_known = pd.Timestamp(f.end_time)
                if fundamental_time.tzinfo is not None:
                    fundamental_time = fundamental_time.tz_convert("America/New_York").tz_localize(None)
                if fundamental_known.tzinfo is not None:
                    fundamental_known = fundamental_known.tz_convert("America/New_York").tz_localize(None)
                if fundamental_time.normalize() != pd.Timestamp(last_session).normalize():
                    continue
                known = max(known, fundamental_known)
                if known > cutoff:
                    continue
                last_stamp = known if last_stamp is None else max(last_stamp, known)
                fs = f.financial_statements
                bs = fs.balance_sheet
                if not bs.total_assets.has_period_value("12M"):
                    continue
                annual_end = pd.Timestamp(bs.period_ending_date.twelve_months)
                annual_file = pd.Timestamp(bs.bs_file_date.twelve_months)
                statement_end = pd.Timestamp(fs.period_ending_date.twelve_months)
                statement_file = pd.Timestamp(fs.file_date.twelve_months)
                annual_type = str(fs.period_type.twelve_months).lower()
                annual_form = str(fs.form_type.twelve_months).upper().replace("-", "")
                valid_dates = (
                    annual_end.year > 1900 and annual_file.year > 1900
                    and statement_end.year > 1900 and statement_file.year > 1900
                    and annual_end == statement_end and annual_end <= annual_file <= known
                    and statement_end <= statement_file <= known
                )
                if not valid_dates or annual_type != "annual" or annual_form not in ("10K", "20F", "40F"):
                    rejected_metadata += 1
                    continue
                assets = annual_number(bs.total_assets)
                if not np.isfinite(assets) or assets <= 0:
                    continue
                cash = annual_number(bs.cash_cash_equivalents_and_federal_funds_sold)
                common_equity = annual_number(bs.common_stock_equity)
                # The primary source explicitly fills these four missing components with zero.
                long_debt = annual_number(bs.long_term_debt, optional_zero=True)
                current_debt = annual_number(bs.current_debt, optional_zero=True)
                minority = annual_number(bs.minority_interest, optional_zero=True)
                preferred = annual_number(bs.preferred_stock, optional_zero=True)
                # Algebraically identical to (A-cash)-(A-debt-minority-currentdebt-preferred-common).
                operating = long_debt + current_debt + minority + preferred + common_equity - cash
                # Cache only values already seen at this historical snapshot; never fetch later data.
                annual_records[f.symbol][annual_end] = (assets, operating, annual_file, known)
                observed += 1
        if last_stamp is None:
            continue
        asset_row = np.full(len(symbols), np.nan)
        operating_row = np.full(len(symbols), np.nan)
        for symbol in symbols:
            eligible = [
                report_end for report_end in annual_records[symbol]
                if 6 <= period.ordinal - report_end.to_period("M").ordinal <= 17
            ]
            if not eligible:
                continue
            report_end = max(eligible)
            asset_row[column[symbol]] = annual_records[symbol][report_end][0]
            operating_row[column[symbol]] = annual_records[symbol][report_end][1]
        monthly_assets[period] = asset_row
        monthly_operating[period] = operating_row
        monthly_known_at[period] = last_stamp
        prior = monthly_assets.get(period - 12)
        prior_operating = monthly_operating.get(period - 12)
        score = np.full(len(symbols), np.nan)
        if prior is not None and prior_operating is not None:
            valid = np.isfinite(operating_row) & np.isfinite(prior_operating) & np.isfinite(prior) & (prior > 0)
            score[valid] = -(operating_row[valid] - prior_operating[valid]) / prior[valid]
            if valid.any() and len(summary_checks) < 3:
                summary_checks.append({
                    "month": str(period), "known_at": str(last_stamp),
                    "prior_month": str(period - 12),
                    "prior_known_at": str(monthly_known_at[period - 12]),
                    "valid_targets": int(valid.sum()),
                    "prior_stamp_precedes_current": monthly_known_at[period - 12] < last_stamp,
                })
        monthly_scores[last_stamp] = score
    if not monthly_scores:
        raise ValueError("No complete monthly accounting snapshots")
    monthly = pd.DataFrame.from_dict(monthly_scores, orient="index", columns=symbols).sort_index()
    # Reindex whole rows so an explicitly missing fresh score is not silently carried per stock.
    values = monthly.reindex(membership.index, method="ffill")
    values = values.where(membership.reindex(index=values.index, columns=values.columns).fillna(False))
    if not values.notna().any().any():
        raise ValueError("No valid dNoa scores after annual metadata/lag/PIT membership checks")
    valid_dates = values.index[values.notna().any(axis=1)]
    print({
        "definition": "negative annual dNoa: delta(long debt + current debt + minority + preferred + common equity - cash/short investments)/lag assets, fiscal embargo6, calendar lag12",
        "monthly_snapshots": len(monthly_assets), "valid_annual_observations": observed,
        "rejected_annual_metadata": rejected_metadata, "targets": len(symbols),
        "first_valid": str(valid_dates[0]), "last_valid": str(valid_dates[-1]),
        "valid_factor_cells": int(values.notna().sum().sum()),
        "alignment_checks": summary_checks,
        "limitation": "PIT S&P500 adaptation; Morningstar as-reported annual fields; no costs/backtest",
    })
    return values
