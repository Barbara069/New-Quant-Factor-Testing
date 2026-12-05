# Archived reference snippet; not a standalone algorithm.
def compute():
    # Frazzini & Pedersen (2014), literal archived current Python; predeclared 1260/min500 version.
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
    completed_months = pd.period_range(history_start.to_period("M"), end.to_period("M"), freq="M")
    completed_months = completed_months[[((month + 1).start_time <= end) for month in completed_months]]
    if len(completed_months) == 0:
        raise ValueError("No completed monthly BetaFP formation")
    monthly_parts = []
    for first in range(0, len(symbols), 250):
        chunk_symbols = symbols[first:first + 250]
        monthly = pd.DataFrame(np.nan, index=completed_months, columns=chunk_symbols)
        bars = qb.history(
            chunk_symbols, history_start.to_pydatetime(), end.to_pydatetime(), Resolution.DAILY,
            data_normalization_mode=DataNormalizationMode.ADJUSTED, fill_forward=False,
        )
        if bars.empty:
            monthly_parts.append(monthly)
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
            if frame.empty:
                continue
            raw_stock_return = daily_returns[symbol].reindex(frame.index)
            # LITERAL current Python: sibling with_columns(ret=ret-rf, LogRet=log1p(ret))
            # evaluates LogRet from the OLD raw stock ret, not the sibling overwritten excess-return column.
            log_stock = np.log1p(raw_stock_return.where(raw_stock_return > -1)).replace([np.inf, -np.inf], np.nan)
            log_market = np.log1p(frame["market"].where(frame["market"] > -1)).replace([np.inf, -np.inf], np.nan)
            # Source 252-observation volatility windows; min120 valid observations, sample SD.
            stock_sd = log_stock.rolling(252, min_periods=120).std(ddof=1)
            market_sd = log_market.rolling(252, min_periods=120).std(ddof=1)
            # Shifts are by joined STOCK/FF observations, not calendar days or a global market shift.
            stock_3 = log_stock + log_stock.shift(1) + log_stock.shift(2)
            market_3 = log_market + log_market.shift(1) + log_market.shift(2)
            # EXACT source moment covariance divided by sample SDs (not pandas corr or sample covariance).
            # Means/SDs retain separate source min500 finite counts, without post-result pairwise rewriting.
            product_mean = (stock_3 * market_3).rolling(1260, min_periods=500).mean()
            stock_mean = stock_3.rolling(1260, min_periods=500).mean()
            market_mean = market_3.rolling(1260, min_periods=500).mean()
            stock_3_sd = stock_3.rolling(1260, min_periods=500).std(ddof=1)
            market_3_sd = market_3.rolling(1260, min_periods=500).std(ddof=1)
            rho_like = (product_mean - stock_mean * market_mean) / (stock_3_sd * market_3_sd).where((stock_3_sd > 0) & (market_3_sd > 0))
            # sqrt(abs(rho_like**2)) equals abs(rho_like). Preserve raw positive beta; no sign flip/shrinkage/cap.
            daily_beta = (rho_like.abs() * stock_sd / market_sd.where(market_sd > 0)).replace([np.inf, -np.inf], np.nan)
            # Actual known-at audit for every same-month input row. Earlier rows end sooner by verified clock.
            cutoffs = (frame.index.to_period("M") + 1).start_time
            if (frame["known"].to_numpy() > cutoffs.to_numpy()).any():
                raise ValueError("An FF observation was unavailable at its next-month formation")
            last_finite = daily_beta.groupby(daily_beta.index.to_period("M")).last()
            monthly.loc[:, symbol] = last_finite.reindex(completed_months)
        monthly_parts.append(monthly)
        del daily_returns, observed_stock
        gc.collect()
    monthly_values = pd.concat(monthly_parts, axis=1).reindex(index=completed_months, columns=symbols)
    monthly_values.index = pd.DatetimeIndex([(month + 1).start_time for month in completed_months])
    # Hold whole rows to current membership dates; V3 drops entirely empty timestamps.
    values = monthly_values.reindex(membership.index, method="ffill").where(membership)
    if not values.notna().any().any():
        raise ValueError("No valid BetaFP after fixed 1260/min500 source window and PIT membership")
    print({"definition": "positive raw current-Python BetaFP; 1260/min500 moment-ratio and252/min120 volatility",
           "source_log_stock": "log1p(raw stock return) from original simultaneous Polars expressions",
           "ff_clock": "object Time=session, actual EndTime at next-day availability; decimal market excess return",
           "ff_estimate_rows": int(ff["estimate"].sum()), "ff_total_rows": len(ff),
           "valid_factor_cells": int(values.notna().sum().sum()),
           "positive_value_cells": int((values > 0).sum().sum()),
           "zero_value_cells": int((values == 0).sum().sum()),
           "negative_value_cells": int((values < 0).sum().sum()),
           "limitation": "Historical SPY subset,1998 provider history, QC FF+adjusted-close return adaptation; fixed positive-beta sign rule is almost always long"})
    return values
