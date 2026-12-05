# Archived reference snippet; not a standalone algorithm.
import gc
import time
from System import GC

def compute():
    # MomOffSeason11YrPlus, Heston and Sadka (2008), OpenAP #135: the mean monthly return over lags 120 to 179 months, leaving out
    # the same-calendar-month lags ((lag + 1) divisible by 12), over the lags available, as OpenAP's MomOffSeason11YrPlus.py, with a listed month's
    # missing return as 0. SignalDoc filter NYSE or AMEX (exchcd 1, 2), from Morningstar's security exchange id. QC adjusted daily closes
    # from 1998-01 (OpenAP: CRSP from 1926), so early values average fewer lags.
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
    first = pd.Timestamp(1998, 1, 1)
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
    ret0 = ret.fillna(0).where(close.notna())  # OpenAP: a listed month's missing return is 0; an unlisted month has no lag
    lags = [lag for lag in range(120, 180) if (lag + 1) % 12 != 0]
    total = sum(ret0.shift(lag).fillna(0) for lag in lags)
    available = sum(ret0.shift(lag).notna().astype(float) for lag in lags)
    signal = total / available.where(available > 0)
    signal = signal.replace([np.inf, -np.inf], np.nan)
    signal = signal.where(S["exchange"].isin(["NYSE", "ASE", "AMEX"]))  # SignalDoc filter exchcd in (1, 2): NYSE or AMEX, Morningstar security exchange id
    # Formation: SignalDoc portfolio period 1 month, start month 6; sign -1
    month_of_year = (panel_months - 1) % 12 + 1
    formed = (-1 * signal)[np.isin(month_of_year, sorted({(6 - 1 + k * 1) % 12 + 1 for k in range(13)}))]
    formed.index = stamps[np.isin(month_of_year, sorted({(6 - 1 + k * 1) % 12 + 1 for k in range(13)}))]
    members = membership.reindex(formed.index, method="ffill").reindex(columns=formed.columns).astype(float).fillna(0) > 0
    formed = formed.where(members)
    counts = formed.notna().sum(axis=1)
    ranked = formed.rank(axis=1, pct=True) - 0.5
    values = ranked.reindex(membership.index, method="ffill").reindex(columns=membership.columns).where(membership)
    print(f"{int((counts > 0).sum())} formations with values, from {counts[counts > 0].index[0]:%Y-%m-%d}; constituents with a value per formation: median {counts[counts > 0].median():.0f}, min {counts[counts > 0].min()}; total time {time.time() - started:.0f} s")
    return values
