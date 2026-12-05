# Archived reference snippet; not a standalone algorithm.
def compute():
    # Halloween indicator, Bouman and Jacobsen (2002), "The Halloween Indicator, 'Sell in May and Go Away': Another Puzzle",
    # American Economic Review 92(5): stock returns are higher from November through April than from May through October, and
    # the source's strategy holds the market from November to April and is out from May to October.
    # Target: SPY. Value: 1 for November-April, 0 for May-October, one row per calendar month stamped at the midnight that
    # starts it (the calendar fixes it in advance), so each month's position is held from its first open to the next month's.
    months = pd.date_range(pd.Timestamp(research.start).normalize().replace(day=1), pd.Timestamp(research.end), freq="MS")
    values = pd.Series(np.where(months.month.isin([11, 12, 1, 2, 3, 4]), 1.0, 0.0), index=months)
    return pd.DataFrame({research.spy: values})
