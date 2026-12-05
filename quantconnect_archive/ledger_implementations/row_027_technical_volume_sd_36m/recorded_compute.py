# Archived reference snippet; not a standalone algorithm.
import gc
from System import GC

def compute():
    # VolSD, Chordia, Subrahmanyam and Anshuman (2001), OpenAP #82: the standard deviation (n - 1) of each stock's monthly
    # share volume over the 36 months up to and including month t, with at least 24, as OpenAP's VolSD.py computes it from
    # CRSP's unadjusted monthly volume; NYSE-listed stocks only (OpenAP's filter exchcd == 1). A month's volume is the sum
    # of its raw daily volumes. The exchange is Morningstar's security_reference.exchange_id in the latest daily snapshot
    # known at the formation; a stock without one is left out. Formed at the close of each month's last session and
    # carried forward; the current month isn't over, so it isn't formed. Value: the signal times OpenAP's sign (-1),
    # ranked among that session's SPY constituents with a value, minus 0.5.
    # Targets: SPY's constituents on each date. Each universe row lists the members of the session before its stamp,
    # so stamp it at the start of that session, as the template does.
    constituents = qb.universe_history(qb.add_universe(qb.universe.etf(research.spy)), research.start, research.end, flatten=True)
    membership = constituents["weight"].unstack("symbol").notna()
    membership.index = membership.index - timedelta(days=1)
    membership = membership[~membership.index.duplicated(keep="last")].sort_index()
    del constituents
    symbols = list(membership.columns)
    wanted = set(symbols)
    # Raw daily volumes by session date, 250 symbols per request, from 37 months before the first universe date
    volumes = []
    for first in range(0, len(symbols), 250):
        bars = qb.history(symbols[first:first + 250], membership.index[0] - timedelta(days=1130), research.end, Resolution.DAILY, data_normalization_mode=DataNormalizationMode.RAW)
        if not bars.empty:
            volumes.append(bars["volume"].unstack("symbol").astype(float))
        del bars
        gc.collect()
        GC.Collect()
    volumes = pd.concat(volumes, axis=1)
    volumes.index = (pd.DatetimeIndex(volumes.index) - pd.Timedelta(nanoseconds=1)).normalize()
    volumes = volumes[~volumes.index.duplicated(keep="last")].sort_index()
    # A formation is each month's last session, except the latest session, whose month isn't over
    months = np.asarray(volumes.index.year * 12 + volumes.index.month)
    is_formation = np.r_[months[1:] != months[:-1], False]
    signal = volumes.groupby(months).sum(min_count=1).rolling(36, min_periods=24).std()
    # A formation is known at its session's close: stamp it at the midnight after
    formed = signal.reindex(months[is_formation])
    formed.index = volumes.index[is_formation] + pd.Timedelta(days=1)
    # NYSE listing at each formation, from the latest Morningstar daily snapshot stamped at or before the formation's stamp
    fundamental_universe = qb.add_universe(lambda fundamentals: [f.symbol for f in fundamentals if f.symbol in wanted])
    is_nyse = pd.DataFrame(False, index=formed.index, columns=formed.columns)
    for stamp in formed.index[formed.index >= membership.index[0] - timedelta(days=40)]:
        exchanges = {}
        snapshot = qb.universe_history(fundamental_universe, (stamp - timedelta(days=4)).to_pydatetime(), stamp.to_pydatetime())
        for (_, snapshot_time), fundamentals in sorted(snapshot.items(), key=lambda item: pd.Timestamp(item[0][1])):
            if pd.Timestamp(snapshot_time) > stamp:
                continue
            for fundamental in fundamentals:
                if fundamental.symbol in wanted:
                    exchanges[fundamental.symbol] = str(fundamental.security_reference.exchange_id)
        is_nyse.loc[stamp] = [exchanges.get(symbol) in ("NYSE", "NYS") for symbol in is_nyse.columns]
        del snapshot
    formed = formed.where(is_nyse)
    # Each session's value: the latest formation before it, for that session's constituents, ranked among them
    values = formed.reindex(membership.index, method="ffill").reindex(columns=membership.columns).where(membership)
    return (-1 * values).rank(axis=1, pct=True) - 0.5
