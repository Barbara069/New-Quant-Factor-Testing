# region imports
from AlgorithmImports import *
import json
# endregion

POSITIONS_FOLDER = "columbia-factors/40256072/"    # where research.ipynb saves your factor's positions


class FactorBacktest(QCAlgorithm):
    """Backtests the positions of the factor you last saved in research.ipynb, after trading costs.
    The notebook saves the portfolio weights of each session on which they change. The morning of
    that session the algorithm trades to them, so the orders fill at the open, and it holds them
    until they change again. At the end it shows the factor's Sharpe ratio next to the Sharpe ratio
    of buy-and-hold of its targets, an equal share of each held long, which it works out from their
    adjusted daily closes."""

    def initialize(self) -> None:
        self.set_cash(100_000_000)
        self.settings.seed_initial_prices = True
        self.settings.minimum_order_margin_portfolio_percentage = 0
        self.settings.free_portfolio_value_percentage = 0.25
        # Buy-and-hold of the factor's targets, by the date it starts, and the portfolio's value each morning
        self._benchmark_by_date, self._value_by_date = {}, {}
        # The factor is the newest file research.ipynb saved for this project. Each one is named by
        # when it was saved.
        keys = sorted(key for key in self.object_store.keys if key.startswith(POSITIONS_FOLDER))
        if not keys:
            self.quit("This backtest has no factor to run. Save your factor in research.ipynb. If you saved it in the last few minutes, it hasn't reached the backtest yet: wait a few minutes and backtest again.")
            return
        FactorPositions.key = self.get_parameter("positions-key", keys[-1])
        lines = self.object_store.read(FactorPositions.key).splitlines()
        # The backtest covers the sessions the notebook saved positions for.
        self.set_start_date(datetime.strptime(json.loads(lines[0])["date"], "%Y-%m-%d") - timedelta(days=1))
        self.set_end_date(datetime.strptime(json.loads(lines[-1])["date"], "%Y-%m-%d") + timedelta(days=1))
        self.log(f"Backtesting the factor saved as {FactorPositions.key[len(POSITIONS_FOLDER):-len('.json')]}")
        # Set raw prices, so the share counts that the fee model charges for are the real ones.
        self.universe_settings.data_normalization_mode = DataNormalizationMode.RAW
        self.universe_settings.resolution = Resolution.MINUTE
        self._risk_state = {}
        self._risk_blocked = set()
        self._risk_exits = 0
        self._risk_enabled = self.get_parameter('risk-enabled', '1') == '1'
        # Prespecified experiment; never optimized on 2023-2025.
        self._stop_loss = 0.10
        self._take_profit = 0.20
        self._trailing = 0.10
        self.add_universe(FactorPositions, self._select_targets)
        self._weight_by_symbol, self._benchmark, self._has_new_weights = {}, {}, False
        self.schedule.on(self.date_rules.every_day("SPY"), self.time_rules.at(8, 0), self._rebalance)

    def _select_targets(self, rows: list[PythonData]) -> list[Symbol]:
        # A line arrives at the midnight before the session its weights start. It also holds
        # buy-and-hold of the factor's targets, so they are subscribed too.
        latest = list(rows)[-1]
        self._weight_by_symbol, self._benchmark, self._has_new_weights = latest.weights, latest.benchmark, True
        return list(set(latest.weights))

    def _rebalance(self) -> None:
        # The portfolio's value each morning, before trading, for its daily returns.
        self._value_by_date[self.time.date()] = self.portfolio.total_portfolio_value
        if not self._has_new_weights:
            return
        self._has_new_weights = False
        self._risk_blocked.clear()
        self._benchmark_by_date[self.time.date()] = self._benchmark
        self.set_holdings([PortfolioTarget(symbol, weight) for symbol, weight in self._weight_by_symbol.items() if self.securities[symbol].price], True)

    def on_data(self, data: Slice) -> None:
        if not self._risk_enabled:
            return
        for symbol in list(self._weight_by_symbol):
            holding = self.portfolio[symbol]
            if not holding.invested:
                self._risk_state.pop(symbol, None)
                continue
            if symbol in self._risk_blocked or symbol not in data.bars:
                continue
            bar = data.bars[symbol]
            if bar.is_fill_forward or not self.securities[symbol].exchange.exchange_open:
                continue
            entry = float(holding.average_price)
            if entry <= 0:
                continue
            side = 1 if holding.quantity > 0 else -1
            profit = side * (float(bar.close) / entry - 1)
            state = self._risk_state.get(symbol)
            if state is None or state[0] != side:
                state = (side, max(0.0, profit))
            peak = max(state[1], profit)
            self._risk_state[symbol] = (side, peak)
            if profit <= -self._stop_loss or profit >= self._take_profit or peak-profit >= self._trailing:
                # Observed minute close triggers a market order; actual fill may differ.
                self._risk_blocked.add(symbol)
                self._risk_exits += 1
                self.liquidate(symbol, tag="Prespecified SL10 TP20 Trail10")
        self.set_runtime_statistic("Risk exits", str(self._risk_exits))

    def on_end_of_algorithm(self) -> None:
        if not self._benchmark_by_date:
            return
        # The factor's daily returns, from one morning's value to the next: the return of the session in between.
        values = pd.Series(self._value_by_date).sort_index()
        factor_returns = (values.shift(-1) / values - 1).dropna()
        # Buy-and-hold of the targets: on each session, the weights in force that morning times each
        # target's close-to-close return, from adjusted closes, so dividends count as they do for the factor.
        weights = pd.DataFrame.from_dict({pd.Timestamp(day): benchmark for day, benchmark in self._benchmark_by_date.items()}, orient="index").sort_index()
        closes = self.history(list(weights.columns), self.start_date, self.end_date, Resolution.DAILY, data_normalization_mode=DataNormalizationMode.ADJUSTED)["close"].unstack(level=0)
        closes.index = (closes.index - timedelta(microseconds=1)).normalize()
        factor_returns.index = pd.DatetimeIndex(factor_returns.index)
        sessions = factor_returns.index[factor_returns.index >= weights.index[0]]
        target_returns = (closes / closes.shift(1) - 1).reindex(index=sessions, columns=weights.columns)
        buy_and_hold = (weights.reindex(sessions, method="ffill").fillna(0) * target_returns.fillna(0)).sum(axis=1)
        factor_returns = factor_returns.reindex(sessions)
        sharpe = factor_returns.mean() / factor_returns.std() * np.sqrt(252)
        buy_and_hold_sharpe = buy_and_hold.mean() / buy_and_hold.std() * np.sqrt(252)
        self.set_runtime_statistic("Sharpe ratio after costs", f"{sharpe:.3f}")
        self.set_runtime_statistic("Buy-and-hold Sharpe ratio", f"{buy_and_hold_sharpe:.3f}")
        self.log(f"Sharpe ratio after costs: {sharpe:.3f}. Buy-and-hold of your targets: {buy_and_hold_sharpe:.3f}, over the same {len(buy_and_hold)} sessions.")


