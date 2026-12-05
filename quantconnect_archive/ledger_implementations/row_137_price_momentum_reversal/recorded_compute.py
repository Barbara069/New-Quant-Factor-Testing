# Archived reference snippet; not a standalone algorithm.
import gc
import time
from System import GC

def compute():
    # MomRev, Chan and Ko (2006), OpenAP #67: 1 for the top Mom6m quintile and bottom Mom36m quintile, 0 for the bottom Mom6m quintile
    # and top Mom36m quintile, as OpenAP's MomRev.py; Mom6m compounds returns t-5 to t-1, Mom36m returns t-36 to t-13; quintiles among
    # that month's SPY constituents (OpenAP: all CRSP stocks). QC adjusted daily closes from 2006-05. Discrete: long the 1s, short the 0s.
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
    gc.collect()
    GC.Collect()
    print(f"daily bars for {len(symbols)} symbols, {len(panel_months)} months, in {time.time() - started:.0f} s")
    # The signal on the monthly panel (OpenAP's code)
    mom6 = (1 + ret.shift(1)) * (1 + ret.shift(2)) * (1 + ret.shift(3)) * (1 + ret.shift(4)) * (1 + ret.shift(5)) - 1  # Mom6m: months t-5 to t-1
    mom36 = np.exp(sum(np.log1p(ret.shift(n)) for n in range(13, 37))) - 1  # Mom36m: months t-36 to t-13
    q6 = np.ceil(mom6.where(current).rank(axis=1, pct=True) * 5)
    q36 = np.ceil(mom36.where(current).rank(axis=1, pct=True) * 5)
    signal = pd.DataFrame(np.nan, index=panel_months, columns=symbols).mask((q6 == 5) & (q36 == 1), 1.0).mask((q6 == 1) & (q36 == 5), 0.0)
    signal = signal.replace([np.inf, -np.inf], np.nan)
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
