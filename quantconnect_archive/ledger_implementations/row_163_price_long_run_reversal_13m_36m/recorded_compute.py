# Archived reference snippet; not a standalone algorithm.
import gc
import time
from System import GC

def compute():
    # LRreversal, De Bondt and Thaler (1985), OpenAP #93: the compounded return over months t-36 to t-13, as OpenAP's LRreversal.py,
    # with a listed month's missing return as 0 and missing when any of the 24 months is unlisted. QC adjusted daily closes from 2006-04.
    # Common construction (batches 9-10, price signals): SPY's constituents from the ETF-constituents listing (members from the listing, as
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
    first = pd.Timestamp(2006, 5, 1)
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
    ret0 = ret.fillna(0).where(close.notna())  # OpenAP: a listed month's missing return is 0; an unlisted month has no lag
    signal = np.exp(sum(np.log1p(ret0.shift(n)) for n in range(13, 37))) - 1
    signal = signal.replace([np.inf, -np.inf], np.nan)
    # Formation: SignalDoc portfolio period 1 month, start month 12; sign -1
    month_of_year = (panel_months - 1) % 12 + 1
    formed = (-1 * signal)[np.isin(month_of_year, sorted({(12 - 1 + k * 1) % 12 + 1 for k in range(13)}))]
    formed.index = stamps[np.isin(month_of_year, sorted({(12 - 1 + k * 1) % 12 + 1 for k in range(13)}))]
    members = membership.reindex(formed.index, method="ffill").reindex(columns=formed.columns).astype(float).fillna(0) > 0
    formed = formed.where(members)
    counts = formed.notna().sum(axis=1)
    ranked = formed.rank(axis=1, pct=True) - 0.5
    values = ranked.reindex(membership.index, method="ffill").reindex(columns=membership.columns).where(membership)
    print(f"{int((counts > 0).sum())} formations with values, from {counts[counts > 0].index[0]:%Y-%m-%d}; constituents with a value per formation: median {counts[counts > 0].median():.0f}, min {counts[counts > 0].min()}; total time {time.time() - started:.0f} s")
    return values
