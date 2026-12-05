# Archived reference snippet; not a standalone algorithm.
import gc
from System import GC

def compute():
    # Mom6m, Jegadeesh and Titman (1993), OpenAP #122: each stock's compounded return over months t-5 to t-1, skipping
    # the formation month t, as OpenAP's Mom6m.py builds it (a month with a close but no return counts as 0; a month
    # without a close leaves the value missing). Formed at the close of each month's last session and carried forward;
    # the current month isn't over, so it isn't formed. Value: the signal times OpenAP's sign (+1), ranked among that
    # session's SPY constituents with a value, minus 0.5.
    # Targets: SPY's constituents on each date. Each universe row lists the members of the session before its stamp,
    # so stamp it at the start of that session, as the template does.
    constituents = qb.universe_history(qb.add_universe(qb.universe.etf(research.spy)), research.start, research.end, flatten=True)
    membership = constituents["weight"].unstack("symbol").notna()
    membership.index = membership.index - timedelta(days=1)
    membership = membership[~membership.index.duplicated(keep="last")].sort_index()
    del constituents
    symbols = list(membership.columns)
    # Adjusted daily closes by session date, 250 symbols per request
    closes = []
    for first in range(0, len(symbols), 250):
        bars = qb.history(symbols[first:first + 250], membership.index[0] - timedelta(days=200), research.end, Resolution.DAILY)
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
    month_ends = closes.groupby(months).last()
    monthly_returns = (month_ends / month_ends.shift(1) - 1).fillna(0).where(month_ends.notna())
    growth = 1 + monthly_returns.shift(1)
    for lag in range(2, 6):
        growth = growth * (1 + monthly_returns.shift(lag))
    signal = (growth - 1).where(month_ends.notna())
    # A formation is known at its session's close: stamp it at the midnight after
    formed = signal.reindex(months[is_formation])
    formed.index = closes.index[is_formation] + pd.Timedelta(days=1)
    # Each session's value: the latest formation before it, for that session's constituents, ranked among them
    values = formed.reindex(membership.index, method="ffill").reindex(columns=membership.columns).where(membership)
    return (1 * values).rank(axis=1, pct=True) - 0.5
