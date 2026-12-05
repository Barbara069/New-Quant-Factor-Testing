# Archived reference snippet; not a standalone algorithm.
import gc
import time
from System import GC

def compute():
    # PriceDelayRsq, Hou and Moskowitz (2005), OpenAP #86: 1 - R2 of the daily excess return on mktrf over R2 on mktrf and four of its
    # lags, from July of the previous year to June (at least 26 days), as OpenAP's ZZ2_PriceDelaySlope_PriceDelayRsq_PriceDelayTstat.py.
    # SignalDoc portfolio period 12, start month 7: formed at July's last close with the June value. QC adjusted daily closes from 2007-06
    # and QC's FamaFrench daily factors.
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
    first = pd.Timestamp(2007, 8, 1)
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
    # Each June: per stock, daily excess returns from July of the previous year to June (at least 26 days) regressed on mktrf alone and
    # on mktrf and its four lags, both with an intercept; PriceDelayRsq = 1 - R2(restricted) / R2(unrestricted) (OpenAP's
    # ZZ2_PriceDelaySlope_PriceDelayRsq_PriceDelayTstat.py, Table 2B one year daily). The value is known at June's last close.
    lags = pd.DataFrame({f"l{k}": mktrf.shift(k) for k in range(5)})  # l0 = mktrf, then lags 1 to 4 over the previous sessions
    excess = dret.sub(rf, axis=0)
    rows = excess.stack().rename("y").reset_index()
    rows.columns = ["day", "symbol", "y"]
    rows = rows.join(lags, on="day").dropna()
    shifted = rows["day"] + pd.DateOffset(months=6)
    rows["june"] = shifted.dt.year * 12 + 6  # July y-1 to June y -> June y
    codes, groups = pd.factorize(pd.MultiIndex.from_arrays([rows["symbol"], rows["june"]]))
    yv = rows["y"].to_numpy()
    def r_squared(columns):
        Z = np.column_stack([np.ones(len(rows))] + [rows[c].to_numpy() for c in columns])
        k = Z.shape[1]
        XtX = np.stack([np.stack([np.bincount(codes, Z[:, i] * Z[:, j], minlength=len(groups)) for j in range(k)], axis=-1) for i in range(k)], axis=1)
        Xty = np.stack([np.bincount(codes, Z[:, i] * yv, minlength=len(groups)) for i in range(k)], axis=1)
        beta = np.einsum("gij,gj->gi", np.linalg.pinv(XtX), Xty)
        resid = yv - np.einsum("ij,ij->i", Z, beta[codes])
        sse = np.bincount(codes, resid ** 2, minlength=len(groups))
        count = np.bincount(codes, minlength=len(groups))
        mean = np.bincount(codes, yv, minlength=len(groups)) / count
        sst = np.bincount(codes, (yv - mean[codes]) ** 2, minlength=len(groups))
        return 1 - sse / sst, count
    r2_restricted, count = r_squared(["l0"])
    r2_unrestricted, _ = r_squared(["l0", "l1", "l2", "l3", "l4"])
    delay = pd.Series(1 - r2_restricted / r2_unrestricted, index=groups)[count >= 26]
    annual = to_panel(delay).ffill(limit=11)  # the June value, carried to the July formation
    print(f"{len(delay)} stock-years with 26 or more days")
    # The signal (OpenAP's code)
    signal = annual
    signal = signal.replace([np.inf, -np.inf], np.nan)
    # Formation: SignalDoc portfolio period 12 months, start month 7; sign +1
    month_of_year = (panel_months - 1) % 12 + 1
    formed = (1 * signal)[np.isin(month_of_year, sorted({(7 - 1 + k * 12) % 12 + 1 for k in range(13)}))]
    formed.index = stamps[np.isin(month_of_year, sorted({(7 - 1 + k * 12) % 12 + 1 for k in range(13)}))]
    members = membership.reindex(formed.index, method="ffill").reindex(columns=formed.columns).astype(float).fillna(0) > 0
    formed = formed.where(members)
    counts = formed.notna().sum(axis=1)
    ranked = formed.rank(axis=1, pct=True) - 0.5
    values = ranked.reindex(membership.index, method="ffill").reindex(columns=membership.columns).where(membership)
    print(f"{int((counts > 0).sum())} formations with values, from {counts[counts > 0].index[0]:%Y-%m-%d}; constituents with a value per formation: median {counts[counts > 0].median():.0f}, min {counts[counts > 0].min()}; total time {time.time() - started:.0f} s")
    return values
