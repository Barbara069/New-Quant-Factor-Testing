# Archived reference snippet; not a standalone algorithm.
import gc
import time
from System import GC

def compute():
    # CompEquIss, Daniel and Titman (2006), OpenAP #62: composite equity issuance, the log growth of market value of equity
    # over 60 months minus the stock's 60-month buy-and-hold return, log(mve / l60.mve) - (index / l60.index - 1), as
    # OpenAP's CompEquIss.py builds it on its monthly panel (both 60-month-old values must exist). Price at or below $5 at
    # formation is left out (SignalDoc's filter). The buy-and-hold return comes from adjusted daily closes at month ends
    # (dividends reinvested, as CRSP's ret). Market value is Morningstar's market_cap in each month-end snapshot (the latest
    # daily snapshot stamped at or before the formation; 0 counts as missing), and the raw price is the snapshot's price.
    # Formed at the close of each month's last session and carried forward; the current month isn't over, so it isn't
    # formed. Value: the signal times OpenAP's sign (-1), ranked among that session's SPY constituents with a value,
    # minus 0.5.
    # Targets: SPY's constituents on each date. Each universe row lists the members of the session before its stamp,
    # so stamp it at the start of that session, as the template does.
    started = time.time()
    constituents = qb.universe_history(qb.add_universe(qb.universe.etf(research.spy)), research.start, research.end, flatten=True)
    membership = constituents["weight"].unstack("symbol").notna()
    membership.index = membership.index - timedelta(days=1)
    membership = membership[~membership.index.duplicated(keep="last")].sort_index()
    del constituents
    wanted = set(membership.columns)
    # Formations: each month's last SPY session, from 2004-01 (a value needs the market value 60 months earlier), except
    # the latest session, whose month isn't over. A formation is known at its session's close: stamp it at the midnight after.
    spy = qb.history(research.spy, datetime(2003, 12, 1), research.end, Resolution.DAILY)
    sessions = pd.DatetimeIndex(sorted(set((pd.DatetimeIndex(spy.index.get_level_values("time")) - pd.Timedelta(nanoseconds=1)).normalize())))
    months = np.asarray(sessions.year * 12 + sessions.month)
    is_formation = np.r_[months[1:] != months[:-1], False] & (sessions >= pd.Timestamp(2004, 1, 1))
    formation_months, stamps = months[is_formation], sessions[is_formation] + pd.Timedelta(days=1)
    # Month-end Morningstar snapshots of the constituents: market value and raw price
    universe = qb.add_universe(lambda fundamentals: [f.symbol for f in fundamentals if f.symbol in wanted])
    rows = []
    for month, stamp in zip(formation_months, stamps):
        snapshot = qb.universe_history(universe, (stamp - timedelta(days=6)).to_pydatetime(), (stamp + timedelta(days=1)).to_pydatetime())
        latest_time, latest = None, None
        for (_, snapshot_time), fundamentals in snapshot.items():
            snapshot_time = pd.Timestamp(snapshot_time)
            if snapshot_time <= stamp and (latest_time is None or snapshot_time > latest_time):
                latest_time, latest = snapshot_time, fundamentals
        if latest is not None:
            for f in latest:
                if f.symbol in wanted:
                    rows.append((month, f.symbol, f.market_cap, f.price))
        del snapshot
    gc.collect()
    GC.Collect()
    print(f"{len(formation_months)} month-end snapshots, {len(rows)} rows, in {time.time() - started:.0f} s")
    records = pd.DataFrame(rows, columns=["month", "symbol", "market_value", "price"])
    for column in ["market_value", "price"]:
        records[column] = pd.to_numeric(records[column], errors="coerce")
    snapshot_values = records.drop_duplicates(["month", "symbol"], keep="last").set_index(["month", "symbol"])
    market_value = snapshot_values["market_value"].unstack("symbol").reindex(index=formation_months)
    market_value = market_value.where(market_value > 0)
    price = snapshot_values["price"].unstack("symbol").reindex(index=formation_months, columns=market_value.columns)
    # Adjusted daily closes by session date, 250 symbols per request; each month's last close
    symbols = list(membership.columns)
    closes = []
    for first in range(0, len(symbols), 250):
        bars = qb.history(symbols[first:first + 250], datetime(2003, 12, 1), research.end, Resolution.DAILY)
        if not bars.empty:
            closes.append(bars["close"].unstack("symbol").astype(float))
        del bars
        gc.collect()
        GC.Collect()
    closes = pd.concat(closes, axis=1)
    closes.index = (pd.DatetimeIndex(closes.index) - pd.Timedelta(nanoseconds=1)).normalize()
    closes = closes[~closes.index.duplicated(keep="last")].sort_index()
    month_ends = closes.groupby(np.asarray(closes.index.year * 12 + closes.index.month)).last()
    del closes
    # The monthly panel (formation months are consecutive) and its values 60 months earlier
    month_ends = month_ends.reindex(index=formation_months, columns=market_value.columns)
    buy_and_hold = month_ends / month_ends.shift(60) - 1
    signal = (np.log(market_value / market_value.shift(60)) - buy_and_hold).replace([np.inf, -np.inf], np.nan)
    formed = signal.where(price.abs() > 5)
    print(f"firm-months with a value: {signal.notna().sum().sum()}, of which priced at or below $5: {(signal.notna() & ~(price.abs() > 5)).sum().sum()}")
    formed.index = stamps
    # Each session's value: the latest formation before it, for that session's constituents, ranked among them
    values = formed.reindex(membership.index, method="ffill").reindex(columns=membership.columns).where(membership)
    counts = values.notna().sum(axis=1)
    print(f"constituents with a value per session: median {counts[counts > 0].median():.0f}, first session with one {counts[counts > 0].index[0]:%Y-%m-%d}; total time {time.time() - started:.0f} s")
    return (-1 * values).rank(axis=1, pct=True) - 0.5
