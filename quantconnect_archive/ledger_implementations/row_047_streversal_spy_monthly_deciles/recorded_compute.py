# Archived reference snippet; not a standalone algorithm.
def compute():
    # Catalog #2 STreversal, Jegadeesh (1990), OpenAP sign -1, monthly deciles.
    # Exact calendar-month returns; historical SPY targets replace CRSP's full sample.
    import gc
    start, end = pd.Timestamp(research.start), pd.Timestamp(research.end)
    constituents = qb.universe_history(
        qb.add_universe(qb.universe.etf(research.spy)),
        research.start, research.end, flatten=True
    )
    if constituents.empty:
        raise ValueError("No historical SPY membership")
    membership = constituents["weight"].unstack("symbol").notna()
    membership.index = membership.index - timedelta(days=1)
    membership = membership[~membership.index.duplicated(keep="last")].sort_index()
    del constituents
    symbols = list(membership.columns)
    for symbol in symbols:
        qb.add_equity(symbol, Resolution.DAILY)
    history_start = (membership.index[0].to_period("M") - 2).start_time.to_pydatetime()
    spy = qb.history(research.spy, history_start, research.end, Resolution.DAILY)
    sessions = pd.DatetimeIndex((pd.DatetimeIndex(spy.index.get_level_values("time")) - pd.Timedelta(nanoseconds=1)).normalize()).unique().sort_values()
    last_sessions = pd.Series(sessions, index=sessions.to_period("M")).groupby(level=0).last()
    months = pd.period_range(pd.Timestamp(history_start).to_period("M"), end.to_period("M"), freq="M")
    completed = [m for m in months if (m + 1).start_time <= end and m in last_sessions]
    del spy
    parts = []
    for first in range(0, len(symbols), 200):
        bars = qb.history(
            symbols[first:first + 200], history_start, research.end, Resolution.DAILY,
            data_normalization_mode=DataNormalizationMode.ADJUSTED, fill_forward=False
        )
        if not bars.empty:
            closes = bars["close"].unstack("symbol").astype(float)
            closes.index = (pd.DatetimeIndex(closes.index) - pd.Timedelta(nanoseconds=1)).normalize()
            closes = closes[~closes.index.duplicated(keep="last")].sort_index()
            closes = closes.where(np.isfinite(closes) & (closes > 0))
            monthly = closes.reindex(pd.DatetimeIndex(last_sessions.loc[completed].to_numpy()))
            monthly.index = pd.PeriodIndex(completed, freq="M")
            parts.append(monthly.copy())
            del closes, monthly
        del bars
        gc.collect()
    if not parts:
        raise ValueError("No adjusted stock prices")
    prices = pd.concat(parts, axis=1).reindex(index=months, columns=symbols)
    monthly_returns = (prices / prices.shift(1) - 1).replace([np.inf, -np.inf], np.nan)
    outputs = {}
    for month in completed:
        formation = pd.Timestamp(last_sessions.loc[month])
        past_members = membership.loc[:formation]
        if past_members.empty:
            continue
        is_member = past_members.iloc[-1].reindex(symbols).fillna(False)
        signal = -monthly_returns.loc[month].where(is_member)
        # Cross-target comparison lives in compute; held ranks stay fixed within the month.
        outputs[(month + 1).start_time] = (signal.rank(pct=True) - 0.5).to_numpy()
    formed = pd.DataFrame.from_dict(outputs, orient="index", columns=symbols).sort_index()
    values = formed.reindex(membership.index, method="ffill").where(membership)
    valid = values.notna().any(axis=1)
    if not valid.any():
        raise ValueError("No valid monthly STreversal signals")
    print({"catalog": 2, "definition": "negative previous completed calendar-month adjusted return; monthly deciles",
           "formations": len(formed), "targets_with_values": int(values.notna().any().sum()),
           "first_valid": str(values.index[valid][0]), "last_valid": str(values.index[valid][-1]),
           "valid_cells": int(values.notna().sum().sum()),
           "source_adaptation": "PIT SPY subset; unknown QC prices remain NaN rather than invented CRSP missing-return zero"})
    return values
