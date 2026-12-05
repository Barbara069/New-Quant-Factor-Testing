# Archived reference snippet; not a standalone algorithm.
import traceback
from IPython.utils.capture import capture_output
import numpy as np
import pandas as pd
from datetime import timedelta

def compute():
    # Li (2011), Table 7, and OpenAP RDcap. Use the historical QuantConnect US
    # fundamental universe and Morningstar reported financial statements.
    start = pd.Timestamp(research.start).tz_localize(None)
    end = pd.Timestamp(research.end).tz_localize(None)
    first_month = (start.to_period("M") - 48).to_timestamp()
    stamps = pd.date_range(first_month, end, freq="MS")
    universe = qb.add_universe(lambda fundamentals: [f.symbol for f in fundamentals])

    reports = {}
    monthly_rd = {}
    formations = {}
    snapshot_count = 0
    for stamp in stamps:
        # The universe snapshot is known at its own timestamp. At the start
        # of the month, use the latest snapshot at or before that time.
        cutoff = stamp.to_pydatetime()
        upper = min(cutoff + timedelta(seconds=1), end.to_pydatetime())
        if upper <= cutoff:
            continue
        batches = qb.universe_history(universe, cutoff - timedelta(days=4), upper)
        latest_time = None
        snapshot = None
        for (_, snapshot_time), fundamentals in batches.items():
            seen = pd.Timestamp(snapshot_time).tz_localize(None)
            if seen <= stamp and (latest_time is None or seen > latest_time):
                latest_time, snapshot = seen, fundamentals
        if snapshot is None:
            continue
        snapshot_count += 1
        month = stamp.to_period("M").ordinal
        rds = {}
        assets = {}
        caps = {}
        for fundamental in snapshot:
            if not fundamental.has_fundamental_data:
                continue
            symbol = fundamental.symbol
            statements = fundamental.financial_statements
            income = statements.income_statement
            balance = statements.balance_sheet
            period = income.period_ending_date.twelve_months
            annual = str(statements.period_type.twelve_months).strip().lower()
            cap = float(fundamental.market_cap)
            history = reports.get(symbol)
            if annual == "annual" and getattr(period, "year", 0) >= 1900 and period == balance.period_ending_date.twelve_months:
                ending = pd.Timestamp(period).to_period("M").ordinal
                filing = statements.file_date.twelve_months
                total_assets = float(balance.total_assets.twelve_months)
                if np.isfinite(total_assets) and total_assets > 0 and (
                    getattr(filing, "year", 0) < 1900 or pd.Timestamp(filing).tz_localize(None) < stamp
                ):
                    if history is None:
                        history = {}
                        reports[symbol] = history
                    rd = float(income.research_and_development.twelve_months)
                    history.setdefault(ending, (rd if np.isfinite(rd) else 0.0, total_assets))
            if history is None:
                continue
            eligible_periods = [period_month for period_month in history if 6 <= month - period_month < 18]
            if not eligible_periods:
                continue
            rds[symbol], assets[symbol] = history[max(eligible_periods)]
            if np.isfinite(cap) and cap > 0:
                caps[symbol] = cap
        monthly_rd[month] = rds
        monthly_rd.pop(month - 49, None)
        if stamp < start or stamp.month != 7 or not caps:
            continue
        size_cutoff = np.quantile(list(caps.values()), 1 / 3)
        lagged = [monthly_rd.get(month - lag, {}) for lag in (12, 24, 36, 48)]
        scores = {}
        for symbol, cap in caps.items():
            if cap <= size_cutoff and all(symbol in lag for lag in lagged):
                past = [lag[symbol] for lag in lagged]
                capital = rds[symbol] + 0.8 * past[0] + 0.6 * past[1] + 0.4 * past[2] + 0.2 * past[3]
                scores[symbol] = capital / assets[symbol]
        if not scores:
            continue
        median = np.median(list(scores.values()))
        long = {symbol: caps[symbol] for symbol, score in scores.items() if score > median}
        short = {symbol: caps[symbol] for symbol, score in scores.items() if score <= median}
        if not long or not short:
            continue
        long_total = sum(long.values())
        short_total = sum(short.values())
        # FactorResearch assigns an equal capital unit per held symbol. Scale
        # each leg to half that aggregate so the exposures are cap weighted.
        leg_scale = (len(long) + len(short)) / 2
        formations[stamp] = {symbol: leg_scale * cap / long_total for symbol, cap in long.items()}
        formations[stamp].update({symbol: -leg_scale * cap / short_total for symbol, cap in short.items()})
    if not formations:
        print(f"RDcap: no July formations in window ending {end.date()} after {snapshot_count} monthly snapshots and {len(reports)} reporting symbols.")
        return pd.DataFrame(index=pd.DatetimeIndex([], dtype="datetime64[ns]"), dtype=float)
    values = pd.DataFrame.from_dict(formations, orient="index").sort_index()
    print(f"RDcap: {snapshot_count} monthly snapshots; {len(values)} July formations; "
          f"{values.index.min().date()} to {values.index.max().date()}; {values.shape[1]} distinct symbols")
    return values
