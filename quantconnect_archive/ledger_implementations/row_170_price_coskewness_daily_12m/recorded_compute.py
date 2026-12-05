# Archived reference snippet; not a standalone algorithm.
import gc
import time
from System import GC

def compute():
    # CoskewACX, Ang, Chen and Xing (2006), OpenAP #109: the coskewness of daily log excess returns with the log excess market return
    # over the 12 months ending with month t, keeping stocks within 5 days of the month's largest day count, as OpenAP's CoskewACX.py
    # (mkt = log(1 + mktrf + rf) - log(1 + rf)). SignalDoc filter exchcd == 1 (NYSE), from Morningstar's security exchange id; shrcd <= 11
    # holds for SPY's constituents. QC adjusted daily closes from 2008-04 and QC's FamaFrench daily factors.
    # Common construction (batch 10, daily signals): SPY's constituents from the ETF-constituents listing (members from the listing, as
    # some rows lack weights); daily bars of every constituent from QC's US Equities, each bar on its session date; Fama-French daily
    # factors from QC's FamaFrench dataset where used (each row stamped at the midnight after its session; recent months are QC's
    # estimates); a month's values use that month's sessions and are known at its last close. Cross-sectional sorts use only that
    # month's constituents. Formation per SignalDoc.csv's portfolio period and start month (Ringo, Nov 10): ranked at the close of each
    # formation month's last session among its constituents with a value, held until the next formation for stocks that stay.
    started = time.time()
    end = pd.Timestamp(research.end)
    listing = qb.universe_history(qb.add_universe(qb.universe.etf(research.spy)), research.start, research.end, flatten=True)
    membership = listing.assign(listed=True)["listed"].unstack("symbol", fill_value=False)
    membership = membership[~membership.index.duplicated(keep="last")].sort_index()
    del listing
    wanted = set(membership.columns)
    first = pd.Timestamp(2008, 5, 1)
    spy = qb.history(research.spy, first - timedelta(days=40), research.end, Resolution.DAILY, fill_forward=False)
    sessions = pd.DatetimeIndex(sorted(set((pd.DatetimeIndex(spy.index.get_level_values("time")) - pd.Timedelta(nanoseconds=1)).normalize())))
    months = np.asarray(sessions.year * 12 + sessions.month)
    is_month_end = np.r_[months[1:] != months[:-1], False] & (sessions >= first)
    panel_months, stamps = months[is_month_end], sessions[is_month_end] + pd.Timedelta(days=1)
    symbols = pd.Index(sorted(wanted, key=str))
    current = pd.DataFrame(membership.reindex(stamps, method="ffill").reindex(columns=symbols).astype(float).fillna(0).to_numpy() > 0, index=panel_months, columns=symbols)
    def wide(bars, column):
        day = (pd.DatetimeIndex(bars.index.get_level_values("time")) - pd.Timedelta(nanoseconds=1)).normalize()
        frame = pd.DataFrame({"day": day, "symbol": bars.index.get_level_values("symbol"), "x": bars[column].to_numpy()})
        return frame.drop_duplicates(["day", "symbol"], keep="last").pivot(index="day", columns="symbol", values="x").reindex(columns=symbols).sort_index()
    def to_panel(series):
        # a (symbol, month) Series as a month x symbol frame on the panel
        return series.unstack(0).reindex(index=panel_months, columns=symbols)
    bars = qb.history(list(wanted), first - timedelta(days=40), research.end, Resolution.DAILY, fill_forward=False)
    close = wide(bars, "close")  # adjusted daily closes
    del bars
    gc.collect()
    GC.Collect()
    dret = close / close.shift(1) - 1  # daily total return over the previous session in the data
    print(f"daily bars for {len(symbols)} symbols, {len(close)} sessions, in {time.time() - started:.0f} s")
    ff = qb.history(qb.add_data(FamaFrench, "FF", Resolution.DAILY).symbol, first - timedelta(days=40), research.end, Resolution.DAILY)
    ff.index = (pd.DatetimeIndex(ff.index.get_level_values("time")) - pd.Timedelta(nanoseconds=1)).normalize()  # its session
    ff = ff[~ff.index.duplicated(keep="last")].reindex(close.index)
    rf, mktrf, smb, hml = ff["riskfreerate"], ff["marketexcessreturn"], ff["smb"], ff["hml"]
    # Coskewness of daily log excess returns with the log excess market return over the 12 months ending with month t (each month m
    # collects the days from the month after m - 12 through m), dropping stocks with more than 5 fewer days than the month's largest
    # count (OpenAP's CoskewACX.py): E[r~ m~^2] / (sqrt(E[r~^2]) E[m~^2]), r~ and m~ demeaned over the window
    logx = np.log1p(dret).sub(np.log1p(rf), axis=0)
    mlog = np.log1p(mktrf + rf) - np.log1p(rf)
    r = logx.where(logx.notna() & mlog.notna().to_numpy()[:, None])
    m = pd.DataFrame(np.repeat(mlog.to_numpy()[:, None], r.shape[1], axis=1), index=r.index, columns=r.columns).where(r.notna())
    month_key = r.index.year * 12 + r.index.month
    parts = {"n": r.notna().astype(float), "r": r, "m": m, "rm": r * m, "mm": m ** 2, "rr": r ** 2, "rmm": r * m ** 2}
    monthly_sums = {k: v.groupby(month_key).sum(min_count=1).reindex(panel_months) for k, v in parts.items()}
    W = {k: v.fillna(0).rolling(12, min_periods=12).sum() for k, v in monthly_sums.items()}
    nobs = W["n"]
    a, b = W["r"] / nobs, W["m"] / nobs
    e_rmm = W["rmm"] / nobs - 2 * b * W["rm"] / nobs - a * W["mm"] / nobs + 2 * a * b ** 2
    e_rr = W["rr"] / nobs - a ** 2
    e_mm = W["mm"] / nobs - b ** 2
    coskew = e_rmm / (np.sqrt(e_rr) * e_mm)
    coskew = coskew.where((nobs > 0) & (nobs.max(axis=1).to_numpy()[:, None] - nobs <= 5))
    print(f"first full 12-month window stamped {stamps[11]:%Y-%m-%d}")
    # The signal (OpenAP's code)
    fields = {"exchange": "security_reference.exchange_id"}
    universe = qb.add_universe(lambda fundamentals: [f.symbol for f in fundamentals if f.symbol in wanted])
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
            rows += [[month, f.symbol, f.security_reference.exchange_id] for f in latest if f.symbol in wanted]
    exchange = pd.DataFrame(rows, columns=["month", "symbol", "exchange"]).drop_duplicates(["month", "symbol"], keep="last").set_index(["month", "symbol"])["exchange"].unstack("symbol").reindex(index=panel_months, columns=symbols)
    signal = coskew.where(exchange == "NYSE")  # SignalDoc filter exchcd == 1: NYSE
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
