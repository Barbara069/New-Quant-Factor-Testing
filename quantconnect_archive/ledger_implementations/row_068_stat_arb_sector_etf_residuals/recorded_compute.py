# Archived reference snippet; not a standalone algorithm.
from numpy.lib.stride_tricks import sliding_window_view

def compute():
    # Avellaneda and Lee (2010), "Statistical arbitrage in the U.S. equities market", Quantitative Finance 10(7), the ETF strategy.
    # Pairs: each stock against its sector ETF, here the SPDR sector ETF that holds it on each date (the 11 Select Sector SPDRs'
    # constituents universes, from mid-2009; a stock in two is paired with the one where its weight is larger), standing in for the
    # paper's 15 sector ETFs. Each day, over the past 60 sessions of close-to-close returns: regress the stock's returns on the ETF's,
    # R_S = b0 + beta R_I + e; X_k = the cumulative residuals (k = 1..60, so X_60 = 0); fit X_(k+1) = a + b X_k + z. Then
    # kappa = -252 ln b, m = a / (1 - b), sigma_eq = sqrt(Var(z) / (1 - b^2)), and the s-score s = -(m - average m) / sigma_eq, the
    # paper's centering of m across stocks (the average over the stocks whose fit has 0 < b < 1). The value is -s, so a higher value
    # means a longer pair (long $1 of the stock, short beta dollars of the ETF); the hedge ratio is beta. The paper trades only while
    # kappa > 252/30. Each value is stamped at the midnight after the session whose close it uses, with that session's members.
    tickers = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY", "XLRE", "XLC"]
    etfs = [qb.add_equity(ticker, Resolution.DAILY).symbol for ticker in tickers]
    weights = []
    for etf in etfs:
        members = qb.universe_history(qb.add_universe(qb.universe.etf(etf)), research.start, research.end, flatten=True)
        if len(members):
            frame = members["weight"].reset_index()
            frame["etf"] = etf
            weights.append(frame)
    weights = pd.concat(weights)
    weights = weights[weights["symbol"].map(lambda symbol: symbol not in etfs)]
    # One ETF per stock and date: the one where its weight is largest
    weights = weights.sort_values("weight").drop_duplicates(["time", "symbol"], keep="last")
    # Each universe row lists the members of the session before its stamp; daily bars are stamped at their session's close
    weights["session"] = (pd.DatetimeIndex(weights["time"]) - pd.Timedelta(nanoseconds=1)).normalize()
    stocks = sorted(weights["symbol"].unique(), key=str)
    first_time = weights["time"].min()
    closes = qb.history(stocks + etfs, first_time - timedelta(days=120), research.end, Resolution.DAILY, fill_forward=False)["close"].unstack("symbol")
    closes.index = (pd.DatetimeIndex(closes.index) - pd.Timedelta(nanoseconds=1)).normalize()
    closes = closes[~closes.index.duplicated(keep="last")].sort_index()
    returns = closes.pct_change(fill_method=None)
    sessions = returns.index
    window = 60
    frames = []
    for (stock, etf), assigned in weights.groupby(["symbol", "etf"]):
        if stock not in returns.columns or etf not in returns.columns:
            continue
        rows = sessions.get_indexer(pd.DatetimeIndex(assigned["session"]))
        rows = rows[rows >= window]
        if not len(rows):
            continue
        stock_windows = sliding_window_view(returns[stock].to_numpy(), window)[rows - window + 1]
        etf_windows = sliding_window_view(returns[etf].to_numpy(), window)[rows - window + 1]
        complete = np.isfinite(stock_windows).all(axis=1) & np.isfinite(etf_windows).all(axis=1)
        rows, stock_windows, etf_windows = rows[complete], stock_windows[complete], etf_windows[complete]
        if not len(rows):
            continue
        etf_deviations = etf_windows - etf_windows.mean(axis=1, keepdims=True)
        beta = (etf_deviations * (stock_windows - stock_windows.mean(axis=1, keepdims=True))).sum(axis=1) / (etf_deviations ** 2).sum(axis=1)
        intercept = stock_windows.mean(axis=1) - beta * etf_windows.mean(axis=1)
        residuals = stock_windows - intercept[:, None] - beta[:, None] * etf_windows
        cumulative = residuals.cumsum(axis=1)
        x, y = cumulative[:, :-1], cumulative[:, 1:]
        x_deviations = x - x.mean(axis=1, keepdims=True)
        b = (x_deviations * (y - y.mean(axis=1, keepdims=True))).sum(axis=1) / (x_deviations ** 2).sum(axis=1)
        a = y.mean(axis=1) - b * x.mean(axis=1)
        z_variance = (y - a[:, None] - b[:, None] * x).var(axis=1)
        # Stamped at the midnight after the session whose close the value uses
        frames.append(pd.DataFrame({"time": sessions[rows] + pd.Timedelta(days=1), "a": stock, "b": etf, "beta": beta, "ar_a": a, "ar_b": b, "z_variance": z_variance}))
    fits = pd.concat(frames, ignore_index=True)
    reverting = (fits["ar_b"] > 0) & (fits["ar_b"] < 1)
    fits["m"] = (fits["ar_a"] / (1 - fits["ar_b"])).where(reverting)
    fits["sigma_eq"] = np.sqrt(fits["z_variance"] / (1 - fits["ar_b"] ** 2)).where(reverting)
    fits["kappa"] = (-252 * np.log(fits["ar_b"].where(reverting)))
    average_m = fits.groupby("time")["m"].transform("mean")
    score = -(fits["m"] - average_m) / fits["sigma_eq"]
    pairs = pd.DataFrame({"time": fits["time"], "a": fits["a"], "b": fits["b"], "value": -score, "hedge_ratio": fits["beta"], "kappa_ok": fits["kappa"] > 252 / 30})
    print(f"{len(pairs):,} pair-days from {pairs['time'].min():%Y-%m-%d}, {pairs['a'].nunique()} stocks; kappa above 252/30 on {pairs['kappa_ok'].mean():.0%}")
    return pairs.set_index(["time", "a", "b"])
