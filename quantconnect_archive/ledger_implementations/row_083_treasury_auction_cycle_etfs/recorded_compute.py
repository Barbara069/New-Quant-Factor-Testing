# Archived reference snippet; not a standalone algorithm.
def compute():
    # Lou, Yan and Zhang (2013), "Anticipated and Repeated Shocks in Liquid Markets", Review of Financial Studies 26(8): Treasury prices
    # fall in the 5 days before an auction and recover in the 5 days after (auction day 0 left out, since auctions are mid-day); the
    # source's strategy shorts before and goes long after. Targets: Treasury ETFs mapped to the auctioned maturity: SHY to the 2-year
    # note, IEI to the 5-year note, IEF to the 10-year note (the source's three) and TLT to the 30-year bond (an extension). Auction
    # dates: EODHDEconomicEvents for the US (from 2019), event types 2_year_note_auction, 5_year_note_auction, 10_year_note_auction and
    # 30_year_bond_auction, every listed auction (reopenings included); the event time (UTC) converted to New York gives the auction
    # date. Point in time: an auction counts from the first row that lists it (rows are stamped in UTC; they list auctions 2 to 9 days
    # ahead). The value is -1 on each of the 5 sessions before the auction (SPY's exchange calendar) and +1 on each of the 5 sessions
    # after, 0 otherwise; a session's value is stamped at the midnight that starts it, and a pre-auction value only once the auction
    # is listed by then.
    maturities = {"SHY": "2_year_note_auction", "IEI": "5_year_note_auction", "IEF": "10_year_note_auction", "TLT": "30_year_bond_auction"}
    events_symbol = qb.add_data(EODHDEconomicEvents, Country.UNITED_STATES, Resolution.DAILY).symbol
    listings = []
    history = qb.history[EODHDEconomicEvents](events_symbol, datetime(2018, 12, 1), research.end, Resolution.DAILY) if research.end > datetime(2018, 12, 1) else []
    for point in history:
        stamp = pd.Timestamp(point.end_time).tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
        for event in point:
            if event.event_type in maturities.values():
                day = pd.Timestamp(event.event_time).tz_localize("UTC").tz_convert("America/New_York").normalize().tz_localize(None)
                listings.append((event.event_type, day, stamp))
    listings = pd.DataFrame(listings, columns=["type", "auction_day", "stamp"])
    auctions = listings.groupby(["type", "auction_day"])["stamp"].min().reset_index()
    hours = qb.securities[research.spy].exchange.hours
    days = pd.date_range(datetime(2018, 11, 1), pd.Timestamp(research.end) + pd.Timedelta(days=15), freq="D")
    sessions = pd.DatetimeIndex([day for day in days if hours.is_date_open(day.to_pydatetime())])
    tested_sessions = sessions[(sessions >= pd.Timestamp(2019, 1, 1)) & (sessions <= pd.Timestamp(research.end))]
    values = pd.DataFrame(0.0, index=tested_sessions, columns=[qb.add_equity(ticker, Resolution.DAILY).symbol for ticker in maturities])
    for (ticker, event_type), column in zip(maturities.items(), values.columns):
        for _, auction in auctions[auctions["type"] == event_type].iterrows():
            position = sessions.searchsorted(auction["auction_day"])
            before = sessions[max(position - 5, 0):position]
            after = sessions[position + 1:position + 6] if position < len(sessions) and sessions[position] == auction["auction_day"] else sessions[position:position + 5]
            for session in before:
                if auction["stamp"] <= session and session in values.index:
                    values.loc[session, column] = -1.0
            for session in after:
                if auction["stamp"] <= session and session in values.index:
                    values.loc[session, column] = 1.0
    lead = (pd.to_datetime(auctions["auction_day"]) - pd.to_datetime(auctions["stamp"])).dt.total_seconds() / 86400
    print(f"{len(auctions)} auctions {auctions.groupby('type').size().to_dict()}, first {auctions['auction_day'].min()}; first listing {lead.min():.1f}-{lead.max():.1f} days ahead; sessions short {(values < 0).sum().to_dict()}, long {(values > 0).sum().to_dict()}")
    return values
