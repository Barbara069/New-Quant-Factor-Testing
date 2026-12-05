# Archived reference snippet; not a standalone algorithm.
import gc
import time
from System import GC

def compute():
    # TrendFactor, Han, Zhou and Zhu (2016), OpenAP #1: the sum of each normalized moving average of split-adjusted daily closes (3 to
    # 1000 days) times the mean of its slope from monthly cross-sectional regressions of next-month returns on those averages over the past
    # 12 months, as OpenAP's TrendFactor.py. Regressions over each month's SPY constituents (OpenAP: all CRSP stocks passing the filters
    # below), so slopes start with the listing in 2009. QC split-adjusted daily closes from 2005-01; monthly returns from QC adjusted
    # month-end closes; the price filter (abs(prc) >= 5) on QC raw month-end closes.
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
    # Moving averages (OpenAP's TrendFactor.py step 1): per stock, the mean split-adjusted close over its last L trading days (at least
    # 1) for L in 3, 5, 10, 20, 50, 100, 200, 400, 600, 800 and 1000, taken at its last trading day of each month and divided by that
    # day's split-adjusted close. Split-adjusted daily closes from 2005-01, so the 1000-day averages are full by 2009.
    split = qb.history(list(wanted), pd.Timestamp(2005, 1, 1), research.end, Resolution.DAILY, fill_forward=False, data_normalization_mode=DataNormalizationMode.SPLIT_ADJUSTED)
    P = wide(split, "close")  # split-adjusted daily closes (CRSP abs(prc) / cfacpr)
    del split
    lag_lengths = [3, 5, 10, 20, 50, 100, 200, 400, 600, 800, 1000]
    A_cols = {L: {} for L in lag_lengths}
    for symbol in symbols:
        s = P[symbol].dropna()
        if s.empty:
            continue
        keys = np.asarray(s.index.year * 12 + s.index.month)
        month_last = np.r_[keys[1:] != keys[:-1], True]
        for L in lag_lengths:
            A_cols[L][symbol] = pd.Series((s.rolling(L, min_periods=1).mean() / s).to_numpy()[month_last], index=keys[month_last])
    A = {L: pd.DataFrame(A_cols[L]).reindex(index=panel_months, columns=symbols) for L in lag_lengths}
    del P, A_cols
    print(f"moving averages done, {time.time() - started:.0f} s")
    # Step 2: each month t, a cross-sectional OLS with an intercept of the month t+1 return on the 11 normalized averages, among month t's
    # constituents with a raw month-end price of 5 or more (OpenAP: CRSP stocks on NYSE, AMEX or Nasdaq, share codes 10-11, price of 5 or
    # more and size above the NYSE 10th percentile; that size cut is left out, as it removes few or no S&P 500 stocks). The month t
    # slopes are known at the close of month t+1. EBeta at t = the mean slope over months t-12 to t-1 (at least one); TrendFactor =
    # sum over L of EBeta_L x A_L, all 11 needed, for stocks in the regression sample's filter.
    eligible = current.to_numpy() & (price.to_numpy() >= 5)
    A_stack = np.stack([A[L].to_numpy() for L in lag_lengths], axis=-1)
    next_ret = mret.shift(-1).to_numpy()  # the month t+1 return
    slopes = np.full((len(panel_months), len(lag_lengths)), np.nan)
    for i in range(len(panel_months)):
        ok = eligible[i] & np.isfinite(A_stack[i]).all(axis=1) & np.isfinite(next_ret[i])
        if ok.sum() <= len(lag_lengths) + 1:
            continue
        X = np.column_stack([np.ones(int(ok.sum())), A_stack[i][ok]])
        slopes[i] = np.linalg.lstsq(X, next_ret[i][ok], rcond=None)[0][1:]
    slopes = pd.DataFrame(slopes, index=panel_months, columns=lag_lengths)
    ebeta = slopes.shift(1).rolling(12, min_periods=1).mean()
    print(f"cross-sectional regressions in {int(slopes.notna().all(axis=1).sum())} months, from {(slopes.dropna().index[0] - 1) // 12}-{(slopes.dropna().index[0] - 1) % 12 + 1:02d}")
    trend = sum(A[L].mul(ebeta[L], axis=0) for L in lag_lengths)  # NaN if any average or slope is missing
    # The signal (OpenAP's code)
    signal = trend.where(price >= 5)  # OpenAP filter abs(prc) >= 5, set at the signal stage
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
