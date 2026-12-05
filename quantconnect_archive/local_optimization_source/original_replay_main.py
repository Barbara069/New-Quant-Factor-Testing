from AlgorithmImports import *
from return_definitions import return_metrics, class_style_reference


STOCKS = {'decision_tree': ['AMD', 'F', 'INTC', 'LUV', 'WBA', 'WDC', 'CRWD', 'WBD', 'SWKS', 'AMAT', 'DG', 'FMC', 'KLAC', 'LRCX', 'CVS', 'MU', 'NEM', 'TER', 'TPL', 'UAL'], 'xgboost': ['WBD', 'SMCI', 'UAL', 'TSLA', 'ENPH', 'INTC', 'CRWD', 'WDC', 'WBA', 'CZR', 'LW', 'ALB', 'AVGO', 'AXON', 'MU', 'DXCM', 'PARA', 'FSLR', 'CVS', 'LULU'], 'lightgbm': ['WBD', 'INTC', 'TSLA', 'ENPH', 'SMCI', 'CRWD', 'WDC', 'UAL', 'ALB', 'VST', 'PANW', 'WBA', 'NVDA', 'LW', 'NRG', 'LRCX', 'ON', 'FSLR', 'ADBE', 'CZR']}
ETFS = ['XLK', 'XLF', 'XLE', 'XLV', 'XLI', 'XLU', 'XLP', 'XLY', 'XLB', 'VOX', 'IYR', 'BIL', 'SHY', 'IEF', 'TLT', 'GLD', 'SLV', 'USO', 'PDBC']


