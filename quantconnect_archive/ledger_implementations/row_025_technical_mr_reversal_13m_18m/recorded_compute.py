# Archived reference snippet; not a standalone algorithm.
import gc
from System import GC

def compute():
    # MRreversal, De Bondt and Thaler (1985), OpenAP #148: each stock's compounded return over months t-18 to t-13, as
    # OpenAP's MRreversal.py builds it (a missing monthly return counts as 0, and the value is missing only when all six
    # are, or when the stock has no close in month t). Formed at the close of each month's last session and carried
    # forward; the current month isn't over, so it isn't formed. Value: the signal times OpenAP's sign (-1), ranked among
    # that session's SPY constituents with a value, minus 0.5.
    # Targets: SPY's constituents on each date. Each universe row lists the members of the session before its stamp,
    # so stamp it at the start of that session, as the template does.
    constituents = qb.universe_history(qb.add_universe(qb.universe.etf(research.spy)), research.start, research.end, flatten=True)
    membership = constituents["weight"].unstack("symbol").notna()
    membership.index = membership.index - timedelta(days=1)
    membership = membership[~membership.index.duplicated(keep="last")].sort_index()
    del constituents
    symbols = list(membership.columns)
    # Adjusted daily closes by session date, 250 symbols per request, from 20 months before the first universe date
    closes = []
    for first in range(0, len(symbols), 250):
        bars = qb.history(symbols[first:first + 250], membership.index[0] - timedelta(days=620), research.end, Resolution.DAILY)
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
    monthly_returns = month_ends / month_ends.shift(1) - 1
    lagged = [monthly_returns.shift(lag) for lag in range(13, 19)]
    growth, all_missing = 1 + lagged[0].fillna(0), lagged[0].isna()
    for returns in lagged[1:]:
        growth, all_missing = growth * (1 + returns.fillna(0)), all_missing & returns.isna()
    signal = (growth - 1).mask(all_missing).where(month_ends.notna())
    # A formation is known at its session's close: stamp it at the midnight after
    formed = signal.reindex(months[is_formation])
    formed.index = closes.index[is_formation] + pd.Timedelta(days=1)
    # Each session's value: the latest formation before it, for that session's constituents, ranked among them
    values = formed.reindex(membership.index, method="ffill").reindex(columns=membership.columns).where(membership)
    return (-1 * values).rank(axis=1, pct=True) - 0.5
