# Archived reference snippet; not a standalone algorithm.
def compute():
    # Fan, Fernandez-Perez, Fuertes and Miffre (2020), "Speculative Pressure", Journal of Futures Markets 40(4), commodity portfolio:
    # SP = the average over the past 52 weeks of (L - S) / (L + S), with L and S the non-commercial (speculator) long and short open
    # interest in the CFTC's legacy Commitments of Traders report. Each month end the SP values are standardized across the commodities,
    # z = (SP - mean) / standard deviation, and weighted z / sum|z| (50% long, 50% short), held for a month. Targets: commodity ETFs
    # standing in for the futures, each with its CFTC market: GLD gold 088691, SLV silver 084691, USO WTI crude 067651, UNG natural gas
    # 023651, UGA RBOB gasoline 111659, CPER copper 085692, PPLT platinum 076651, PALL palladium 075651, CORN corn 002602, WEAT wheat
    # 001602, SOYB soybeans 005602, CANE sugar No. 11 080732. A report counts from its release, which QC stamps at 15:30 New York time.
    # The 52-week average uses the reports released in the 364 days to the month's last close, at least 26 of them. A commodity is
    # held once its ETF trades. The value is N x z / sum|z|, so the test's equal share per target gives each the paper's weight; at
    # least 3 commodities. Formed at the close of each month's last session (SPY's exchange calendar), stamped at the midnight after it.
    markets = {"GLD": "088691", "SLV": "084691", "USO": "067651", "UNG": "023651", "UGA": "111659", "CPER": "085692",
               "PPLT": "076651", "PALL": "075651", "CORN": "002602", "WEAT": "001602", "SOYB": "005602", "CANE": "080732"}
    etfs = {ticker: qb.add_equity(ticker, Resolution.DAILY).symbol for ticker in markets}
    closes = qb.history(list(etfs.values()), research.start - timedelta(days=45), research.end, Resolution.DAILY, fill_forward=False)["close"].unstack("symbol")
    closes.index = (pd.DatetimeIndex(closes.index) - pd.Timedelta(nanoseconds=1)).normalize()
    closes = closes[~closes.index.duplicated(keep="last")].sort_index().reindex(columns=list(etfs.values()))
    hours = qb.securities[research.spy].exchange.hours
    days = pd.date_range(closes.index[0], closes.index[-1] + pd.offsets.MonthEnd(0), freq="D")
    open_days = pd.DatetimeIndex([day for day in days if hours.is_date_open(day.to_pydatetime())])
    month_ends = open_days.to_series().groupby(open_days.to_period("M")).max()
    month_ends = pd.DatetimeIndex(month_ends[month_ends <= closes.index[-1]].to_numpy())
    trades = closes.groupby(closes.index.to_period("M")).last().reindex(month_ends.to_period("M")).notna().set_axis(month_ends)
    pressure = pd.DataFrame(np.nan, index=month_ends, columns=list(etfs.values()))
    for ticker, code in markets.items():
        report = qb.add_data(CFTCLegacy, code, Resolution.DAILY).symbol
        reports = qb.history(CFTCLegacy, report, research.start - timedelta(days=430), research.end, Resolution.DAILY, fill_forward=False).droplevel("symbol")
        reports = reports[~reports.index.duplicated(keep="last")].sort_index()
        ratio = (reports["noncommerciallong"] - reports["noncommercialshort"]) / (reports["noncommerciallong"] + reports["noncommercialshort"])
        released = pd.DatetimeIndex(ratio.index)
        for month_end in month_ends:
            close = month_end + pd.Timedelta(hours=16)
            window = ratio[(released > close - pd.Timedelta(days=364)) & (released <= close)].dropna()
            if len(window) >= 26:
                pressure.loc[month_end, etfs[ticker]] = window.mean()
    pressure = pressure.where(trades)
    count = pressure.notna().sum(axis=1)
    z = pressure.sub(pressure.mean(axis=1), axis=0).div(pressure.std(axis=1), axis=0)
    values = z.div(z.abs().sum(axis=1), axis=0).mul(count, axis=0)[count >= 3]
    values.index = values.index + pd.Timedelta(days=1)
    print(f"{len(values)} months from {values.index[0]:%Y-%m-%d}; commodities per month {count[count >= 3].min()}-{count.max()}")
    return values
