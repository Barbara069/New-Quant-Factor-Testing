# Archived reference snippet; not a standalone algorithm.
def compute():
    tickers = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY", "XLRE", "XLC"]
    symbols = [qb.add_equity(ticker, Resolution.DAILY).symbol for ticker in tickers]
    closes = qb.history(symbols, research.start - timedelta(days=400), research.end, Resolution.DAILY)["close"].unstack("symbol")
    # The last session of each month: the next session falls in another month
    months = closes.index.to_period("M")
    is_month_end = np.append(months[1:] != months[:-1], False)
    month_end_closes = closes[is_month_end]
    # Each month-end close as a fraction above its 10-month simple moving average of month-end closes
    return month_end_closes / month_end_closes.rolling(10).mean() - 1
