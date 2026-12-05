from AlgorithmImports import *
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeRegressor
from xgboost import XGBRegressor
from lightgbm import LGBMRegressor


FEATURES = ["earnings_yield", "fcf_yield", "roic", "revenue_growth", "debt_equity",
            "momentum_1m", "momentum_6m", "momentum_12_2", "trend_200", "volatility_63"]


class MonthlyWalkForward:
    """Monthly historical-universe models; all market data remain in QuantConnect.

    A new strategy, not an exact reproduction of the class model. Each snapshot
    selects up to 100 liquid large-cap nonfinancial, non-real-estate stocks.
    The response is next-month open-to-open return minus the contemporaneous
    universe mean. Training uses up to five prior years and only labels already
    available before the signal. Model settings are fixed, not tuned on tests.
    """

    def __init__(self, qb: QuantBook):
        self.qb = qb
        self._snapshots = {}
        self._panels = {}
        self._calendars = {}
        self.audit = {}
        self.coverage = {}
        self._universe = qb.add_universe(self._select)
        self._spy = qb.add_equity("SPY", Resolution.DAILY)

    def _select(self, fundamentals: list[Fundamental]) -> list[Symbol]:
        eligible = [f for f in fundamentals if f.has_fundamental_data and
                    f.price > 5 and f.market_cap > 2e9 and f.dollar_volume > 1e7 and
                    f.asset_classification.morningstar_sector_code not in
                    [MorningstarSectorCode.FINANCIAL_SERVICES, MorningstarSectorCode.REAL_ESTATE]]
        return [f.symbol for f in sorted(eligible, key=lambda f: (-f.market_cap, str(f.symbol.id)))[:100]]

    def load_year(self, year: int, end: datetime) -> None:
        start = datetime(year, 1, 1)
        stop = min(datetime(year + 1, 1, 1), end)
        if stop <= start:
            return
        key = (year, stop)
        if key in self._snapshots:
            return
        groups = self.qb.universe_history(self._universe, start - timedelta(days=7), stop,
                                          date_rule=self.qb.date_rules.month_start("SPY"))
        rows = []
        for index, fundamentals in groups.items():
            stamp = pd.Timestamp(index[-1] if isinstance(index, tuple) else index)
            if stamp.tz is not None:
                stamp = stamp.tz_convert("America/New_York").tz_localize(None)
            signal = stamp.normalize() + pd.Timedelta(hours=9)
            if signal < pd.Timestamp(start) or signal >= pd.Timestamp(stop):
                continue
            for f in fundamentals:
                filing = f.financial_statements.file_date.value
                if filing == datetime.min or filing >= signal.to_pydatetime() or f.end_time > signal.to_pydatetime():
                    continue
                values = [f.valuation_ratios.earning_yield, f.valuation_ratios.fcf_yield,
                          f.operation_ratios.roic.value, f.operation_ratios.revenue_growth.value,
                          f.operation_ratios.total_debt_equity_ratio.value]
                values = [float(value) if np.isfinite(float(value)) else np.nan for value in values]
                if sum(np.isfinite(value) for value in values) < 3:
                    continue
                rows.append(dict(signal=signal, symbol=f.symbol, filing_date=filing,
                                 **dict(zip(FEATURES[:5], values))))
        self._snapshots[key] = pd.DataFrame(rows)
        self.coverage[key] = {"year": year, "monthly_snapshots": len({row["signal"] for row in rows}),
                              "eligible_stock_months": len(rows)}

    def panel(self, end: datetime) -> pd.DataFrame:
        if end in self._panels:
            return self._panels[end]
        frames = []
        for year in range(2017, end.year + 1):
            self.load_year(year, end)
            stop = min(datetime(year + 1, 1, 1), end)
            key = (year, stop)
            if key in self._snapshots and not self._snapshots[key].empty:
                frames.append(self._snapshots[key])
        if not frames:
            raise ValueError("No historical monthly fundamental coverage")
        panel = pd.concat(frames, ignore_index=True).drop_duplicates(["signal", "symbol"])
        symbols = sorted(set(panel["symbol"]), key=lambda symbol: str(symbol.id))
        # One vectorized historical preparation per cutoff, not a request per rebalance.
        bars = self.qb.history(symbols, datetime(2016, 1, 1), end, Resolution.DAILY,
                               fill_forward=False, data_normalization_mode=DataNormalizationMode.ADJUSTED)
        if bars.empty:
            raise ValueError("No historical price coverage")
        closes = bars["close"].unstack("symbol").sort_index()
        opens = bars["open"].unstack("symbol").sort_index()
        daily_returns = closes.pct_change(fill_method=None)
        features = {
            "momentum_1m": closes / closes.shift(21) - 1,
            "momentum_6m": closes / closes.shift(126) - 1,
            "momentum_12_2": closes.shift(21) / closes.shift(252) - 1,
            "trend_200": closes / closes.rolling(200, min_periods=200).mean() - 1,
            "volatility_63": daily_returns.rolling(63, min_periods=63).std() * np.sqrt(252),
        }
        # Build the monthly execution calendar independently of universe coverage.
        spy_bars = self.qb.history(self._spy, datetime(2017, 1, 1), end, Resolution.DAILY,
                                   fill_forward=False)
        trading_dates = (pd.DatetimeIndex(spy_bars.index.get_level_values("time")) -
                         pd.Timedelta(nanoseconds=1)).normalize()
        signal_calendar = pd.DatetimeIndex(trading_dates.unique()).sort_values() + pd.Timedelta(hours=9)
        known_rows = signal_calendar.searchsorted(pd.DatetimeIndex(panel["signal"]), side="left")
        available = known_rows < len(signal_calendar)
        panel = panel.loc[available].copy()
        panel["signal"] = signal_calendar[known_rows[available]].to_numpy()
        panel = panel.drop_duplicates(["signal", "symbol"], keep="last")
        month_starts = pd.Series(trading_dates, index=trading_dates).groupby(trading_dates.to_period("M")).min()
        self._calendars[end] = pd.DatetimeIndex(month_starts.to_numpy()) + pd.Timedelta(hours=9)
        following = dict(zip(month_starts.iloc[:-1], month_starts.iloc[1:]))
        open_sessions = (pd.DatetimeIndex(opens.index) - pd.Timedelta(nanoseconds=1)).normalize()
        opens.index = open_sessions
        pieces = []
        for signal, group in panel.groupby("signal", sort=True):
            names = group["symbol"].tolist()
            row = closes.index.searchsorted(signal, side="left") - 1
            if row < 0:
                continue
            group = group.copy()
            for name, table in features.items():
                group[name] = table.iloc[row].reindex(names).to_numpy()
            group["label_end"] = pd.NaT
            group["target"] = np.nan
            session = signal.normalize()
            next_session = following.get(session)
            if next_session is not None and session in opens.index and next_session in opens.index:
                start_open = opens.loc[session].reindex(names).to_numpy()
                end_open = opens.loc[next_session].reindex(names).to_numpy()
                observed = end_open / start_open - 1
                group["target"] = observed - np.nanmean(observed)
                group["label_end"] = next_session + pd.Timedelta(hours=9, minutes=30)
            pieces.append(group)
        result = pd.concat(pieces, ignore_index=True).replace([np.inf, -np.inf], np.nan)
        result = result.dropna(subset=FEATURES[5:])
        if not (result["filing_date"] < result["signal"]).all():
            raise ValueError("Fundamental availability invariant failed")
        self._panels[end] = result
        return result

    def compute(self, research, model_name: str) -> pd.DataFrame:
        panel = self.panel(research.end)
        output, audit = [], []
        groups = {signal: group for signal, group in panel.groupby("signal", sort=True)}
        for signal in self._calendars[research.end]:
            if signal < pd.Timestamp(research.start) or signal >= pd.Timestamp(research.end):
                continue
            current = groups.get(signal)
            if current is None:
                past = panel[panel["signal"] < signal]
                if past.empty:
                    raise ValueError("No previously known targets for a missing-universe flat month")
                latest = past[past["signal"] == past["signal"].max()]
                output.append(pd.Series(0.0, index=latest["symbol"], name=signal))
                audit.append({"signal": signal, "training_rows": 0, "training_months": 0,
                              "last_training_label": pd.NaT, "targets": len(latest),
                              "MSE": np.nan, "gross": 0.0, "net": 0.0})
                continue
            lower = signal - pd.DateOffset(years=5)
            train = panel[(panel["signal"] >= lower) & (panel["signal"] < signal) &
                          (panel["label_end"] < signal)].dropna(subset=["target"])
            if train["signal"].nunique() < 36 or len(train) < 2000:
                raise ValueError("At least 36 completed training months and 2000 stock-months are required")
            if model_name == "decision_tree":
                estimator = DecisionTreeRegressor(max_depth=3, min_samples_leaf=50, random_state=4511)
            elif model_name == "xgboost":
                estimator = XGBRegressor(max_depth=2, learning_rate=0.03, n_estimators=100,
                                         objective="reg:squarederror", random_state=4511, n_jobs=2)
            elif model_name == "lightgbm":
                estimator = LGBMRegressor(num_leaves=7, learning_rate=0.03, n_estimators=100,
                                          min_child_samples=50, random_state=4511, n_jobs=2, verbosity=-1)
            else:
                raise ValueError("Unknown model")
            model = make_pipeline(SimpleImputer(strategy="median", add_indicator=True),
                                  StandardScaler(), estimator)
            model.fit(train[FEATURES], train["target"])
            predictions = pd.Series(model.predict(current[FEATURES]), index=current["symbol"])
            ranks = predictions.rank(method="average")
            centered = ranks - ranks.mean()
            mean_absolute = centered.abs().mean()
            if mean_absolute == 0:
                positions = centered * 0
            else:
                positions = centered / mean_absolute
            positions.name = signal
            output.append(positions)
            prediction_error = np.nan
            observed = current.set_index("symbol")["target"].reindex(predictions.index)
            complete = observed.notna()
            if complete.any():
                prediction_error = float(np.mean((predictions[complete] - observed[complete]) ** 2))
            audit.append({"signal": signal, "training_rows": len(train),
                          "training_months": train["signal"].nunique(),
                          "last_training_label": train["label_end"].max(),
                          "targets": len(positions), "MSE": prediction_error,
                          "gross": float(positions.abs().mean()), "net": float(positions.mean())})
        if not output:
            raise ValueError("No monthly forecasts in evaluation window")
        self.audit[(model_name, research.end)] = pd.DataFrame(audit)
        return pd.DataFrame(output).sort_index()


def rule(values: pd.DataFrame) -> pd.DataFrame:
    """Values already encode bounded cross-sectional rank exposures in compute."""
    return values.copy()

