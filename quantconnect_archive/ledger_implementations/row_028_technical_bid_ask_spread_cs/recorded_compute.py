# Archived reference snippet; not a standalone algorithm.
import gc
from System import GC

def compute():
    # BidAskSpread, Amihud and Mendelson (1986), OpenAP #145, measured as OpenAP does with the Corwin and Schultz (2012)
    # high-low estimator, following OpenAP's corwin_schultz_edit.sas (an edit of Corwin's code) step by step. Each stock's
    # sessions with a bar are taken in order. A range with high = low, a non-positive price or zero volume is replaced from
    # the last good range and the close; a range with high/low above 8 is dropped; the range is shifted when the prior
    # close lies outside it; the 2-day estimate S = 2(e^a - 1)/(1 + e^a) has negatives set to 0; a month's value is the
    # mean of its daily estimates, kept when it has at least 12. Prices are adjusted daily bars (OpenAP uses raw CRSP
    # prices; the estimator's ratios differ only across splits and dividends). Formed at the close of each month's last
    # session and carried forward; the current month isn't over, so it isn't formed. Value: the signal times OpenAP's sign
    # (+1), ranked among that session's SPY constituents with a value, minus 0.5.
    # Targets: SPY's constituents on each date. Each universe row lists the members of the session before its stamp,
    # so stamp it at the start of that session, as the template does.
    constituents = qb.universe_history(qb.add_universe(qb.universe.etf(research.spy)), research.start, research.end, flatten=True)
    membership = constituents["weight"].unstack("symbol").notna()
    membership.index = membership.index - timedelta(days=1)
    membership = membership[~membership.index.duplicated(keep="last")].sort_index()
    del constituents
    symbols = list(membership.columns)
    constant = 3 - 2 * np.sqrt(2)
    monthly, sessions = [], pd.DatetimeIndex([])
    # 250 symbols per request: daily bars by session date, then each stock's daily estimates and monthly means
    for first in range(0, len(symbols), 250):
        bars = qb.history(symbols[first:first + 250], membership.index[0] - timedelta(days=45), research.end, Resolution.DAILY)
        if bars.empty:
            continue
        fields = {}
        for field in ["high", "low", "close", "volume"]:
            frame = bars[field].unstack("symbol").astype(float)
            frame.index = (pd.DatetimeIndex(frame.index) - pd.Timedelta(nanoseconds=1)).normalize()
            fields[field] = frame[~frame.index.duplicated(keep="last")].sort_index()
        del bars
        gc.collect()
        GC.Collect()
        closes = fields["close"]
        sessions = sessions.union(closes.index)
        columns = list(closes.columns)
        stock, session = np.nonzero(closes.notna().to_numpy().T)   # each stock's sessions with a bar, in order
        def flat(frame):
            return frame.reindex(index=closes.index, columns=columns).to_numpy(dtype=float).T[stock, session]
        high, low, close, volume = flat(fields["high"]), flat(fields["low"]), flat(closes), flat(fields["volume"])
        follows_same_stock = np.r_[False, stock[1:] == stock[:-1]]
        def prior(values):
            return np.where(follows_same_stock, np.r_[np.nan, values[:-1]], np.nan)
        with np.errstate(divide="ignore", invalid="ignore"):
            # Initial screens, then a bad range is replaced from the last good one and the close
            bad = ~(low > 0) | ~(high > 0) | (low == high) | ~(close > 0) | (volume == 0)
            low, high = np.where(bad, np.nan, low), np.where(bad, np.nan, high)
            good = (low > 0) & (low < high)
            kept_low = pd.Series(np.where(good, low, np.nan)).groupby(stock).ffill().to_numpy()
            kept_high = pd.Series(np.where(good, high, np.nan)).groupby(stock).ffill().to_numpy()
            inside = ~good & (kept_low <= close) & (close <= kept_high)
            below = ~good & (close < kept_low)
            above = ~good & (close > kept_high)
            low, high = (np.select([inside, below, above], [kept_low, close, kept_low + (close - kept_high)], low),
                         np.select([inside, below, above], [kept_high, kept_high - (kept_low - close), close], high))
            too_wide = high / low > 8
            low, high = np.where(too_wide, np.nan, low), np.where(too_wide, np.nan, high)
            # The adjustment for the overnight move from the prior close (the SAS applies the "above" case last)
            prior_low, prior_high, prior_close = prior(low), prior(high), prior(close)
            opens_below = (prior_close < low) & (prior_close > 0)
            opens_above = (prior_close > high) & (prior_close > 0)
            day_high = np.select([opens_above, opens_below], [prior_close, high - (low - prior_close)], high)
            day_low = np.select([opens_above, opens_below], [low + (prior_close - high), prior_close], low)
            # The 2-day estimate
            two_day_high, two_day_low = np.fmax(day_high, prior_high), np.fmin(day_low, prior_low)
            beta = np.where((day_low > 0) & (prior_low > 0), np.log(day_high / day_low) ** 2 + np.log(prior_high / prior_low) ** 2, np.nan)
            gamma = np.where(two_day_low > 0, np.log(two_day_high / two_day_low) ** 2, np.nan)
            alpha = (np.sqrt(2 * beta) - np.sqrt(beta)) / constant - np.sqrt(gamma / constant)
            spread = 2 * (np.exp(alpha) - 1) / (1 + np.exp(alpha))
        chunk_months = np.asarray(closes.index.year * 12 + closes.index.month)
        daily = pd.DataFrame({"month": chunk_months[session], "stock": stock, "spread": spread,
                              "spread_0": np.where(np.isnan(spread), np.nan, np.maximum(spread, 0))})
        by_month = daily.groupby(["month", "stock"])
        chunk = by_month["spread_0"].mean().where(by_month["spread"].count() >= 12).unstack("stock")
        chunk = chunk.reindex(columns=range(len(columns)))
        chunk.columns = columns
        monthly.append(chunk)
        del fields, daily, by_month
    signal = pd.concat(monthly, axis=1)
    # A formation is each month's last session, except the latest session, whose month isn't over
    months = np.asarray(sessions.year * 12 + sessions.month)
    is_formation = np.r_[months[1:] != months[:-1], False]
    # A formation is known at its session's close: stamp it at the midnight after
    formed = signal.reindex(months[is_formation])
    formed.index = sessions[is_formation] + pd.Timedelta(days=1)
    # Each session's value: the latest formation before it, for that session's constituents, ranked among them
    values = formed.reindex(membership.index, method="ffill").reindex(columns=membership.columns).where(membership)
    return (1 * values).rank(axis=1, pct=True) - 0.5
