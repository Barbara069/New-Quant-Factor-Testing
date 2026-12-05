# Archived reference snippet; not a standalone algorithm.
from dateutil.easter import easter

def compute():
    # Ariel (1990), "High Stock Returns before Holidays: Existence and Evidence on Possible Causes", Journal of Finance 45(5): the stock
    # market's return on the trading day before a market holiday is many times its return on other days. Target: SPY (the paper uses
    # CRSP's value- and equal-weighted indices). Holidays: the NYSE's regular holidays from their published rules (New Year's Day, not
    # moved when it falls on a Saturday; Martin Luther King Jr. Day from 1998; Washington's Birthday; Good Friday; Memorial Day;
    # Juneteenth from 2022; Independence Day; Labor Day; Thanksgiving; Christmas; a Saturday holiday closes the Friday before and a Sunday
    # holiday the Monday after), each counted where SPY's exchange calendar is closed. Unscheduled closures (2001-09-11 to 14, Hurricane
    # Sandy, national days of mourning) are not holidays and were not known in advance. Value: 1 on the last session before each
    # holiday, 0 on every other session. The holiday schedule is known in advance, so each session's value is stamped at the midnight
    # that starts it, and the position runs from that session's open to the next session's open.
    hours = qb.securities[research.spy].exchange.hours
    first, last = pd.Timestamp(research.start), pd.Timestamp(research.end).normalize()
    def nth_weekday(year, month, weekday, n):
        days = pd.date_range(pd.Timestamp(year, month, 1), pd.Timestamp(year, month, 1) + pd.offsets.MonthEnd(0), freq="D")
        return days[days.weekday == weekday][n]
    def observed(day, saturday_to_friday=True):
        if day.weekday() == 5:
            return day - pd.Timedelta(days=1) if saturday_to_friday else None
        return day + pd.Timedelta(days=1) if day.weekday() == 6 else day
    holidays = []
    for year in range(first.year, last.year + 2):
        days = [observed(pd.Timestamp(year, 1, 1), saturday_to_friday=False), nth_weekday(year, 2, 0, 2),
                pd.Timestamp(easter(year)) - pd.Timedelta(days=2), nth_weekday(year, 5, 0, -1), observed(pd.Timestamp(year, 7, 4)),
                nth_weekday(year, 9, 0, 0), nth_weekday(year, 11, 3, 3), observed(pd.Timestamp(year, 12, 25))]
        if year >= 1998:
            days.append(nth_weekday(year, 1, 0, 2))
        if year >= 2022:
            days.append(observed(pd.Timestamp(year, 6, 19)))
        holidays += [day for day in days if day is not None]
    days = pd.date_range(first - pd.Timedelta(days=10), last + pd.Timedelta(days=10), freq="D")
    open_flags = [hours.is_date_open(day.to_pydatetime()) for day in days]
    sessions = days[open_flags]
    holidays = pd.DatetimeIndex(sorted(set(holidays)))
    holidays = holidays[(holidays > sessions[0]) & (holidays < sessions[-1])]
    closed_holidays = holidays[~holidays.isin(sessions)]
    other_closures = [day for day, is_open in zip(days, open_flags) if not is_open and day.weekday() < 5 and day not in holidays]
    pre_holiday = sessions[sessions.searchsorted(closed_holidays) - 1]
    tested = sessions[(sessions >= first) & (sessions <= last)]
    values = pd.DataFrame(0.0, index=tested, columns=[research.spy])
    values.loc[values.index.isin(pre_holiday), research.spy] = 1.0
    print(f"{len(tested)} sessions, {int(values[research.spy].sum())} pre-holiday sessions; rule holidays the calendar keeps open: {[f'{d:%Y-%m-%d}' for d in holidays[holidays.isin(sessions)]]}; other weekday closures (not holidays): {[f'{d:%Y-%m-%d}' for d in other_closures]}")
    return values
