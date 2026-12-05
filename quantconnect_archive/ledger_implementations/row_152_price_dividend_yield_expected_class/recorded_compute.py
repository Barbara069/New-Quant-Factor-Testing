# Archived reference snippet; not a standalone algorithm.
import gc
import time
from System import GC

def compute():
    # DivYieldST, Litzenberger and Ramaswamy (1979), OpenAP #30: the expected dividend yield class, as OpenAP's DivYieldST.py: Edy1 = the
    # dividend paid (by ex-date month) 2 months back over the month-end price, for stocks with a dividend in the last 12 months; 0 if
    # Edy1 = 0, else its tercile 1-3 among positive values. QC's Dividend history does not mark specials or payment frequency, so every
    # distribution counts and all payers use the 2-month lag (OpenAP: ordinary dividends only, 5 or 11 months for semiannual or annual
    # payers). Raw month-end closes from QC. SignalDoc gives no portfolio period or start month: OpenAP's defaults, monthly from June.
    # Discrete: long the stocks in the top class (3), short those in class 0, equal weight within each leg.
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
    first = pd.Timestamp(2008, 6, 1)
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
    # Dividends from QC's US Equity Security Master (Dividend history, each row on its ex-date at midnight, the amount per share unadjusted),
    # summed by ex-date month (OpenAP: CRSP distributions with distcd 1-2-x and frequency code 3, 4 or 5, also by ex-date month)
    dividends = qb.history(Dividend, list(wanted), first - timedelta(days=40), research.end)
    ex_day = pd.DatetimeIndex(dividends.index.get_level_values("time"))
    by_month = dividends["distribution"].groupby([dividends.index.get_level_values("symbol"), np.asarray(ex_day.year * 12 + ex_day.month)]).sum()
    listed_month = price.notna()  # a stock-month row exists when the stock has a raw close that month
    divamt = to_panel(by_month).fillna(0).where(listed_month)
    div12 = divamt.rolling(12, min_periods=1).sum()  # dividends over the last 12 months, the current one included
    print(f"{len(dividends)} dividend rows for {dividends.index.get_level_values('symbol').nunique()} symbols")
    # Ediv1 = the dividend 2 months back, all dividends treated as quarterly (QC has no CRSP frequency code; OpenAP uses 5 months back for
    # semiannual and 11 for annual payers); Edy1 = Ediv1 / abs(prc); kept if div12 > 0
    edy1 = (divamt.shift(2) / price).where(div12 > 0)
    # DivYieldST: terciles 1-3 of positive Edy1 among that month's constituents (OpenAP: among all CRSP stocks), 0 where Edy1 = 0
    positive = edy1.where((edy1 > 0) & current)
    tercile = positive.apply(lambda row: pd.qcut(row, 3, labels=False, duplicates="drop") + 1 if row.notna().sum() >= 3 else row * np.nan, axis=1)
    divyield = tercile.mask(edy1 == 0, 0.0)
    # The signal (OpenAP's code)
    signal = divyield
    signal = signal.replace([np.inf, -np.inf], np.nan)
    # Formation: SignalDoc portfolio period 1 month, start month 6; sign +1
    month_of_year = (panel_months - 1) % 12 + 1
    formed = (1 * signal)[np.isin(month_of_year, sorted({(6 - 1 + k * 1) % 12 + 1 for k in range(13)}))]
    formed.index = stamps[np.isin(month_of_year, sorted({(6 - 1 + k * 1) % 12 + 1 for k in range(13)}))]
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
