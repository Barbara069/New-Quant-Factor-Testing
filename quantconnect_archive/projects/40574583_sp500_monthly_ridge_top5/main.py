from AlgorithmImports import *
from datetime import date, datetime, timedelta
from hashlib import sha256
import re
import json


VARIANTS = ("monthly_top5", "monthly_top10", "semimonthly_top5", "ten_sessions_top5", "bimonthly_top5")


def _embedded(variant):
    if variant == "monthly_top5":
        from cadence_payload_monthly_top5 import load
    elif variant == "monthly_top10":
        from cadence_payload_monthly_top10 import load
    elif variant == "semimonthly_top5":
        from cadence_payload_semimonthly_top5 import load
    elif variant == "ten_sessions_top5":
        from cadence_payload_ten_sessions_top5 import load
    elif variant == "bimonthly_top5":
        from cadence_payload_bimonthly_top5 import load
    else:
        raise ValueError("Unsupported cadence")
    return load()


def load_schedule(store, key, variant, expected_sha):
    if variant not in VARIANTS or not re.fullmatch(r"[0-9a-f]{64}", expected_sha or ""):
        raise ValueError("Unsupported cadence or invalid signal digest")
    source = "Object Store"
    try:
        payload = store.read(key) if store.contains_key(key) else None
    except Exception:
        payload = None
    if not payload:
        source = "verified project copy"
        try:
            payload = _embedded(variant)
        except ImportError as exc:
            raise ValueError("Signal missing from the backtest node and private project copy: " + key) from exc
    if not isinstance(payload, str) or sha256(payload.encode("utf-8")).hexdigest() != expected_sha:
        raise ValueError("Ridge forecast checksum mismatch for " + key + " from " + source)
    return json.loads(payload), source


def expected_dates(hours, first, terminal, variant):
    if variant not in VARIANTS:
        raise ValueError("Unsupported cadence")
    sessions = []
    day = first
    while day <= terminal:
        if hours.is_date_open(datetime(day.year, day.month, day.day)):
            sessions.append(day)
        day += timedelta(days=1)
    if not sessions or sessions[0] != first or sessions[-1] != terminal:
        raise ValueError("Either endpoint is not an open US equity session")
    sessions.pop()  # The endpoint liquidates prior holdings; it never starts a new cohort.
    if variant == "ten_sessions_top5":
        return sessions[::10]
    month = {}
    for day in sessions:
        month.setdefault((day.year, day.month), []).append(day)
    if len(month) != 80:
        raise ValueError("Expected 80 January 2020 through August 2026 formation months")
    if variant == "bimonthly_top5":
        return [days[0] for (_, m), days in month.items() if m % 2 == 1]
    if variant == "semimonthly_top5":
        return [candidate for days in month.values()
                for candidate in (days[0], next(d for d in days if d.day >= 15))]
    return [days[0] for days in month.values()]


