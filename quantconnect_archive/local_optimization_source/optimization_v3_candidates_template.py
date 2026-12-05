from AlgorithmImports import *


STOCKS = __STOCKS__
ETFS = __ETFS__
STRATEGIES = tuple(STOCKS)
FORMATION_KNOWN = pd.Timestamp("2024-12-31 16:00:00")


def frozen_candidate(qb: QuantBook, research, strategy: str) -> pd.DataFrame:
    """Adapt the original 39-asset equal-weight allocation to the exact V3 interface.

    These are saved selections, not re-trained historical ML signals. A constant
    long value is deliberately retained: V3 must judge its undefined timing IC
    and lack of alpha over the same targets, without inventing time variation.
    """
    if strategy not in STOCKS:
        raise ValueError("Choose decision_tree, xgboost, or lightgbm")
    assets = [qb.add_equity(ticker, Resolution.DAILY) for ticker in STOCKS[strategy] + ETFS]
    columns = pd.Index([asset.symbol for asset in assets])
    if len(columns) != 39 or not columns.is_unique:
        raise ValueError("The original allocation requires 39 distinct targets")
    known_times = pd.DatetimeIndex(research.calendar) + pd.Timedelta(hours=16)
    known_times = known_times[(known_times >= FORMATION_KNOWN) &
                             (known_times <= pd.Timestamp(research.end))]
    return pd.DataFrame(1.0, index=known_times, columns=columns)


def rule(values: pd.DataFrame) -> pd.DataFrame:
    """Every selected asset holds one equal capital share, exactly as V3 defines it."""
    return values.copy()
