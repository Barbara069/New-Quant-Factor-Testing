# Archived reference snippet; not a standalone algorithm.
def compute():
    # January small-firm effect, Keim (1983), "Size-related anomalies and stock return seasonality: Further empirical evidence",
    # Journal of Financial Economics 12(1): the return of small firms over large firms is concentrated in January.
    # Target: the pair IWM (Russell 2000, small caps) against SPY (large caps), a dollar long IWM against a dollar short SPY.
    # Value: 1 in January, 0 in the other months, the position; one row per calendar month stamped at the midnight that starts
    # it (the calendar fixes it in advance), from the first whole month IWM trades.
    iwm = qb.add_equity("IWM", Resolution.DAILY).symbol
    bars = qb.history(iwm, research.start, research.end, Resolution.DAILY, fill_forward=False)
    first_bar = pd.Timestamp(bars.index.get_level_values("time").min())
    months = pd.date_range(first_bar.normalize().replace(day=1) + pd.offsets.MonthBegin(1), pd.Timestamp(research.end), freq="MS")
    pairs = pd.DataFrame({"time": months, "a": iwm, "b": research.spy, "value": np.where(months.month == 1, 1.0, 0.0), "hedge_ratio": 1.0})
    return pairs.set_index(["time", "a", "b"])
