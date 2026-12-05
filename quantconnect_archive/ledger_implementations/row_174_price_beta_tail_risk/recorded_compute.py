# Archived reference snippet; not a standalone algorithm.
import gc
import time
from System import GC

def compute():
    # BetaTailRisk, Kelly and Jiang (2014), OpenAP #121: the slope of a rolling 120-month regression (at least 72) of the monthly return on
    # the tail risk factor tailex, as OpenAP's BetaTailRisk.py. tailex from daily returns pooled over each month's SPY constituents (OpenAP:
    # all CRSP stocks), so it starts with the listing in 2009 and the first betas come 72 months later. Monthly returns from QC adjusted
    # month-end closes. SignalDoc filter abs(prc) > 5 on QC raw month-end closes; shrcd <= 11 holds for SPY's constituents.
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
    first = pd.Timestamp(2009, 6, 1)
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
    month_key = close.index.year * 12 + close.index.month
    mclose = close.groupby(month_key).last().reindex(panel_months)  # month-end adjusted close
    mret = mclose / mclose.shift(1) - 1  # monthly total return
    raw = qb.history(list(wanted), first - timedelta(days=40), research.end, Resolution.DAILY, fill_forward=False, data_normalization_mode=DataNormalizationMode.RAW)
    price = wide(raw, "close").groupby(month_key).last().reindex(panel_months)  # raw month-end close
    del raw
    # Tail risk factor (OpenAP's BetaTailRisk.py part 1): each month, the 5th percentile (lower interpolation) of all daily returns pooled
    # over that month's constituents and sessions; tailex = the mean of log(ret / p5) over the daily returns at or below it. Months
    # start with the first full month of the constituents listing (OpenAP: all CRSP stocks from 1926).
    listed = membership.reindex(close.index, method="ffill").reindex(columns=symbols).astype(float).fillna(0).to_numpy() > 0
    pooled = dret.where(listed)
    day_key = np.asarray(close.index.year * 12 + close.index.month)
    first_listed = membership.index[0]
    pooled_values = pooled.to_numpy()
    tail = {}
    for key in np.unique(day_key):
        rows_in = day_key == key
        if close.index[rows_in][0] < first_listed:
            continue  # a month before or straddling the start of the listing
        x = pooled_values[rows_in].ravel()
        x = x[np.isfinite(x)]
        if len(x) == 0:
            continue
        p5 = np.quantile(x, 0.05, method="lower")
        tail[key] = float(np.mean(np.log(x[x <= p5] / p5)))
    tailex = pd.Series(tail).reindex(panel_months)
    print(f"tailex for {int(tailex.notna().sum())} months, from {(tailex.first_valid_index() - 1) // 12}-{(tailex.first_valid_index() - 1) % 12 + 1:02d}")
    # BetaTailRisk (part 2): the slope of a rolling 120-month regression (at least 72 months) of the monthly return on tailex with an intercept
    y = mret.where(np.broadcast_to(tailex.notna().to_numpy()[:, None], mret.shape))
    x = pd.DataFrame(np.repeat(tailex.to_numpy()[:, None], y.shape[1], axis=1), index=y.index, columns=y.columns).where(y.notna())
    parts = {"n": y.notna().astype(float), "x": x, "y": y, "xx": x ** 2, "xy": x * y}
    W = {k: v.fillna(0).rolling(120, min_periods=1).sum() for k, v in parts.items()}
    n = W["n"]
    beta = ((W["xy"] - W["x"] * W["y"] / n) / (W["xx"] - W["x"] ** 2 / n)).where(n >= 72)
    # The signal (OpenAP's code)
    signal = beta.where(price > 5)  # SignalDoc filter abs(prc) > 5
    signal = signal.replace([np.inf, -np.inf], np.nan)
    # Formation: SignalDoc portfolio period 12 months, start month 12; sign +1
    month_of_year = (panel_months - 1) % 12 + 1
    formed = (1 * signal)[np.isin(month_of_year, sorted({(12 - 1 + k * 12) % 12 + 1 for k in range(13)}))]
    formed.index = stamps[np.isin(month_of_year, sorted({(12 - 1 + k * 12) % 12 + 1 for k in range(13)}))]
    members = membership.reindex(formed.index, method="ffill").reindex(columns=formed.columns).astype(float).fillna(0) > 0
    formed = formed.where(members)
    counts = formed.notna().sum(axis=1)
    ranked = formed.rank(axis=1, pct=True) - 0.5
    values = ranked.reindex(membership.index, method="ffill").reindex(columns=membership.columns).where(membership)
    print(f"{int((counts > 0).sum())} formations with values, from {counts[counts > 0].index[0]:%Y-%m-%d}; constituents with a value per formation: median {counts[counts > 0].median():.0f}, min {counts[counts > 0].min()}; total time {time.time() - started:.0f} s")
    return values
