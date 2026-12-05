# Archived reference snippet; not a standalone algorithm.
import gc
import time
from System import GC

def compute():
    # MomVol, Lee and Swaminathan (2000), OpenAP #35: the Mom6m decile (1 to 10) of stocks in the top tercile of the six-month mean
    # monthly volume (at least five months), at least 24 months of data, as OpenAP's MomVol.py; deciles and terciles among that month's
    # SPY constituents (OpenAP: all CRSP stocks). SignalDoc filters abs(prc) > 1 and NYSE or AMEX (Morningstar security exchange id). QC
    # adjusted closes for returns and raw daily volume, from 2006-05. Discrete: long the top decile, short the bottom.
    # Common construction (batch 9, price signals): SPY's constituents from the ETF-constituents listing (members from the listing, as
    # some rows lack weights); daily bars of every constituent from QC's US Equities (adjusted closes for returns, raw closes and
    # volumes for prices, dollar volume and turnover); a month's values use that month's sessions and are known at its last close;
    # Morningstar month-end snapshots where a field is used, first seen. Cross-sectional sorts use only that month's constituents.
    # Formation per SignalDoc.csv's portfolio period and start month (Ringo, Nov 10): ranked at the close of each formation month's last
    # session among its constituents with a value, held until the next formation for stocks that stay.
    started = time.time()
    end = pd.Timestamp(research.end)
    listing = qb.universe_history(qb.add_universe(qb.universe.etf(research.spy)), research.start, research.end, flatten=True)
    membership = listing.assign(listed=True)["listed"].unstack("symbol", fill_value=False)
    membership = membership[~membership.index.duplicated(keep="last")].sort_index()
    del listing
    wanted = set(membership.columns)
    first = pd.Timestamp(2006, 6, 1)
    spy = qb.history(research.spy, first - timedelta(days=40), research.end, Resolution.DAILY, fill_forward=False)
    sessions = pd.DatetimeIndex(sorted(set((pd.DatetimeIndex(spy.index.get_level_values("time")) - pd.Timedelta(nanoseconds=1)).normalize())))
    months = np.asarray(sessions.year * 12 + sessions.month)
    is_month_end = np.r_[months[1:] != months[:-1], False] & (sessions >= first)
    panel_months, stamps = months[is_month_end], sessions[is_month_end] + pd.Timedelta(days=1)
    symbols = pd.Index(sorted(wanted, key=str))
    current = pd.DataFrame(membership.reindex(stamps, method="ffill").reindex(columns=symbols).astype(float).fillna(0).to_numpy() > 0, index=panel_months, columns=symbols)
    def monthly(bars, column, how):
        day = (pd.DatetimeIndex(bars.index.get_level_values("time")) - pd.Timedelta(nanoseconds=1)).normalize()
        grouped = bars[column].groupby([np.asarray(day.year * 12 + day.month), bars.index.get_level_values("symbol")])
        return getattr(grouped, how)().unstack().reindex(index=panel_months, columns=symbols)
    adjusted = qb.history(list(wanted), first - timedelta(days=40), research.end, Resolution.DAILY, fill_forward=False)
    close = monthly(adjusted, "close", "last")
    ret = close / close.shift(1) - 1  # monthly total return, month-end adjusted closes
    del adjusted
    raw = qb.history(list(wanted), first - timedelta(days=40), research.end, Resolution.DAILY, fill_forward=False, data_normalization_mode=DataNormalizationMode.RAW)
    raw["zero"] = (raw["volume"] == 0).astype(float)
    price = monthly(raw, "close", "last")  # raw month-end close
    volume = monthly(raw, "volume", "sum")  # shares traded in the month
    ndays = monthly(raw, "volume", "count")  # sessions with a daily bar
    countzero = monthly(raw, "zero", "sum")  # sessions with zero volume
    del raw
    gc.collect()
    GC.Collect()
    print(f"daily bars for {len(symbols)} symbols, {len(panel_months)} months, in {time.time() - started:.0f} s")
    fields = {
        "exchange": "security_reference.exchange_id",
    }
    universe = qb.add_universe(lambda fundamentals: [f.symbol for f in fundamentals if f.symbol in wanted])
    def read(item, path):
        for part in path.split("."):
            item = getattr(item, part)
        return item
    rows = []
    for month, stamp in zip(panel_months, stamps):
        if stamp < pd.Timestamp(2009, 6, 1):
            continue
        snapshot = qb.universe_history(universe, (stamp - timedelta(days=6)).to_pydatetime(), min(stamp + timedelta(days=1), end).to_pydatetime())
        latest_time, latest = None, None
        for (_, snapshot_time), fundamentals in snapshot.items():
            snapshot_time = pd.Timestamp(snapshot_time)
            if snapshot_time <= stamp and (latest_time is None or snapshot_time > latest_time):
                latest_time, latest = snapshot_time, fundamentals
        if latest is not None:
            rows += [[month, f.symbol] + [read(f, path) for path in fields.values()] for f in latest if f.symbol in wanted]
        del snapshot
    records = pd.DataFrame(rows, columns=["month", "symbol"] + list(fields))
    for column in fields:
        if column != "exchange":
            records[column] = pd.to_numeric(records[column], errors="coerce")
    latest = records.drop_duplicates(["month", "symbol"], keep="last").set_index(["month", "symbol"])
    S = {item: latest[item].unstack("symbol").reindex(index=panel_months, columns=symbols) for item in fields}
    print(f"{len(rows)} snapshot rows, total {time.time() - started:.0f} s")
    # The signal on the monthly panel (OpenAP's code)
    mom6 = (1 + ret.shift(1)) * (1 + ret.shift(2)) * (1 + ret.shift(3)) * (1 + ret.shift(4)) * (1 + ret.shift(5)) - 1  # Mom6m: months t-5 to t-1
    mean_volume = volume.where(ndays > 0).rolling(6, min_periods=5).mean()
    deciles = np.ceil(mom6.where(current).rank(axis=1, pct=True) * 10)
    terciles = np.ceil(mean_volume.where(current).rank(axis=1, pct=True) * 3)
    history = close.notna().cumsum()
    signal = deciles.where((terciles == 3) & (history >= 24))
    signal = signal.replace([np.inf, -np.inf], np.nan)
    signal = signal.where(price > 1)  # SignalDoc filter abs(prc) > 1
    signal = signal.where(S["exchange"].isin(["NYSE", "ASE", "AMEX"]))  # SignalDoc filter exchcd in (1, 2): NYSE or AMEX, Morningstar security exchange id
    # Formation: SignalDoc portfolio period 3 months, start month 6; sign +1
    month_of_year = (panel_months - 1) % 12 + 1
    formed = (1 * signal)[np.isin(month_of_year, sorted({(6 - 1 + k * 3) % 12 + 1 for k in range(13)}))]
    formed.index = stamps[np.isin(month_of_year, sorted({(6 - 1 + k * 3) % 12 + 1 for k in range(13)}))]
    members = membership.reindex(formed.index, method="ffill").reindex(columns=formed.columns).astype(float).fillna(0) > 0
    formed = formed.where(members)
    counts = formed.notna().sum(axis=1)
    top = formed.eq(formed.max(axis=1), axis=0) & formed.notna()
    bottom = formed.eq(formed.min(axis=1), axis=0) & formed.notna()
    n_long, n_short = top.sum(axis=1), bottom.sum(axis=1)
    usable = (n_long > 0) & (n_short > 0) & (formed.max(axis=1) > formed.min(axis=1))
    positions = pd.DataFrame(0.0, index=formed.index, columns=formed.columns).where(formed.notna())
    positions = positions.mask(top, (counts / n_long.replace(0, np.nan)).to_numpy()[:, None] * np.ones(formed.shape))
    positions = positions.mask(bottom, -(counts / n_short.replace(0, np.nan)).to_numpy()[:, None] * np.ones(formed.shape))
    positions.loc[~usable] = np.nan
    values = positions.reindex(membership.index, method="ffill").reindex(columns=membership.columns).where(membership)
    live = usable & (counts > 0)
    print(f"{int(live.sum())} formations with both legs, from {counts[live].index[0]:%Y-%m-%d}; constituents with a value per formation: median {counts[live].median():.0f}; long {(n_long / counts)[live].mean():.1%}, short {(n_short / counts)[live].mean():.1%} on average; total time {time.time() - started:.0f} s")
    return values
