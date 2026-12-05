# Archived reference snippet; not a standalone algorithm.
import gc
import time
from System import GC

def compute():
    # Beta, Fama and MacBeth (1973), OpenAP #114: the slope of the monthly excess return on the excess equal-weighted market return over
    # the last 60 months (at least 20), as OpenAP's Beta.py. CRSP's equal-weighted market (ewretd) is not in QC: the S&P 500 Equal Weight
    # ETF (RSP, from 2003) stands in. Monthly returns from QC adjusted month-end closes; monthly rf compounded from QC's FamaFrench daily
    # factors. Data from 2004-04.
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
    first = pd.Timestamp(2004, 5, 1)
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
    month_key = close.index.year * 12 + close.index.month
    mclose = close.groupby(month_key).last().reindex(panel_months)  # month-end adjusted close
    mret = mclose / mclose.shift(1) - 1  # monthly total return
    ffm = (1 + ff[["riskfreerate", "marketexcessreturn", "smb", "hml"]].assign(mkt=ff["marketexcessreturn"] + ff["riskfreerate"])).groupby(month_key).prod(min_count=1) - 1
    ffm = ffm.reindex(panel_months)
    rf_m, mkt_m, smb_m, hml_m = ffm["riskfreerate"], ffm["mkt"] - ffm["riskfreerate"], ffm["smb"], ffm["hml"]  # compounded from daily
    rsp = qb.history(qb.add_equity("RSP", Resolution.DAILY).symbol, first - timedelta(days=40), research.end, Resolution.DAILY, fill_forward=False)
    rsp_close = pd.Series(rsp["close"].to_numpy(), index=(pd.DatetimeIndex(rsp.index.get_level_values("time")) - pd.Timedelta(nanoseconds=1)).normalize())
    rsp_month = rsp_close.groupby(rsp_close.index.year * 12 + rsp_close.index.month).last().reindex(panel_months)
    ewretd = rsp_month / rsp_month.shift(1) - 1  # stand-in for CRSP's equal-weighted market return: the S&P 500 Equal Weight ETF
    # Rolling OLS of the monthly excess return on the excess equal-weighted market return over the last 60 months (at least 20)
    y = mret.sub(rf_m, axis=0)
    x = pd.DataFrame(np.repeat((ewretd - rf_m).to_numpy()[:, None], y.shape[1], axis=1), index=y.index, columns=y.columns).where(y.notna())
    y = y.where(x.notna())
    parts = {"n": y.notna().astype(float), "x": x, "y": y, "xx": x ** 2, "xy": x * y}
    W = {k: v.fillna(0).rolling(60, min_periods=1).sum() for k, v in parts.items()}
    n = W["n"]
    beta = ((W["xy"] - W["x"] * W["y"] / n) / (W["xx"] - W["x"] ** 2 / n)).where(n >= 20)
    # The signal (OpenAP's code)
    signal = beta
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
