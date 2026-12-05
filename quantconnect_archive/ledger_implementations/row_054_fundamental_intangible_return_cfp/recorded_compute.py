# Archived reference snippet; not a standalone algorithm.
import gc
import time
from System import GC

def compute():
    # IntanCFP, Daniel and Titman (2006), OpenAP #49: the intangible return using cash flow to price. Each month, regress the
    # stocks' 60-month return on their log cash-flow-to-price 60 months earlier and on the 60-month change in log
    # cash-flow-to-price plus the 60-month return; the residual is IntanCFP, as OpenAP's
    # ZZ1_IntanBM_IntanSP_IntanCFP_IntanEP.py builds it. Log cash-flow-to-price is log((ib + dp) / mve), missing where the
    # ratio isn't positive, and both 60-month-old values must exist. Adaptations: the cross-section is the month's SPY
    # constituents (OpenAP's is every CRSP stock), and the 60-month return is trimmed at that cross-section's 1st and 99th
    # percentiles (OpenAP trims it over its whole panel at once, which uses later data). Price at or below $5 at formation is
    # left out after the regression (SignalDoc's filter). As in OpenAP's m_aCompustat, a fiscal year's accounts are used
    # from six months after its end month, for twelve months, the latest fiscal year winning, and a missing dp counts as 0;
    # market value is the formation month's. Point in time: the accounts come from Morningstar month-end snapshots from
    # 2004-01 (the latest daily snapshot stamped at or before each formation), each fiscal year's figures as first seen, and
    # a fiscal year is used only from the formation it was first seen at. Morningstar fields, twelve_months (the latest
    # 10-K): for Compustat's ib (income before extraordinary items and discontinued operations), income_statement
    # net_income less net_income_discontinuous_operations (missing counts as 0), kept only when the income statement's
    # period end matches the filing's (Morningstar's net_income_from_continuing_operation_net_minority_interest equals
    # net_income even when discontinued operations aren't 0, and its net_income_extraordinary isn't extraordinary items);
    # cash_flow_statement depreciation_and_amortization for dp, used when the cash flow statement's period end matches;
    # market_cap (0 counts as missing) and the raw price in the formation's snapshot. The 60-month return comes from
    # adjusted month-end closes (dividends reinvested, as CRSP's ret). Formed at the close of each month's last session and
    # carried forward; the current month isn't over, so it isn't formed. Value: the signal times OpenAP's sign (-1), ranked
    # among that session's SPY constituents with a value, minus 0.5.
    # Targets: SPY's constituents on each date. Each universe row lists the members of the session before its stamp,
    # so stamp it at the start of that session, as the template does.
    started = time.time()
    constituents = qb.universe_history(qb.add_universe(qb.universe.etf(research.spy)), research.start, research.end, flatten=True)
    membership = constituents["weight"].unstack("symbol").notna()
    membership.index = membership.index - timedelta(days=1)
    membership = membership[~membership.index.duplicated(keep="last")].sort_index()
    del constituents
    wanted = set(membership.columns)
    # Formations: each month's last SPY session, from 2004-01 (a value needs figures 60 months earlier), except the latest
    # session, whose month isn't over. A formation is known at its session's close: stamp it at the midnight after.
    spy = qb.history(research.spy, datetime(2003, 12, 1), research.end, Resolution.DAILY)
    sessions = pd.DatetimeIndex(sorted(set((pd.DatetimeIndex(spy.index.get_level_values("time")) - pd.Timedelta(nanoseconds=1)).normalize())))
    months = np.asarray(sessions.year * 12 + sessions.month)
    is_formation = np.r_[months[1:] != months[:-1], False] & (sessions >= pd.Timestamp(2004, 1, 1))
    formation_months, stamps = months[is_formation], sessions[is_formation] + pd.Timedelta(days=1)
    # Month-end Morningstar snapshots of the constituents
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
                    statements = f.financial_statements
                    income, cash_flow = statements.income_statement, statements.cash_flow_statement
                    rows.append((month, f.symbol, f.market_cap, f.price, statements.period_ending_date.twelve_months,
                                 income.period_ending_date.twelve_months, cash_flow.period_ending_date.twelve_months,
                                 income.net_income.twelve_months, income.net_income_discontinuous_operations.twelve_months,
                                 cash_flow.depreciation_and_amortization.twelve_months))
        del snapshot
    gc.collect()
    GC.Collect()
    print(f"{len(formation_months)} month-end snapshots, {len(rows)} rows, in {time.time() - started:.0f} s")
    records = pd.DataFrame(rows, columns=["month", "symbol", "market_value", "price", "period_end", "income_end", "cash_flow_end", "net_income", "discontinued", "depreciation"])
    for column in ["period_end", "income_end", "cash_flow_end"]:
        records[column] = pd.to_datetime(records[column].map(lambda d: d if getattr(d, "year", 0) >= 1900 else None), errors="coerce")
    for column in ["market_value", "price", "net_income", "discontinued", "depreciation"]:
        records[column] = pd.to_numeric(records[column], errors="coerce")
    records["earnings"] = records["net_income"] - records["discontinued"].fillna(0)
    snapshot_values = records.drop_duplicates(["month", "symbol"], keep="last").set_index(["month", "symbol"])
    market_value = snapshot_values["market_value"].unstack("symbol").reindex(index=formation_months)
    market_value = market_value.where(market_value > 0)
    price = snapshot_values["price"].unstack("symbol").reindex(index=formation_months, columns=market_value.columns)
    # Each fiscal year as first seen, in use from six months after its end month for twelve months, from the month it was
    # first seen; where several are in use, the latest fiscal year
    reports = records[records["period_end"].notna() & (records["income_end"] == records["period_end"])]
    reports = reports.sort_values("month").drop_duplicates(["symbol", "period_end"], keep="first").copy()
    reports["depreciation"] = reports["depreciation"].where(reports["cash_flow_end"] == reports["period_end"])
    print(f"{len(reports)} fiscal years; discontinued operations not 0 in {(reports['discontinued'].fillna(0) != 0).mean():.1%}; ib missing in {reports['earnings'].isna().mean():.1%}; dp missing or from another period in {reports['depreciation'].isna().mean():.1%} (counted as 0); ib + dp at or below 0 in {((reports['earnings'] + reports['depreciation'].fillna(0)) <= 0).mean():.1%}")
    reports["depreciation"] = reports["depreciation"].fillna(0)
    available = np.asarray(reports["period_end"].dt.year * 12 + reports["period_end"].dt.month + 6)
    in_use = reports.loc[reports.index.repeat(12)].copy()
    in_use["use_month"] = np.repeat(available, 12) + np.tile(np.arange(12), len(reports))
    in_use = in_use[in_use["use_month"] >= in_use["month"]]
    in_use = in_use.sort_values("period_end").drop_duplicates(["symbol", "use_month"], keep="last").set_index(["use_month", "symbol"])
    earnings, depreciation = (in_use[column].unstack("symbol").reindex(index=formation_months, columns=market_value.columns) for column in ["earnings", "depreciation"])
    ratio = (earnings + depreciation) / market_value
    accounting = np.log(ratio.where(ratio > 0))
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
    return_60 = month_ends / month_ends.shift(60) - 1
    lagged = accounting.shift(60)
    change = accounting - lagged + return_60
    # Each month's cross-section: the formation session's SPY constituents
    members = membership.reindex(sessions[is_formation], method="ffill").fillna(False).astype(bool)
    members.index = formation_months
    members = members.reindex(columns=market_value.columns, fill_value=False)
    residuals = pd.DataFrame(np.nan, index=formation_months, columns=market_value.columns)
    sizes, slopes = [], []
    for month in formation_months[60:]:
        y = return_60.loc[month].where(members.loc[month])
        low, high = y.quantile(0.01), y.quantile(0.99)
        y = y.where((y >= low) & (y <= high))
        data = pd.DataFrame({"y": y, "lagged": lagged.loc[month], "change": change.loc[month]}).dropna()
        if len(data) >= 2:
            design = np.column_stack([np.ones(len(data)), data["lagged"].to_numpy(), data["change"].to_numpy()])
            coefficients = np.linalg.lstsq(design, data["y"].to_numpy(), rcond=None)[0]
            residuals.loc[month, data.index] = data["y"].to_numpy() - design @ coefficients
            sizes.append(len(data))
            slopes.append(coefficients[1:])
    slopes = np.array(slopes)
    print(f"{len(sizes)} monthly regressions, median {np.median(sizes):.0f} stocks; average slopes: lagged log ratio {slopes[:, 0].mean():.3f}, change plus return {slopes[:, 1].mean():.3f}")
    formed = residuals.where(price.abs() > 5)
    formed.index = stamps
    # Each session's value: the latest formation before it, for that session's constituents, ranked among them
    values = formed.reindex(membership.index, method="ffill").reindex(columns=membership.columns).where(membership)
    counts = values.notna().sum(axis=1)
    print(f"constituents with a value per session: median {counts[counts > 0].median():.0f}, first session with one {counts[counts > 0].index[0]:%Y-%m-%d}; total time {time.time() - started:.0f} s")
    return (-1 * values).rank(axis=1, pct=True) - 0.5
