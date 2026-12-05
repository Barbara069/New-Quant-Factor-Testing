"""Frozen IEOR4004 portfolios. Cloud execution has not yet been validated.

Parameters: strategy, end_date, fee_bps (default 10), cash_buffer (default .01).
The default 2025 window matches formation/holding dates, not source price data.
"""
from AlgorithmImports import *
from datetime import date
import json
import math

DEFAULT_STRATEGY = 'decision_tree'
FROZEN_HOLDINGS = {'source_library_id': 'libfile_6f0bd608742c8191b57fb9cc27779cab', 'formation_date': '2024-12-31', 'entry_date': '2025-01-02', 'ranking': '2025 main static portfolios, descending Sharpe; distinct selectors', 'etfs': ['XLK', 'XLF', 'XLE', 'XLV', 'XLI', 'XLU', 'XLP', 'XLY', 'XLB', 'VOX', 'IYR', 'BIL', 'SHY', 'IEF', 'TLT', 'GLD', 'SLV', 'USO', 'PDBC'], 'strategies': {'decision_tree': {'stocks': ['AMD', 'F', 'INTC', 'LUV', 'WBA', 'WDC', 'CRWD', 'WBD', 'SWKS', 'AMAT', 'DG', 'FMC', 'KLAC', 'LRCX', 'CVS', 'MU', 'NEM', 'TER', 'TPL', 'UAL'], 'notebook_cell_index': 130, 'class_2025_gross_return_pct': 48.57, 'class_2025_volatility_pct': 19.7, 'class_2025_sharpe': 1.88, 'class_2025_mdd_pct': -16.27}, 'xgboost': {'stocks': ['WBD', 'SMCI', 'UAL', 'TSLA', 'ENPH', 'INTC', 'CRWD', 'WDC', 'WBA', 'CZR', 'LW', 'ALB', 'AVGO', 'AXON', 'MU', 'DXCM', 'PARA', 'FSLR', 'CVS', 'LULU'], 'notebook_cell_index': 138, 'class_2025_gross_return_pct': 33.34, 'class_2025_volatility_pct': 19.44, 'class_2025_sharpe': 1.34, 'class_2025_mdd_pct': -20.16}, 'lightgbm': {'stocks': ['WBD', 'INTC', 'TSLA', 'ENPH', 'SMCI', 'CRWD', 'WDC', 'UAL', 'ALB', 'VST', 'PANW', 'WBA', 'NVDA', 'LW', 'NRG', 'LRCX', 'ON', 'FSLR', 'ADBE', 'CZR'], 'notebook_cell_index': 140, 'class_2025_gross_return_pct': 30.65, 'class_2025_volatility_pct': 21.13, 'class_2025_sharpe': 1.15, 'class_2025_mdd_pct': -21.73}}, 'cloud_backtest_status': 'NOT_RUN_NO_AUTHENTICATED_CONNECTION'}


class NotionalFeeModel(FeeModel):
    def __init__(self, bps):
        self.rate = bps / 10000.0

    def get_order_fee(self, parameters):
        amount = abs(float(parameters.order.quantity)) * float(parameters.security.price)
        return OrderFee(CashAmount(amount * self.rate, "USD"))


