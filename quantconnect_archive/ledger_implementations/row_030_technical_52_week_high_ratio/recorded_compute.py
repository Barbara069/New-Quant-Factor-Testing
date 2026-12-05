# Archived reference snippet; not a standalone algorithm.
import gc
from System import GC

def compute():
    # High52, George and Hwang (2004), OpenAP #130: each stock's month-end price over its highest daily price in the 12 months
    # ending with the current month, as OpenAP's High52.py builds it: prices split-adjusted only (prc/cfacpr), the month's
    # last price over the largest of the monthly maximum prices of months t-11 to t (months without a price are skipped).
    # Formed at the close of each month's last session and carried forward; the current month isn't over, so it isn't
    # formed. Value: the signal times OpenAP's sign (+1), ranked among that session's SPY constituents with a value, minus 0.5.
    # Targets: SPY's constituents on each date. Each universe row lists the members of the session before its stamp,
    # so stamp it at the start of that session, as the template does.
    constituents = qb.universe_history(qb.add_universe(qb.universe.etf(research.spy)), research.start, research.end, flatten=True)
    membership = constituents["weight"].unstack("symbol").notna()
    membership.index = membership.index - timedelta(days=1)
    membership = membership[~membership.index.duplicated(keep="last")].sort_index()
    del constituents
    symbols = list(membership.columns)
    # Split-adjusted daily closes by session date, 250 symbols per request, from 13 months before the first universe date
    closes = []
    for first in range(0, len(symbols), 250):
        bars = qb.history(symbols[first:first + 250], membership.index[0] - timedelta(days=400), research.end, Resolution.DAILY, data_normalization_mode=DataNormalizationMode.SPLIT_ADJUSTED)
        if not bars.empty:
            closes.append(bars["close"].unstack("symbol").astype(float))
        del bars
        gc.collect()
        GC.Collect()
    closes = pd.concat(closes, axis=1)
    closes.index = (pd.DatetimeIndex(closes.index) - pd.Timedelta(nanoseconds=1)).normalize()
    closes = closes[~closes.index.duplicated(keep="last")].sort_index()
    # A formation is each month's last session, except the latest session, whose month isn't over
    months = np.asarray(closes.index.year * 12 + closes.index.month)
    is_formation = np.r_[months[1:] != months[:-1], False]
    by_month = closes.where(closes > 0).groupby(months)
    highest = by_month.max().rolling(12, min_periods=1).max()
    signal = by_month.last() / highest
    # A formation is known at its session's close: stamp it at the midnight after
    formed = signal.reindex(months[is_formation])
    formed.index = closes.index[is_formation] + pd.Timedelta(days=1)
    # Each session's value: the latest formation before it, for that session's constituents, ranked among them
    values = formed.reindex(membership.index, method="ffill").reindex(columns=membership.columns).where(membership)
    return (1 * values).rank(axis=1, pct=True) - 0.5
