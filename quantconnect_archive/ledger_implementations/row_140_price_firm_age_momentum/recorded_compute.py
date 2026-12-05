# Archived reference snippet; not a standalone algorithm.
import gc
import time
from System import GC

def compute():
    # FirmAgeMom, Zhang (2006), OpenAP #20: Mom6m (returns t-5 to t-1) for the youngest quintile of firm age, excluding prices below 5
    # and firms younger than 12 months, as OpenAP's FirmAgeMom.py: a listed month's missing return counts as 0, and the price and age
    # filters drop rows before the calendar lags, so each of the five lagged months must pass them too; age quintiles among that month's
    # SPY constituents passing the filters. Firm age is months since the first trade date in QC's security identifier (QC's data begin in
    # 1998; OpenAP counts months in CRSP). QC adjusted closes for returns and raw closes for the price filter, from 2008-12.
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
    first = pd.Timestamp(2009, 1, 1)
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
    # The signal on the monthly panel (OpenAP's code)
    listed = pd.Series([pd.Timestamp(symbol.id.date) for symbol in symbols], index=symbols)
    age = pd.DataFrame({symbol: panel_months - (listed[symbol].year * 12 + listed[symbol].month) + 1 for symbol in symbols}, index=panel_months)
    kept = ((price >= 5) | price.isna()) & (age >= 12)  # OpenAP's row filter, applied before its lags
    ret0 = ret.fillna(0).where(close.notna() & kept)  # a listed month's missing return is 0; a dropped or unlisted month has no lag
    mom6 = (1 + ret0.shift(1)) * (1 + ret0.shift(2)) * (1 + ret0.shift(3)) * (1 + ret0.shift(4)) * (1 + ret0.shift(5)) - 1  # months t-5 to t-1
    eligible = current & kept
    quintile = np.ceil(age.where(eligible).rank(axis=1, pct=True, method="min") * 5)
    signal = mom6.where(eligible & (quintile == 1))
    signal = signal.replace([np.inf, -np.inf], np.nan)
    # Formation: SignalDoc portfolio period 1 month, start month 6; sign +1
    month_of_year = (panel_months - 1) % 12 + 1
    formed = (1 * signal)[np.isin(month_of_year, sorted({(6 - 1 + k * 1) % 12 + 1 for k in range(13)}))]
    formed.index = stamps[np.isin(month_of_year, sorted({(6 - 1 + k * 1) % 12 + 1 for k in range(13)}))]
    members = membership.reindex(formed.index, method="ffill").reindex(columns=formed.columns).astype(float).fillna(0) > 0
    formed = formed.where(members)
    counts = formed.notna().sum(axis=1)
    ranked = formed.rank(axis=1, pct=True) - 0.5
    values = ranked.reindex(membership.index, method="ffill").reindex(columns=membership.columns).where(membership)
    print(f"{int((counts > 0).sum())} formations with values, from {counts[counts > 0].index[0]:%Y-%m-%d}; constituents with a value per formation: median {counts[counts > 0].median():.0f}, min {counts[counts > 0].min()}; total time {time.time() - started:.0f} s")
    return values
