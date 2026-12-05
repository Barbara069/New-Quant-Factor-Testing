"""Order-level test of the crypto factor template, not live trading.

The original main.py was the default SPY buy-and-hold example; retained below.
Original: start 2020-01-01, end 2021-01-01, cash 100000,
add_equity('SPY', DAILY), set_holdings('SPY',1) if not invested.
"""
from AlgorithmImports import *
import json
from datetime import datetime, timedelta

class CryptoFactorBacktest(QCAlgorithm):
    def initialize(self):
        self._invalid=0
        self._trades=0
        self.set_time_zone(TimeZones.UTC)
        # quote-audit=1 runs a no-order historical price diagnostic on the selected LEAN build.
        self._quote_audit=self.get_parameter('quote-audit','0')=='1'
        if self._quote_audit:
            self.set_start_date(2024,2,12)
            self.set_end_date(2024,2,17)
            self.set_cash(100000)
            self.add_crypto('BTTUSD',Resolution.DAILY,Market.BITFINEX,fill_forward=False)
            self.log('QUOTE AUDIT ONLY: BTTUSD Bitfinex daily, no orders.')
            return
        self.set_start_date(2025,10,1)
        self.set_end_date(2026,10,14)
        self.set_cash(100000)
        self.set_brokerage_model(BrokerageName.BITFINEX,AccountType.MARGIN)
        self.settings.seed_initial_prices=True
        self.settings.minimum_order_margin_portfolio_percentage=0
        self.universe_settings.resolution=Resolution.MINUTE
        self.universe_settings.fill_forward=False
        key='crypto-factor-template/v1/targets.json'
        if not self.object_store.contains_key(key):
            self.quit('BLOCKED: run Crypto_Factor_Research.ipynb and save test targets first.')
            return
        payload=json.loads(self.object_store.read(key))
        if not payload.get('data_valid',False):
            self.quit('DATA AUDIT FAILED: historical OHLC scale discrepancies. Prior diagnostic backtest is not an accepted performance result.')
            return
        self._targets={datetime.fromisoformat(row['entry']).date():row['weights'] for row in payload['rows']}
        self._symbols={}
        self._invalid=0
        self._trades=0
        self._last_day=None
        self.add_crypto('BTCUSD',Resolution.MINUTE,Market.BITFINEX)
        # Historical exchange universe; the file records past-only target construction.
        self.add_universe(CryptoUniverse.bitfinex(self.select))
        self.schedule.on(self.date_rules.every_day(),self.time_rules.at(0,5),self.rebalance)
        self.log('SOURCE '+payload['source']+'; direction fixed on train; coverage UNKNOWN')

    def select(self,rows):
        # Subscribe one day ahead only to that day's known signals; not today's winner list.
        day=self.time.date()
        wanted=set(self._targets.get(day,{}))|set(self._targets.get(day+timedelta(days=1),{}))
        symbols=[]
        for row in rows:
            if row.symbol.value in wanted:
                self._symbols[row.symbol.value]=row.symbol
                symbols.append(row.symbol)
        symbols += [x.symbol for x in self.portfolio.values() if x.invested]
        return list(set(symbols))

    def rebalance(self):
        weights=self._targets.get(self.time.date())
        if weights is None: return
        targets=[]
        for ticker,weight in weights.items():
            symbol=self._symbols.get(ticker)
            if symbol is None or not self.securities[symbol].is_tradable or self.securities[symbol].price<=0:
                self._invalid+=1
                self.log('MISSING tradable quote '+ticker+' '+str(self.time))
                continue
            targets.append(PortfolioTarget(symbol,weight))
        # A missing leg is a failed execution, never silently presented as successful replication.
        if len(targets)!=len(weights): return
        self.set_holdings(targets,True)
        self._trades+=1

    def on_data(self,data):
        if getattr(self,'_quote_audit',False):
            for symbol,bar in data.bars.items():
                self.debug(f'QUOTE_AUDIT {symbol.value} start={bar.time} end={bar.end_time} open={bar.open} high={bar.high} low={bar.low} close={bar.close} volume={bar.volume}')

    def on_order_event(self,event):
        if event.status==OrderStatus.INVALID:
            self._invalid+=1
            self.log('INVALID ORDER '+str(event))

    def on_end_of_algorithm(self):
        self.log(f'TEMPLATE_BACKTEST_END rebalances={self._trades} invalid_or_missing={self._invalid}')
        self.log('Positive net return alone is NOT full pass; borrow history, delisting coverage remain UNKNOWN.')
