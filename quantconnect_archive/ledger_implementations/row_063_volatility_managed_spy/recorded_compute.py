# Archived reference snippet; not a standalone algorithm.
def compute():
    # Volatility-managed portfolios, Moreira and Muir (2017), "Volatility-Managed Portfolios", Journal of Finance 72(4): hold the
    # market next month in proportion to c / sigma^2_t, where sigma^2_t is last month's realized variance of daily returns, the
    # sum of squared deviations of the month's daily returns from their mean. Target: SPY, standing in for the market factor.
    # The source sets the constant c on the full sample so the managed and unmanaged portfolios have the same volatility; here c
    # is the average realized variance of all months so far, which uses no later data (a constant scale changes no t-stat).
    # Formed at the close of each month's last session (stamped at the midnight after) and held through the next month.
    closes = qb.history(research.spy, research.start - timedelta(days=45), research.end, Resolution.DAILY, fill_forward=False)["close"].droplevel("symbol")
    closes.index = (pd.DatetimeIndex(closes.index) - pd.Timedelta(nanoseconds=1)).normalize()
    closes = closes[~closes.index.duplicated(keep="last")].sort_index()
    returns = closes.pct_change().dropna()
    sessions = returns.index
    months = np.asarray(sessions.year * 12 + sessions.month)
    # A month's last session is known to be one once the next session is in a new month; the latest month isn't over
    month_ends = sessions[np.r_[months[1:] != months[:-1], False]]
    realized = returns.groupby(months).apply(lambda r: float(((r - r.mean()) ** 2).sum()))
    realized = pd.Series(realized.loc[np.asarray(month_ends.year * 12 + month_ends.month)].to_numpy(), index=month_ends)
    realized = realized.iloc[1:]   # the first month of the request is partial
    weight = realized.expanding().mean() / realized
    weight.index = weight.index + pd.Timedelta(days=1)
    print(f"{len(weight)} months from {weight.index[0]:%Y-%m-%d}; weight median {weight.median():.2f}, 5th-95th percentile {weight.quantile(0.05):.2f}-{weight.quantile(0.95):.2f}")
    return pd.DataFrame({research.spy: weight})