class FactorPositions(PythonData):
    """The universe's data, which research.ipynb saved: a line for each session on which the factor's
    portfolio weights change, with the weights and buy-and-hold of its targets."""

    key = ""    # the Object Store key of the factor the backtest runs, which the algorithm sets

    def get_source(self, config: SubscriptionDataConfig, date: datetime, is_live: bool) -> SubscriptionDataSource:
        return SubscriptionDataSource(FactorPositions.key, SubscriptionTransportMedium.OBJECT_STORE, FileFormat.CSV)

    def reader(self, config: SubscriptionDataConfig, line: str, date: datetime, is_live: bool) -> BaseData:
        saved = json.loads(line)
        row = FactorPositions()
        row.symbol = config.symbol
        # A session's weights are known before it opens, so the line arrives at the midnight before it.
        row.time = datetime.strptime(saved["date"], "%Y-%m-%d") - timedelta(days=1)
        row.end_time = row.time + timedelta(days=1)
        to_symbol = lambda security_id: Symbol(SecurityIdentifier.parse(security_id), security_id.split(" ")[0])
        row.weights = {to_symbol(security_id): weight for security_id, weight in saved["weights"].items()}
        row.benchmark = {to_symbol(security_id): weight for security_id, weight in saved["benchmark"].items()}
        return row
