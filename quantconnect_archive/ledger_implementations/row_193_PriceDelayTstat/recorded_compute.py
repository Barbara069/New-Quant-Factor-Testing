# Archived reference snippet; not a standalone algorithm.
def compute():
    # Hou & Moskowitz (2005); frozen OpenSourceAP CURRENT PYTHON daily annual specification.
    import gc
    from QuantConnect.DataSource import FamaFrench
    def ny_time(value):
        stamp = pd.Timestamp(value)
        return stamp.tz_convert("America/New_York").tz_localize(None) if stamp.tzinfo is not None else stamp
    def number(value):
        if value is None:
            return np.nan
        value = float(value)
        return value if np.isfinite(value) else np.nan
    start, end = ny_time(research.start), ny_time(research.end)
    constituents = qb.universe_history(
        qb.add_universe(qb.universe.etf(research.spy)),
        start.to_pydatetime(), end.to_pydatetime(), flatten=True,
    )
    if constituents.empty:
        raise ValueError("No historical SPY membership")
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
    member_times = pd.DatetimeIndex(membership.index)
    if member_times.tz is not None:
        member_times = member_times.tz_convert("America/New_York").tz_localize(None)
    # V3: the supplied membership timestamp is when the preceding session is known.
    membership.index = member_times
    membership = membership[~membership.index.duplicated(keep="last")].sort_index()
    del constituents
    symbols = list(membership.columns)
    # Fixed documented provider-history boundary. No future-dependent last-valid-date filter.
    history_start = pd.Timestamp("1998-01-01")
    ff_symbol = qb.add_data(FamaFrench, "FF", Resolution.DAILY).symbol
    ff_records = []
    for point in qb.history[FamaFrench](
        ff_symbol, history_start.to_pydatetime(), end.to_pydatetime(),
        Resolution.DAILY, fill_forward=False,
    ):
        if point.is_fill_forward:
            continue
        observed = ny_time(point.time).normalize()
        known = ny_time(point.end_time)
        # Official inspector: EndTime is observation date + one calendar day, Eastern.
        # Fail explicitly on a contract mismatch instead of guessing a timestamp shift.
        if known != observed + pd.Timedelta(days=1):
            raise ValueError("FamaFrench Time/EndTime differs from documented daily observation/next-day availability")
        if observed < history_start or known > end:
            continue
        ff_records.append((observed, known, number(point.market_excess_return),
                           number(point.risk_free_rate), bool(point.is_estimate)))
    if not ff_records:
        raise ValueError("No documented FamaFrench object history")
    ff = pd.DataFrame(ff_records, columns=["observed", "known", "market", "rf", "estimate"]).set_index("observed").sort_index()
    if ff.index.has_duplicates:
        raise ValueError("Duplicate FamaFrench observation dates require a provenance review")
    del ff_records
    # Returns are decimals; RF is the daily factor-file return, not an annual Treasury yield.
    spy_bars = qb.history(research.spy, history_start.to_pydatetime(), end.to_pydatetime(), Resolution.DAILY, fill_forward=False)
    if spy_bars.empty:
        raise ValueError("No SPY session calendar")
    spy_times = pd.DatetimeIndex(spy_bars.index.get_level_values("time"))
    if spy_times.tz is not None:
        spy_times = spy_times.tz_convert("America/New_York").tz_localize(None)
    sessions = pd.DatetimeIndex((spy_times - pd.Timedelta(nanoseconds=1)).normalize()).unique().sort_values()
    del spy_bars
    # Source market lags are made on the full sorted FF file BEFORE the stock join.
    for lag in range(1, 5):
        ff[f"lag{lag}"] = ff["market"].shift(lag)
        ff[f"lag{lag}_known"] = ff["known"].shift(lag)
    feature_names = ["market", "lag1", "lag2", "lag3", "lag4"]
    julys = pd.DatetimeIndex([pd.Timestamp(year, 7, 1) for year in range(1998, end.year + 1)
                             if pd.Timestamp(year, 7, 1) <= end])
    if len(julys) == 0:
        raise ValueError("No completed July formation")
    annual_parts = []
    passed_source_count = 0
    complete_below26 = 0
    singular_or_undefined = 0
    fitted_groups = 0
    for first in range(0, len(symbols), 250):
        chunk_symbols = symbols[first:first + 250]
        scores = pd.DataFrame(np.nan, index=julys, columns=chunk_symbols)
        bars = qb.history(
            chunk_symbols, history_start.to_pydatetime(), end.to_pydatetime(), Resolution.DAILY,
            data_normalization_mode=DataNormalizationMode.ADJUSTED, fill_forward=False,
        )
        if bars.empty:
            annual_parts.append(scores)
            continue
        closes = bars["close"].unstack("symbol").astype(float)
        times = pd.DatetimeIndex(closes.index)
        if times.tz is not None:
            times = times.tz_convert("America/New_York").tz_localize(None)
        closes.index = (times - pd.Timedelta(nanoseconds=1)).normalize()
        closes = closes[~closes.index.duplicated(keep="last")].sort_index().reindex(index=sessions, columns=chunk_symbols)
        observed_stock = closes.notna()
        closes = closes.where(np.isfinite(closes) & (closes > 0))
        daily_returns = (closes / closes.shift(1) - 1).replace([np.inf, -np.inf], np.nan)
        del bars, closes
        for symbol in chunk_symbols:
            observed_dates = observed_stock.index[observed_stock[symbol]]
            frame = ff.loc[ff.index.intersection(observed_dates)].copy()
            frame["stock_excess"] = daily_returns[symbol].reindex(frame.index) - frame["rf"]
            for available in julys:
                window_start = pd.Timestamp(available.year - 1, 7, 1)
                group = frame.loc[(frame.index >= window_start) & (frame.index < available) & (frame["known"] <= available)].copy()
                if group.empty or group.index[-1].month != 6:
                    continue
                # Exact CURRENT-PYTHON precheck: counts are individual, not >=26 complete OLS cases.
                y_all = group["stock_excess"].to_numpy(dtype=float)
                m_all = group["market"].to_numpy(dtype=float)
                if (len(group) < 26 or np.isfinite(y_all).sum() < 26 or np.isfinite(m_all).sum() < 26
                        or not np.isfinite(np.nanvar(y_all, ddof=1)) or np.nanvar(y_all, ddof=1) <= 0
                        or not np.isfinite(np.nanvar(m_all, ddof=1)) or np.nanvar(m_all, ddof=1) <= 0):
                    continue
                passed_source_count += 1
                # Actual availability gates for EACH lag. Initial unknown lags stay missing, not zero.
                for lag in range(1, 5):
                    group.loc[group[f"lag{lag}_known"] > available, f"lag{lag}"] = np.nan
                raw_x = group[feature_names].to_numpy(dtype=float)
                complete = np.isfinite(y_all) & np.isfinite(raw_x).all(axis=1)
                y = y_all[complete]
                x = np.column_stack([np.ones(int(complete.sum())), raw_x[complete]])
                n, k = x.shape
                if n < 26:
                    complete_below26 += 1
                # Necessary regression/statistic degrees-of-freedom guard, not a 26-complete-case rewrite.
                if n <= k:
                    singular_or_undefined += 1
                    continue
                try:
                    u, singular_values, vt = np.linalg.svd(x, full_matrices=False)
                except np.linalg.LinAlgError:
                    singular_or_undefined += 1
                    continue
                tolerance = np.finfo(float).eps * max(x.shape) * singular_values[0]
                if not np.isfinite(singular_values).all() or (singular_values > tolerance).sum() != k:
                    singular_or_undefined += 1
                    continue
                coefficients = vt.T @ ((u.T @ y) / singular_values)
                residual = y - x @ coefficients
                sse = float(residual @ residual)
                centered = y - y.mean()
                sst = float(centered @ centered)
                if not np.isfinite(coefficients).all() or not np.isfinite(sse) or sst <= 0:
                    singular_or_undefined += 1
                    continue
                r_squared = 1 - sse / sst
                if not np.isfinite(r_squared):
                    singular_or_undefined += 1
                    continue
                # Conventional homoskedastic OLS t statistics, residual df=n-6; source current denominator uses t0.
                sigma_squared = sse / (n - k)
                covariance_diagonal = ((vt.T ** 2) @ (1.0 / singular_values ** 2)) * sigma_squared
                if not np.isfinite(covariance_diagonal).all() or (covariance_diagonal <= 0).any():
                    singular_or_undefined += 1
                    continue
                t = coefficients[1:] / np.sqrt(covariance_diagonal[1:])
                if not np.isfinite(t).all():
                    singular_or_undefined += 1
                    continue
                numerator = float(np.dot(np.arange(1.0, 5.0), t[1:]))
                denominator = float(t.sum())
                fitted_groups += 1
                if np.isfinite(numerator) and np.isfinite(denominator) and denominator != 0:
                    value = numerator / denominator
                    if np.isfinite(value):
                        scores.loc[available, symbol] = value
        annual_parts.append(scores)
        del daily_returns, observed_stock, frame
        gc.collect()
    annual_scores = pd.concat(annual_parts, axis=1).reindex(index=julys, columns=symbols)
    # Current source forward-fills missing annual/monthly scores within each stock.
    # Causally carry to current end rather than select a last sample date using future valid formations.
    annual_scores = annual_scores.ffill()
    values = annual_scores.reindex(membership.index, method="ffill").where(membership)
    if not values.notna().any().any():
        raise ValueError("No valid price-delay scores after source prechecks/OLS/PIT membership")
    print({"definition": 'PriceDelayTstat', "source": "current Python daily four-market-lag specification; no trimming",
           "ff_units": "decimals", "ff_clock": "Time=observation; actual EndTime<=July formation for every used input",
           "source_count_passes": passed_source_count, "complete_OLS_cases_below26": complete_below26,
           "singular_or_undefined": singular_or_undefined, "fitted_groups": fitted_groups,
           "ff_estimate_rows": int(ff["estimate"].sum()), "ff_total_rows": len(ff),
           "valid_factor_cells": int(values.notna().sum().sum()),
           "limitation": "Historical SPY subset; QC/French-provider and adjusted-close-return adaptation; data starts1998; positive sign timing may be nearly always long"})
    return values
