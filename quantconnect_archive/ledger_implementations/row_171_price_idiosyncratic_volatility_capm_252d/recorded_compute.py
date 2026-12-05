# Archived reference snippet; not a standalone algorithm.
import gc
import time
from System import GC

def compute():
    # IdioVolAHT, Ali, Hwang and Trombley (2003), OpenAP #110: the root mean squared error of a CAPM regression of the daily excess
    # return on mktrf over the stock's last 252 days with a return (at least 100), the month's last value, as OpenAP's ZZ2_IdioVolAHT.py.
    # SignalDoc portfolio period 36 months, which OpenAP's portfolio code turns into a June update each year (start month 6 + k x 36).
    # QC adjusted daily closes from 2008-02 and QC's FamaFrench daily factors.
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
    first = pd.Timestamp(2008, 3, 1)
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
    # Rolling CAPM regression over each stock's last 252 days with a return (at least 100): the root mean squared error with n - 2
    # degrees of freedom, the month's last value (OpenAP's ZZ2_IdioVolAHT.py: asreg ret mktrf, window 252, min 100, rmse)
    excess = dret.sub(rf, axis=0)
    rows = excess.stack().rename("y").reset_index()
    rows.columns = ["day", "symbol", "y"]
    rows["x"] = rows["day"].map(mktrf)
    rows = rows.dropna().sort_values(["symbol", "day"])
    rows["xx"], rows["yy"], rows["xy"] = rows["x"] ** 2, rows["y"] ** 2, rows["x"] * rows["y"]
    grouped = rows.groupby("symbol")
    cumulative = grouped[["x", "y", "xx", "yy", "xy"]].cumsum()
    window = cumulative - cumulative.groupby(rows["symbol"]).shift(252).fillna(0)
    n = np.minimum(grouped.cumcount() + 1, 252).astype(float)
    sxx = window["xx"] - window["x"] ** 2 / n
    syy = window["yy"] - window["y"] ** 2 / n
    sxy = window["xy"] - window["x"] * window["y"] / n
    rows["rmse"] = np.sqrt((syy - sxy ** 2 / sxx).clip(lower=0) / (n - 2)).where(n >= 100)
    rows["month"] = rows["day"].dt.year * 12 + rows["day"].dt.month
    last = rows.dropna(subset=["rmse"]).groupby(["symbol", "month"])["rmse"].last()
    print(f"{len(last)} stock-months")
    # The signal (OpenAP's code)
    signal = to_panel(last)
    signal = signal.replace([np.inf, -np.inf], np.nan)
    # Formation: SignalDoc portfolio period 36 months, start month 6; sign -1
    month_of_year = (panel_months - 1) % 12 + 1
    formed = (-1 * signal)[np.isin(month_of_year, sorted({(6 - 1 + k * 36) % 12 + 1 for k in range(13)}))]
    formed.index = stamps[np.isin(month_of_year, sorted({(6 - 1 + k * 36) % 12 + 1 for k in range(13)}))]
    members = membership.reindex(formed.index, method="ffill").reindex(columns=formed.columns).astype(float).fillna(0) > 0
    formed = formed.where(members)
    counts = formed.notna().sum(axis=1)
    ranked = formed.rank(axis=1, pct=True) - 0.5
    values = ranked.reindex(membership.index, method="ffill").reindex(columns=membership.columns).where(membership)
    print(f"{int((counts > 0).sum())} formations with values, from {counts[counts > 0].index[0]:%Y-%m-%d}; constituents with a value per formation: median {counts[counts > 0].median():.0f}, min {counts[counts > 0].min()}; total time {time.time() - started:.0f} s")
    return values