class OriginalOptimizationReplay(QCAlgorithm):
    def initialize(self) -> None:
        self._strategy = self.get_parameter("strategy") or "decision_tree"
        if self._strategy not in list(STOCKS) + ["spy"]:
            raise ValueError("Unknown frozen strategy")
        self._end_date = "2025-12-31"
        if self._end_date not in ["2025-12-31", "2026-11-17"]:
            raise ValueError("Use the class evaluation or frozen continuation endpoint")
        self._cash_buffer = float(self.get_parameter("cash_buffer") or "0.0025")
        if not 0 <= self._cash_buffer <= 0.05:
            raise ValueError("cash_buffer must be between zero and five percent")
        self.set_start_date(2025, 1, 2)
        self.set_end_date(*[int(part) for part in self._end_date.split("-")])
        self.set_time_zone(TimeZones.NEW_YORK)
        self._initial_capital = 10_000_000
        self.set_cash(self._initial_capital)
        self.set_brokerage_model(BrokerageName.INTERACTIVE_BROKERS_BROKERAGE, AccountType.CASH)
        self.settings.free_portfolio_value_percentage = self._cash_buffer
        self.settings.minimum_order_margin_portfolio_percentage = 0
        self.settings.min_absolute_portfolio_target_percentage = 0
        tickers = ["SPY"] if self._strategy == "spy" else STOCKS[self._strategy] + ETFS
        if len(set(tickers)) != len(tickers):
            raise ValueError("Duplicate asset in frozen portfolio")
        self._assets = [self.add_equity(ticker, Resolution.MINUTE, Market.USA,
                                       data_normalization_mode=DataNormalizationMode.RAW)
                        for ticker in tickers]
        self._benchmark = (self._assets[0] if self._strategy == "spy" else
                           self.add_equity("SPY", Resolution.MINUTE))
        self.set_benchmark(self._benchmark)
        self._close_equity = {}
        self._entry_submitted = False
        self._exit_submitted = False
        self._entry_fills = set()
        self._failed_orders = 0
        self._dividend_events = 0
        self._split_events = 0
        self._delisting_events = 0
        self.set_warm_up(2, Resolution.DAILY)
        self.schedule.on(self.date_rules.every_day("SPY"),
                         self.time_rules.before_market_close("SPY", 20),
                         self._submit_close_orders)
        self.schedule.on(self.date_rules.every_day("SPY"),
                         self.time_rules.after_market_close("SPY", 1),
                         self._record_close)

    def _submit_close_orders(self) -> None:
        if self.is_warming_up:
            return
        today = self.time.strftime("%Y-%m-%d")
        if today == "2025-01-02" and not self._entry_submitted:
            if any(not asset.has_data or not asset.is_tradable or asset.price <= 0
                   for asset in self._assets):
                self.quit("Formation eligibility check failed; portfolio was not silently reduced")
                return
            weight = 1.0 / len(self._assets)
            orders = [(asset, self.calculate_order_quantity(asset, weight)) for asset in self._assets]
            if any(quantity <= 0 for asset, quantity in orders):
                self.quit("Formation sizing check failed")
                return
            self._entry_submitted = True
            for asset, quantity in orders:
                self.market_on_close_order(asset, quantity, tag="Frozen formation - entry")
        elif today == self._end_date and not self._exit_submitted:
            self._exit_submitted = True
            for holding in self.portfolio.values():
                if holding.invested and self.securities[holding.symbol].is_tradable:
                    self.market_on_close_order(holding.symbol, -holding.quantity,
                                               tag="Frozen formation - terminal exit")

    def _record_close(self) -> None:
        if self._entry_submitted:
            self._close_equity[self.time.date()] = float(self.portfolio.total_portfolio_value)

    def on_data(self, data: Slice) -> None:
        self._dividend_events += len(data.dividends)
        self._split_events += len(data.splits)
        self._delisting_events += len(data.delistings)

    def on_order_event(self, event: OrderEvent) -> None:
        if event.status in [OrderStatus.INVALID, OrderStatus.CANCELED]:
            self._failed_orders += 1
            self.error(f"Order failure id={event.order_id}; status={event.status}")
        if (event.status == OrderStatus.FILLED and
            self.time.strftime("%Y-%m-%d") == "2025-01-02"):
            self._entry_fills.add(event.symbol)

    def on_end_of_algorithm(self) -> None:
        remaining = sum(holding.invested for holding in self.portfolio.values())
        valid = (self._entry_submitted and self._exit_submitted and
                 len(self._entry_fills) == len(self._assets) and
                 self._failed_orders == 0 and remaining == 0)
        net_return = float(self.portfolio.total_portfolio_value) / self._initial_capital - 1
        self._close_equity[self.time.date()] = float(self.portfolio.total_portfolio_value)
        closing_values = [value for day, value in sorted(self._close_equity.items())]
        if closing_values:
            # Initial capital plus closing observations includes actual entry/exit costs.
            execution = return_metrics([float(self._initial_capital)] + closing_values)
            self.set_runtime_statistic("Execution compounded", f"{execution['compounded_return_pct']:.6f}%")
            self.set_runtime_statistic("Execution mean x252", f"{execution['annualized_arithmetic_mean_pct']:.6f}%")
            self.set_runtime_statistic("Execution CAGR", f"{execution['session_based_CAGR_pct']:.6f}%")
            self.set_runtime_statistic("Execution observations", str(execution['return_observations']))
        path, reference = class_style_reference(self, [asset.symbol for asset in self._assets],
                                                datetime(2025, 1, 2), datetime(2025, 12, 31))
        self.set_runtime_statistic("Reference status", reference["status"])
        if path is not None:
            self.set_runtime_statistic("Reference compounded", f"{reference['compounded_return_pct']:.6f}%")
            self.set_runtime_statistic("Reference mean x252", f"{reference['annualized_arithmetic_mean_pct']:.6f}%")
            self.set_runtime_statistic("Reference CAGR", f"{reference['session_based_CAGR_pct']:.6f}%")
        self.set_runtime_statistic("Strategy", self._strategy)
        self.set_runtime_statistic("Execution check", "PASS" if valid else "FAIL")
        self.set_runtime_statistic("Holding return", f"{net_return:.6%}")
        self.set_runtime_statistic("Entry assets filled", str(len(self._entry_fills)))
        self.set_runtime_statistic("Failed orders", str(self._failed_orders))
        self.set_runtime_statistic("Residual holdings", str(remaining))
        self.set_runtime_statistic("Dividend events", str(self._dividend_events))
        self.set_runtime_statistic("Split events", str(self._split_events))
        self.set_runtime_statistic("Delisting events", str(self._delisting_events))
        self.log(f"Frozen {self._strategy}: execution={'PASS' if valid else 'FAIL'}; "
                 f"initial fills={len(self._entry_fills)}; failures={self._failed_orders}; "
                 f"residual holdings={remaining}")
