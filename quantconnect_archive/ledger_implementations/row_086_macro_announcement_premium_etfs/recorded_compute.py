# Archived reference snippet; not a standalone algorithm.
def compute():
    # Savor and Wilson (2013), "How Much Do Investors Care About Macroeconomic Risk? Evidence from Scheduled Economic Announcements",
    # Journal of Financial and Quantitative Analysis 48(2): the stock market and long-term Treasuries earn much higher returns on days
    # of scheduled inflation, employment and FOMC announcements (inflation is the PPI from February 1971, dropping the CPI; unscheduled
    # FOMC meetings excluded). Targets: SPY and the Treasury ETFs nearest the paper's 5-, 10-, 20- and 30-year bonds (IEI, IEF, TLH,
    # TLT); the paper finds the 1-year note's return lower on these days, so SHY is not a target. Announcements: the BLS releases of the
    # Producer Price Index (PPI) and Current Employment Statistics (CES, the Employment Situation), from QC's BLS dataset, which stamps
    # each release at its publication time (08:30 New York) from February 2000; FOMC rate decisions from EODHDEconomicEvents
    # (fed_interest_rate_decision, from 2019; no allowed dataset lists FOMC meetings before 2019), counted only when listed by the
    # midnight that starts the decision day, which leaves out unscheduled meetings as the paper does. Value: 1 on an announcement session,
    # 0 otherwise, from the first session of February 2000. A BLS release's 1 is stamped at its 08:30 publication time, so the position
    # runs from that session's open; an FOMC decision's 1 is stamped at the midnight that starts its session; every other session's 0 is
    # stamped at the midnight that starts it. A release on a day the market is closed has no announcement session.
    hours = qb.securities[research.spy].exchange.hours
    end = pd.Timestamp(research.end)
    first = max(pd.Timestamp(research.start), pd.Timestamp(2000, 2, 1))
    days = pd.date_range(first, end.normalize(), freq="D")
    sessions = pd.DatetimeIndex([day for day in days if hours.is_date_open(day.to_pydatetime())])
    sessions = sessions[sessions <= end]
    releases, counts = [], {}
    for survey, ticker in [(BLSEconomicSurveysPpi, "PPI"), (BLSEconomicSurveysCes, "CES")]:
        symbol = qb.add_data(survey, ticker, Resolution.DAILY).symbol
        history = qb.history(symbol, datetime(2000, 1, 1), research.end, Resolution.DAILY)
        times = pd.DatetimeIndex(history.index.get_level_values("time")) if len(history) else pd.DatetimeIndex([])
        times = times[(times >= first) & (times <= end)]
        counts[ticker] = (len(times), int((~times.normalize().isin(sessions)).sum()))
        releases += list(times[times.normalize().isin(sessions)])
    releases = pd.DatetimeIndex(sorted(set(releases)))
    decisions, unscheduled = pd.DatetimeIndex([]), []
    if end > pd.Timestamp(2018, 12, 1):
        events_symbol = qb.add_data(EODHDEconomicEvents, Country.UNITED_STATES, Resolution.DAILY).symbol
        listings = []
        for point in qb.history[EODHDEconomicEvents](events_symbol, datetime(2018, 12, 1), research.end, Resolution.DAILY):
            stamp = pd.Timestamp(point.end_time).tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
            for event in point:
                if event.event_type == "fed_interest_rate_decision":
                    day = pd.Timestamp(event.event_time).tz_localize("UTC").tz_convert("America/New_York").normalize().tz_localize(None)
                    listings.append((day, stamp))
        if listings:
            listings = pd.DataFrame(listings, columns=["day", "stamp"])
            first_listed = listings.groupby("day")["stamp"].min()
            listed_ahead = first_listed <= pd.to_datetime(first_listed.index.to_series())
            unscheduled = [f"{day:%Y-%m-%d}" for day in first_listed.index[~listed_ahead.to_numpy()]]
            decisions = pd.DatetimeIndex(first_listed.index[listed_ahead.to_numpy()])
            decisions = decisions[decisions.isin(sessions)]
    daily = pd.Series(0.0, index=sessions)
    daily[daily.index.isin(decisions)] = 1.0
    series = pd.concat([daily, pd.Series(1.0, index=releases)]).sort_index()
    targets = [research.spy] + [qb.add_equity(ticker, Resolution.DAILY).symbol for ticker in ["IEI", "IEF", "TLH", "TLT"]]
    values = pd.DataFrame({target: series for target in targets})
    announcement_days = pd.DatetimeIndex(releases.normalize()).union(decisions)
    print(f"{len(sessions)} sessions from {sessions[0]:%Y-%m-%d}; releases (count, on closed days) {counts}; FOMC decisions counted {len(decisions)}, listed only on the day {unscheduled}; announcement sessions {len(announcement_days)}, per year {pd.Series(announcement_days.year).value_counts().sort_index().to_dict()}")
    return values