class Sp500CadenceFrom2020(QCAlgorithm):
    """Rebalance using dated, frozen picks and liquidate at the final opening auction."""

    def initialize(self) -> None:
        self.set_time_zone(TimeZones.NEW_YORK)
        self._first = date(2020, 1, 2)
        self._exit_date = date(2026, 9, 1)
        self.set_start_date(self._first.year, self._first.month, self._first.day)
        self.set_end_date(self._exit_date.year, self._exit_date.month, self._exit_date.day)
        self.set_cash(1_000_000)
        self.set_brokerage_model(BrokerageName.QUANTCONNECT_BROKERAGE, AccountType.MARGIN)
        self.settings.seed_initial_prices = True
        self.default_order_properties.time_in_force = TimeInForce.DAY
        # An extended-hours minute stream makes the 09:15 order event run before the open.
        self._spy = self.add_equity("SPY", Resolution.MINUTE, extended_market_hours=True).symbol
        self.set_benchmark(self._spy)
        self._variant = self.get_parameter("variant")
        self._signal_hash = self.get_parameter("signals_sha256") or ""
        pid = int(self.get_parameter("signal_project") or Globals.project_id)
        key = f"columbia-factors/{pid}/sp500-cadence-20261206/{self._variant}.json"
        rows, source = load_schedule(self.object_store, key, self._variant, self._signal_hash)
        self._breadth = "10" if self._variant == "monthly_top10" else "5"
        hours = self.securities[self._spy].exchange.hours
        self._by_date = {}
        for row in rows:
            day = date.fromisoformat(row["date"])
            ids = row["symbols"]
            if (not isinstance(ids, list) or day in self._by_date or not ids or
                    any(not isinstance(s, str) or not s.strip() for s in ids) or len(ids) != len(set(ids))):
                raise ValueError(f"Invalid or duplicate prediction cohort on {day}")
            self._by_date[day] = ids
        expected = expected_dates(hours, self._first, self._exit_date, self._variant)
        if list(self._by_date) != expected:
            raise ValueError("Signal dates must match the exact chronological US trading calendar for " + self._variant)
        self._expected_cohorts = len(expected)
        self._subscribed = set()
        self._selected = set()
        self._cohorts = 0
        self._exit_seen = False
        self._unpriced = 0
        self._terminal_unpriced = 0
        self._failed = 0
        self._filled = 0
        self._late_fills = 0
        self._first_formation = None
        self._last_formation = None
        self._opened_value = 0.0
        self._turnover = 0.0
        self._gross_notional = 0.0
        self.schedule.on(
            self.date_rules.every_day(self._spy), self.time_rules.before_market_open(self._spy, 15),
            self._before_open
        )
        self.log(f"Loaded {self._expected_cohorts} ordered cohorts for {self._variant} from {source}, "
                 f"SHA256 {self._signal_hash}. First {self._first}, liquidation {self._exit_date}.")

    def _before_open(self) -> None:
        today = self.time.date()
        # Removing a security can liquidate it. Only remove a flat, order-free subscription.
        for symbol in self._subscribed - self._selected:
            if not self.portfolio[symbol].invested and not self.transactions.get_open_orders(symbol):
                self.remove_security(symbol)
                self._subscribed.remove(symbol)
        if today not in self._by_date and today != self._exit_date:
            return
        if self.time.hour != 9 or self.time.minute >= 28:
            raise RuntimeError(f"Missed the pre-open decision time on {today}")
        selected = {
            Symbol(SecurityIdentifier.parse(sid), sid.split(" ")[0])
            for sid in self._by_date.get(today, [])
        }
        for symbol in sorted(selected - self._subscribed, key=lambda s: str(s.id)):
            stock = self.add_security(
                symbol, Resolution.MINUTE, fill_forward=False,
                extended_market_hours=False, data_normalization_mode=DataNormalizationMode.RAW
            )
            stock.set_fee_model(InteractiveBrokersFeeModel())
            stock.set_slippage_model(ConstantSlippageModel(0.0001))
            self._subscribed.add(symbol)
        self._selected = selected
        self._opened_value = float(self.portfolio.total_portfolio_value)
        target_dollars = 0.98 * self._opened_value / len(selected) if selected else 0.0
        holdings = {holding.symbol for holding in self.portfolio.values() if holding.invested}
        orders = []
        for symbol in sorted(selected | holdings, key=lambda s: str(s.id)):
            security = self.securities[symbol]
            if security.price <= 0 or not security.is_tradable:
                self._unpriced += 1
                if today == self._exit_date:
                    self._terminal_unpriced += 1
                continue
            target = int(target_dollars / float(security.price)) if symbol in selected else 0
            delta = target - self.portfolio[symbol].quantity
            if delta:
                orders.append((symbol, delta))
        # Submit reductions first, so new positions may use the released margin.
        tag = f"ml-{today.isoformat()}"
        for symbol, delta in sorted(orders, key=lambda item: item[1] > 0):
            self.market_on_open_order(symbol, delta, tag=tag)
        if selected:
            self._cohorts += 1
            self._first_formation = self._first_formation or today
            self._last_formation = today
        else:
            self._exit_seen = True

    def on_order_event(self, event: OrderEvent) -> None:
        order = self.transactions.get_order_by_id(event.order_id)
        if order is None or not order.tag or not order.tag.startswith("ml-"):
            return
        if event.status in (OrderStatus.INVALID, OrderStatus.CANCELED):
            self._failed += 1
            self.error(f"Model order {event.order_id} ended with {event.status}: {event.message}")
        if event.status in (OrderStatus.FILLED, OrderStatus.PARTIALLY_FILLED):
            if self.time.date().isoformat() != order.tag[3:]:
                self._late_fills += 1
            self._filled += 1
            notional = abs(float(event.fill_quantity) * float(event.fill_price))
            self._turnover += notional / self._opened_value
            self._gross_notional += notional

    def on_end_of_algorithm(self) -> None:
        if not hasattr(self, "_cohorts"):
            return
        self.set_runtime_statistic("Variant", self._variant)
        self.set_runtime_statistic("Selection breadth pct", self._breadth)
        self.set_runtime_statistic("Forecast SHA256", self._signal_hash)
        self.set_runtime_statistic("Terminal flat", str(not any(h.invested for h in self.portfolio.values())))
        self.set_runtime_statistic("Terminal open orders", str(len(self.transactions.get_open_orders())))
        self.set_runtime_statistic("Rebalance cohorts", str(self._cohorts))
        self.set_runtime_statistic("Expected cohorts", str(self._expected_cohorts))
        self.set_runtime_statistic("First formation", str(self._first_formation))
        self.set_runtime_statistic("Last formation", str(self._last_formation))
        self.set_runtime_statistic("Liquidation session", str(self._exit_date) if self._exit_seen else "Pending")
        self.set_runtime_statistic("Fill events", str(self._filled))
        self.set_runtime_statistic("Canceled or invalid model orders", str(self._failed))
        self.set_runtime_statistic("Fills outside formation session", str(self._late_fills))
        self.set_runtime_statistic("Unpriceable target or exit", str(self._unpriced))
        self.set_runtime_statistic("Terminal unpriceable", str(self._terminal_unpriced))
        # Use the same 80 calendar months for all cadence comparisons, including closing fills.
        self.set_runtime_statistic("One-way turnover per month", f"{self._turnover / (2 * 80):.4%}")
        self.set_runtime_statistic("One-way turnover per formation", f"{self._turnover / (2 * self._expected_cohorts):.4%}")
        self.set_runtime_statistic("Gross fill notional USD", f"{self._gross_notional:.2f}")
        flat = not any(holding.invested for holding in self.portfolio.values())
        period = (self._cohorts == self._expected_cohorts and self._first_formation == self._first
                  and self._last_formation == max(self._by_date) and self._exit_seen and flat and self._filled > 0
                  and not self.transactions.get_open_orders())
        self.set_runtime_statistic("Period complete", str(period))
        self.set_runtime_statistic("Execution complete", str(period and self._failed == 0
                                   and self._late_fills == 0 and self._unpriced == 0))