class OptimizationClassPortfolio(QCAlgorithm):
    def initialize(self):
        self.strategy = self.get_parameter("strategy") or DEFAULT_STRATEGY
        if self.strategy not in FROZEN_HOLDINGS["strategies"]:
            raise ValueError("strategy must be decision_tree, xgboost, or lightgbm")
        self.exit_date = date.fromisoformat(self.get_parameter("end_date") or "2025-12-31")
        if self.exit_date not in (date(2025, 12, 31), date(2026, 11, 17)):
            raise ValueError("Use the original 2025 endpoint or 2026 continuation endpoint")
        self.fee_bps = float(self.get_parameter("fee_bps") or "10")
        self.cash_buffer = float(self.get_parameter("cash_buffer") or "0.01")
        if not 0 <= self.fee_bps <= 100 or not 0 <= self.cash_buffer <= 0.05:
            raise ValueError("Invalid cost or cash-buffer parameter")
        self.set_start_date(2024, 12, 31)
        self.set_end_date(self.exit_date.year, self.exit_date.month, self.exit_date.day)
        self.set_time_zone(TimeZones.NEW_YORK)
        self.set_cash(10_000_000)
        self.initial_capital = 10_000_000.0
        self.set_brokerage_model(BrokerageName.QUANT_CONNECT_BROKERAGE, AccountType.CASH)
        self.settings.minimum_order_margin_portfolio_percentage = 0
        self.tickers = (FROZEN_HOLDINGS["strategies"][self.strategy]["stocks"]
                        + FROZEN_HOLDINGS["etfs"])
        if len(self.tickers) != 39 or len(set(self.tickers)) != 39:
            raise ValueError("The portfolio must contain 20 stocks and 19 ETFs")
        self.symbols = []
        for ticker in self.tickers:
            security = self.add_equity(ticker, Resolution.MINUTE, Market.USA,
                                       data_normalization_mode=DataNormalizationMode.RAW)
            security.set_fee_model(NotionalFeeModel(self.fee_bps))
            security.set_slippage_model(ConstantSlippageModel(0))
            self.symbols.append(security.symbol)
        self.benchmark = self.add_equity("SPY", Resolution.MINUTE).symbol
        self.set_benchmark(self.benchmark)
        self.entry_submitted = False
        self.exit_submitted = False
        self.failed_orders = []
        self.missing_assets = []
        self.entry_fills = set()
        self.set_warm_up(2, Resolution.DAILY)
        self.schedule.on(self.date_rules.every_day(self.benchmark),
                         self.time_rules.before_market_close(self.benchmark, 20),
                         self.submit_close_orders)
        self.debug("FROZEN_PORTFOLIO " + self.strategy + " " + json.dumps(self.tickers))
        self.debug("No refit or stock reselection. Dividends stay in cash; corporate actions use LEAN data.")

    def submit_close_orders(self):
        if self.is_warming_up:
            return
        today = self.time.date()
        if today == date(2025, 1, 2) and not self.entry_submitted:
            # Check every asset before submitting any order; never silently drop a delisted name.
            bad = [s.value for s in self.symbols if not self.securities[s].has_data
                   or not self.securities[s].is_tradable or self.securities[s].price <= 0]
            if bad:
                self.missing_assets = bad
                self.quit("INVALID_REPLICATION: missing formation securities " + str(bad))
                return
            self.entry_submitted = True
            # MOC quantity must be fixed before the auction, so exact 1/39 close weights
            # cannot be guaranteed. Keep a disclosed cash buffer against auction moves.
            budget = self.initial_capital * (1 - self.cash_buffer) / 39
            for symbol in self.symbols:
                quantity = math.floor(budget / float(self.securities[symbol].price))
                if quantity <= 0:
                    self.quit("INVALID_REPLICATION: zero-sized initial position")
                    return
                self.market_on_close_order(symbol, quantity, tag="formation_2024-12-31")
        elif today == self.exit_date and not self.exit_submitted:
            self.exit_submitted = True
            # Include successor holdings supplied by the engine, if any.
            for holding in self.portfolio.values():
                if holding.invested and self.securities[holding.symbol].is_tradable:
                    self.market_on_close_order(holding.symbol, -holding.quantity, tag="exit")

    def on_order_event(self, event):
        if event.status == OrderStatus.INVALID or event.status == OrderStatus.CANCELED:
            self.failed_orders.append(str(event))
            self.error("INVALID_REPLICATION_ORDER " + str(event))
        if event.status == OrderStatus.FILLED and self.time.date() == date(2025, 1, 2):
            self.entry_fills.add(str(event.symbol.id))

    def on_end_of_algorithm(self):
        valid = (self.entry_submitted and self.exit_submitted and len(self.entry_fills) == 39
                 and not self.failed_orders and not self.missing_assets
                 and not any(h.invested for h in self.portfolio.values()))
        status = "EXECUTION_COMPLETED_RECONCILIATION_REQUIRED" if valid else "INVALID_OR_INCOMPLETE_EXECUTION"
        summary = {"strategy": self.strategy, "status": status,
                   "ending_equity": float(self.portfolio.total_portfolio_value),
                   "net_return_pct": 100 * (float(self.portfolio.total_portfolio_value) / self.initial_capital - 1),
                   "fee_bps": self.fee_bps, "cash_buffer": self.cash_buffer,
                   "initial_filled_assets": len(self.entry_fills), "failed_orders": len(self.failed_orders)}
        self.set_runtime_statistic("Replication status", status)
        self.debug("OPTIMIZATION_RESULT " + json.dumps(summary))
