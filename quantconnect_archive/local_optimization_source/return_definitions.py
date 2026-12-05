from AlgorithmImports import *


def return_metrics(wealth: list[float]) -> dict:
    """All reported return definitions use exactly the same wealth observations."""
    if len(wealth) < 2 or any(value <= 0 for value in wealth):
        raise ValueError("At least two strictly positive wealth observations are required")
    daily = [wealth[i] / wealth[i - 1] - 1 for i in range(1, len(wealth))]
    growth = wealth[-1] / wealth[0]
    product = 1.0
    for value in daily:
        product *= 1 + value
    if abs(product - growth) > 1e-9 * max(1, abs(growth)):
        raise ValueError("Compounded return does not reconcile to terminal wealth")
    peak, drawdown = wealth[0], 0.0
    for value in wealth:
        peak = max(peak, value)
        drawdown = min(drawdown, value / peak - 1)
    return {"compounded_return_pct": 100 * (growth - 1),
            "annualized_arithmetic_mean_pct": 100 * sum(daily) / len(daily) * 252,
            "session_based_CAGR_pct": 100 * (growth ** (252 / len(daily)) - 1),
            "max_drawdown_pct": 100 * drawdown, "return_observations": len(daily)}


def class_style_reference(qb, symbols: list, entry: datetime, end: datetime) -> tuple:
    """Original fixed-weight, per-asset total-return compounding, using QC data.

    This repeats the class portfolio construction, not the original LSEG/CRSP
    observations or ML fitting. WBA follows the original nominal cash policy;
    its unvalued DAP right stays excluded. Other missing histories fail closed.
    """
    spy = qb.add_equity("SPY", Resolution.DAILY)
    calendar_bars = qb.history(spy, entry, end + timedelta(days=1), Resolution.DAILY,
                               fill_forward=False)
    if calendar_bars.empty:
        return None, {"status": "UNAVAILABLE: no benchmark calendar"}
    sessions = (pd.DatetimeIndex(calendar_bars.index.get_level_values("time")) -
                pd.Timedelta(nanoseconds=1)).normalize()
    sessions = sessions[(sessions >= pd.Timestamp(entry)) & (sessions <= pd.Timestamp(end))]
    bars = qb.history(symbols, entry, end + timedelta(days=1), Resolution.DAILY,
                      fill_forward=False, data_normalization_mode=DataNormalizationMode.TOTAL_RETURN)
    if bars.empty:
        return None, {"status": "UNAVAILABLE: no target history"}
    closes = bars["close"].unstack("symbol")
    closes.index = (pd.DatetimeIndex(closes.index) - pd.Timedelta(nanoseconds=1)).normalize()
    closes = closes.reindex(index=sessions, columns=symbols)
    if len(sessions) < 2 or sessions[0] != pd.Timestamp(entry) or sessions[-1] != pd.Timestamp(end):
        return None, {"status": "UNAVAILABLE: calendar endpoint mismatch"}
    if closes.iloc[0].isna().any() or (closes.iloc[0] <= 0).any():
        return None, {"status": "UNAVAILABLE: missing initial valuation"}
    growth = closes.div(closes.iloc[0], axis="columns")
    wba = next((symbol for symbol in symbols if symbol.value == "WBA"), None)
    if wba is not None:
        last_date = pd.Timestamp("2025-08-27")
        conversion_date = pd.Timestamp("2025-08-28")
        if growth.loc[:last_date, wba].isna().any():
            return None, {"status": "UNAVAILABLE: incomplete WBA pre-merger history"}
        raw = qb.history(wba, last_date.to_pydatetime(), conversion_date.to_pydatetime(),
                         Resolution.DAILY, fill_forward=False,
                         data_normalization_mode=DataNormalizationMode.RAW)
        if raw.empty or last_date not in growth.index:
            return None, {"status": "UNAVAILABLE: WBA conversion reference missing"}
        # The contractual cash entitlement is an event parameter, not an equity-price fill.
        cash_growth = float(growth.loc[last_date, wba]) * 11.45 / float(raw["close"].iloc[-1])
        growth.loc[growth.index >= conversion_date, wba] = cash_growth
    missing = int(growth.isna().sum().sum())
    if missing:
        return None, {"status": "UNAVAILABLE: incomplete target or successor history",
                      "missing_cells": missing}
    # Weight each asset's cumulative growth ONCE. Never average daily asset returns.
    path = growth.mean(axis=1)
    metrics = return_metrics(path.astype(float).tolist())
    metrics.update(status="QC DATA REFERENCE: WBA cash-only; DAP unvalued",
                   assets=len(symbols), entry=str(sessions[0].date()), end=str(sessions[-1].date()))
    return path, metrics
