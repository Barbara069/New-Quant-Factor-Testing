# Archived reference snippet; not a standalone algorithm.
def compute():
    # Heston & Sadka (2008), Table 2, years2–5 nonannual; OpenSourceAP exact lags.
    # Formation month m predicts m+1: source calendar lags12..59 excluding (lag+1)%12==0.
    # Fixed SPY-universe adaptation, retaining source NYSE/AMEX listing restriction.
    import gc
    start, end = pd.Timestamp(research.start), pd.Timestamp(research.end)
    if start.tzinfo is not None:
        start = start.tz_convert("America/New_York").tz_localize(None)
    if end.tzinfo is not None:
        end = end.tz_convert("America/New_York").tz_localize(None)
    constituents = qb.universe_history(
        qb.add_universe(qb.universe.etf(research.spy)),
        start.to_pydatetime(), end.to_pydatetime(), flatten=True,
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
    first_month = max(pd.Period("1998-01", freq="M"), membership.index[0].to_period("M") - 62)
    history_start = first_month.start_time.to_pydatetime()
    spy_bars = qb.history(research.spy, history_start, end.to_pydatetime(), Resolution.DAILY)
    spy_times = pd.DatetimeIndex(spy_bars.index.get_level_values("time"))
    if spy_times.tz is not None:
        spy_times = spy_times.tz_convert("America/New_York").tz_localize(None)
    sessions = pd.DatetimeIndex((spy_times - pd.Timedelta(nanoseconds=1)).normalize()).unique().sort_values()
    last_sessions = pd.Series(sessions, index=sessions.to_period("M")).groupby(level=0).last()
    months = pd.period_range(first_month, end.to_period("M"), freq="M")
    completed = [month for month in months if (month + 1).start_time <= end and month in last_sessions]
    del spy_bars
    monthly_close_parts = []
    for first in range(0, len(symbols), 250):
        bars = qb.history(
            symbols[first:first + 250], history_start, end.to_pydatetime(), Resolution.DAILY,
            data_normalization_mode=DataNormalizationMode.ADJUSTED, fill_forward=False,
        )
        if bars.empty:
            continue
        closes = bars["close"].unstack("symbol").astype(float)
        times = pd.DatetimeIndex(closes.index)
        if times.tz is not None:
            times = times.tz_convert("America/New_York").tz_localize(None)
        closes.index = (times - pd.Timedelta(nanoseconds=1)).normalize()
        closes = closes[~closes.index.duplicated(keep="last")].sort_index()
        closes = closes.where(np.isfinite(closes) & (closes > 0))
        # Exact common-calendar last session, not the stock's stale last observed bar.
        month_end = closes.reindex(pd.DatetimeIndex(last_sessions.loc[completed].to_numpy()))
        month_end.index = pd.PeriodIndex(completed, freq="M")
        monthly_close_parts.append(month_end.copy())
        del bars, closes, month_end
        gc.collect()
    if not monthly_close_parts:
        raise ValueError("No adjusted stock price histories")
    monthly_closes = pd.concat(monthly_close_parts, axis=1).reindex(index=months, columns=symbols)
    del monthly_close_parts
    monthly_returns = monthly_closes.div(monthly_closes.shift(1)) - 1
    monthly_returns = monthly_returns.replace([np.inf, -np.inf], np.nan)
    # Calendar index includes all months, so shifts are genuine calendar lags.
    lag_months = tuple(lag for lag in range(12, 60) if (lag + 1) % 12 != 0)
    total = pd.DataFrame(0.0, index=months, columns=symbols)
    count = pd.DataFrame(0, index=months, columns=symbols, dtype=int)
    for lag in lag_months:
        lagged = monthly_returns.shift(lag)
        total += lagged.fillna(0.0)
        count += lagged.notna().astype(int)
    seasonal = (total / count.where(count > 0)).replace([np.inf, -np.inf], np.nan)
    del monthly_closes, monthly_returns, total, count
    fundamentals_universe = qb.add_universe(
        lambda fundamentals: [f.symbol for f in fundamentals if f.symbol in wanted]
    )
    first_formation = membership.index[0].to_period("M") - 1
    formations = [month for month in completed if month >= first_formation]
    outputs = {}
    checked = 0
    for month in formations:
        available = (month + 1).start_time
        formation = pd.Timestamp(last_sessions.loc[month])
        eligible = pd.Series(False, index=symbols, dtype=bool)
        snapshot = qb.universe_history(
            fundamentals_universe, formation.to_pydatetime(),
            min(formation + pd.Timedelta(days=2), end).to_pydatetime(),
        )
        for (_, stamp), fundamentals in snapshot.items():
            for f in fundamentals:
                if f.symbol not in wanted or not f.has_fundamental_data:
                    continue
                if pd.Timestamp(f.time).normalize() != formation or pd.Timestamp(f.end_time) > available:
                    continue
                # Official Morningstar mapping NYS=NYSE, ASE=AMEX; LEAN also recognizes NYSE.
                eligible.loc[f.symbol] = str(f.security_reference.exchange_id).upper() in {"NYS", "NYSE", "ASE"}
                checked += 1
        past_members = membership.loc[:formation]
        if past_members.empty:
            continue
        is_member = past_members.iloc[-1].reindex(symbols).fillna(False)
        signal = -seasonal.loc[month].where(eligible & is_member)
        # Month-end cross-sectional deciles stay fixed until the next formation.
        valid_signal = signal.dropna()
        group = pd.Series(np.nan, index=symbols)
        if not valid_signal.empty:
            lower, upper = valid_signal.quantile([0.1, 0.9]).to_numpy()
            if upper > lower:
                group.loc[valid_signal.index] = 0.0
                group.loc[valid_signal.index[valid_signal <= lower]] = -1.0
                group.loc[valid_signal.index[valid_signal >= upper]] = 1.0
        outputs[available] = group.to_numpy(dtype=float)
        del snapshot
        gc.collect()
    monthly_values = pd.DataFrame.from_dict(outputs, orient="index", columns=symbols).sort_index()
    if monthly_values.empty:
        raise ValueError("No completed seasonal formations")
    values = monthly_values.reindex(membership.index, method="ffill").where(membership)
    if not values.notna().any().any():
        raise ValueError("No valid seasonal values after calendar-history/listing/PIT membership checks")
    print({
        "catalog": 39, "definition": "negative mean of source calendar monthly returns; years2–5 nonannual; fixed source decile classifications",
        "formation_months": len(formations), "historical_listing_observations": checked,
        "eligible_targets": int(values.notna().any().sum()),
        "valid_factor_cells": int(values.notna().sum().sum()),
        "first_valid": str(values.index[values.notna().any(axis=1)][0]),
        "limitation": "PIT SPY subset on NYSE/AMEX; adjusted close-based total returns; absent prices stay unknown; source observed-missing CRSP return0 is not inferred from unknown QC bars",
    })
    return values
