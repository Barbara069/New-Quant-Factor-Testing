# Archived reference snippet; not a standalone algorithm.
import gc
from System import GC

def compute():
    # Hartzmark and Solomon (2013), "The Dividend Month Premium", Journal of Financial Economics 109(3): stocks predicted to pay a
    # dividend in a month, those that paid one 3, 6, 9 or 12 months earlier, earn abnormal returns that month; the long-short comparison
    # is long the predicted payers and short the stocks that paid a dividend in the past year but are not predicted to pay this month,
    # equally weighted (37 bp a month; OpenAP's DivSeason, citing the paper's Table 2B, codes this comparison and dates dividends by
    # their ex-date month). Targets: SPY's constituents at each formation (universe rows keep their stamps). Dividends: QC's dividend
    # events (the US Equity Security Master corporate actions behind the adjusted daily bars), by ex-date month. At the end of month
    # t-1, a member that paid in any of months t-12 to t-1 has a value: predicted if it paid in month t-3, t-6, t-9 or t-12, not
    # predicted otherwise; members with no dividend in the past year have none. QC's events carry no CRSP distribution codes, so special
    # cash dividends count as payments and monthly payers are predicted every month. Positions: +N/n_long for predicted members and
    # -N/n_short for the rest (N members with a value), so the test's equal share per target gives each leg $1, equally weighted. Formed
    # at the close of each month's last session (SPY's exchange calendar), stamped at the midnight after it, held through month t.
    # Correction run: the first run took members from rows with a weight and so skipped the 2011-12 formation.
    constituents = qb.universe_history(qb.add_universe(qb.universe.etf(research.spy)), research.start, research.end, flatten=True)
    # A member is any stock the row lists: QC's rows stamped 2011-12-31 to 2012-01-31 and 2019-04-03/04 list the members without
    # weights, so membership comes from the listing, not from a weight being present
    print(f"constituents rows without a weight: {int(constituents['weight'].isna().sum())} on {constituents['weight'].isna().groupby(level='time').any().sum()} stamps")
    membership = constituents.assign(listed=True)["listed"].unstack("symbol", fill_value=False)
    membership.index = (pd.DatetimeIndex(membership.index) - pd.Timedelta(nanoseconds=1)).normalize()
    membership = membership[~membership.index.duplicated(keep="last")].sort_index()
    del constituents
    gc.collect()
    GC.Collect()
    stocks = list(membership.columns)
    dividends = qb.history(Dividend, stocks, membership.index[0] - timedelta(days=400), research.end)
    events = dividends.reset_index()
    events = events[events["distribution"] > 0]
    events["month"] = pd.DatetimeIndex(events["time"]).to_period("M")
    hours = qb.securities[research.spy].exchange.hours
    days = pd.date_range(membership.index[0], pd.Timestamp(research.end).normalize(), freq="D")
    open_days = pd.DatetimeIndex([day for day in days if hours.is_date_open(day.to_pydatetime())])
    month_ends = open_days.to_series().groupby(open_days.to_period("M")).max()
    month_ends = month_ends[month_ends <= membership.index[-1]]
    months = pd.period_range(events["month"].min(), month_ends.index.max(), freq="M")
    paid = (pd.crosstab(events["month"], events["symbol"]) > 0).reindex(index=months, columns=stocks, fill_value=False)
    predicted = paid.shift(2, fill_value=False) | paid.shift(5, fill_value=False) | paid.shift(8, fill_value=False) | paid.shift(11, fill_value=False)
    recent = paid.astype(float).rolling(12, min_periods=12).max() > 0
    rows, skipped = {}, []
    for period, month_end in month_ends.items():
        members_on_day = membership.loc[membership.index <= month_end]
        if not len(members_on_day) or members_on_day.index[-1] < month_end - pd.Timedelta(days=7):
            skipped.append(f"{period}")
            continue
        members = members_on_day.iloc[-1]
        members = members[members].index
        eligible = recent.loc[period].reindex(members, fill_value=False)
        eligible = eligible[eligible].index
        is_predicted = predicted.loc[period].reindex(eligible, fill_value=False)
        n_long, n_short = int(is_predicted.sum()), int((~is_predicted).sum())
        if n_long == 0 or n_short == 0:
            skipped.append(f"{period} (one leg empty)")
            continue
        rows[month_end + pd.Timedelta(days=1)] = pd.Series(np.where(is_predicted, len(eligible) / n_long, -len(eligible) / n_short), index=eligible)
    values = pd.DataFrame(rows).T
    long_counts = (values > 0).sum(axis=1)
    print(f"{len(values)} months from {values.index[0]:%Y-%m-%d}; members with a value {values.notna().sum(axis=1).min()}-{values.notna().sum(axis=1).max()}; predicted {long_counts.min()}-{long_counts.max()}; {len(events)} dividend events from {events['time'].min():%Y-%m-%d}; skipped {skipped}")
    return values
