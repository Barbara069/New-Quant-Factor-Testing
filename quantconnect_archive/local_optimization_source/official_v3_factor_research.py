# region imports
from AlgorithmImports import *
from IPython.display import Markdown, display
import gc
import gzip
import io
import json
import matplotlib.pyplot as plt
import warnings
from System import GC
# endregion

MONTH = 21                  # sessions in a month
T_STAT_NEEDED = 3.0         # the t-statistic a factor needs to pass a test
ROLLING_WINDOW = 6 * MONTH  # sessions in each window of the 6-month tests
COPY_CORRELATION = 0.7      # a rank correlation of daily returns this high with a dataset factor, in either direction, marks a copy of it
SHARED_INPUTS_KEY = "columbia-factors/shared/dataset_returns.npz"   # the dataset factors' daily return series, which the Factors Shared Inputs project builds from their positions
SYMBOLS_PER_REQUEST = 250   # symbols in each request for daily bars: a request needs many times the memory of the bars it returns
HOW_TO_READ = (
    "In the tables, **annual return** is the average daily return times 252, **t-stat** is that average's "
    "t-statistic and **sessions** is the number of sessions behind it. Every return runs from the first open "
    "after your factor's value is known to the open after that."
)


def release_memory() -> None:
    """Frees what the last history request left behind, which Python and .NET otherwise hold on to
    for a while: over many requests that adds up to more than the node has."""
    gc.collect()
    GC.Collect()


def to_new_york(times: pd.DatetimeIndex) -> pd.DatetimeIndex:
    """Timestamps labelled with a time zone, converted to New York time. Timestamps without one are
    taken as New York time, the clock the sessions use."""
    return times.tz_convert("America/New_York").tz_localize(None) if times.tz is not None else times


def session_dates(times: pd.DatetimeIndex) -> pd.DatetimeIndex:
    """The session date of each daily bar's time. A bar is stamped at its session's close, or at the
    midnight after it, so the moment before the stamp is in the session."""
    return (pd.DatetimeIndex(times) - pd.Timedelta(nanoseconds=1)).normalize()


def target_key(target) -> str:
    """A target's name in the rows: a security's identifier, which stays the same when its ticker changes."""
    return str(target.id) if hasattr(target, "id") else str(target)


def information_coefficients(rows: pd.DataFrame) -> pd.Series:
    """Each target's rank correlation, across the sessions, between its values and its next returns,
    as one number per session: the product of the two ranks, each measured against the target's
    own average in standard deviations, averaged over the session's targets. Averaged over the
    sessions, it is the targets' correlations averaged, and its t-statistic counts each session once."""
    tested = rows.dropna(subset=["value", "return"])
    ranks = tested.groupby("key")[["value", "return"]].rank()
    deviations = ranks - ranks.groupby(tested["key"]).transform("mean")
    variances = (deviations ** 2).groupby(tested["key"]).transform("mean")
    with np.errstate(divide="ignore", invalid="ignore"):
        standardized = deviations / np.sqrt(variances)
    # A target whose values or returns never change has no correlation.
    products = (standardized["value"] * standardized["return"]).replace([np.inf, -np.inf], np.nan)
    return products.groupby(tested["session"]).mean()


def portfolio_weights(rows: pd.DataFrame) -> pd.Series:
    """Each row's share of the portfolio: each target gets an equal share of the capital, and its
    position is how much of that share it holds, so 2 is twice the share."""
    return rows["position"] / rows["position"].groupby(rows["session"]).transform("count")


def return_series(rows: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
    """The factor's daily return, its positions' return on each session they have one, and
    buy-and-hold of its targets: an equal share of each target it has a position in, held long."""
    tested = rows.dropna(subset=["position", "return"])
    factor_returns = (portfolio_weights(tested) * tested["return"]).groupby(tested["session"]).sum(min_count=1)
    target_counts = tested.groupby("session")["return"].transform("count")
    return factor_returns, (tested["return"] / target_counts).groupby(tested["session"]).sum(min_count=1)


def summarize(daily_returns: pd.Series) -> pd.Series:
    """The annualized mean of a daily series and the t-statistic of the mean. A series that never
    changes, such as a factor that stays out, has no t-statistic."""
    daily_returns = daily_returns.dropna()
    with np.errstate(divide="ignore", invalid="ignore"):
        t_stat = daily_returns.mean() / daily_returns.std() * np.sqrt(len(daily_returns))
    return pd.Series({"annual return": daily_returns.mean() * 252, "t-stat": t_stat if np.isfinite(t_stat) else np.nan, "sessions": len(daily_returns)})


def sharpe_ratio(daily_returns: pd.Series) -> float:
    """The annualized Sharpe ratio of a daily return series, without a risk-free rate."""
    daily_returns = daily_returns.dropna()
    with np.errstate(divide="ignore", invalid="ignore"):
        return daily_returns.mean() / daily_returns.std() * np.sqrt(252)


def rolling_t_stats(daily_values: pd.Series) -> pd.Series:
    """The t-statistic of a daily series' mean over every window of ROLLING_WINDOW sessions. A window
    whose values never change has none."""
    windows = daily_values.dropna().rolling(ROLLING_WINDOW)
    with np.errstate(divide="ignore", invalid="ignore"):
        return (windows.mean() / windows.std() * np.sqrt(ROLLING_WINDOW)).replace([np.inf, -np.inf], np.nan).dropna()


def regression_sample(daily_returns: pd.Series, regressors: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, pd.DatetimeIndex]:
    """The sessions where the factor and every regressor have a return, as the factor's returns and
    the regressors with a column of ones for the intercept."""
    sample = pd.concat([daily_returns.rename("your factor"), regressors.dropna(axis=1, how="all")], axis=1).dropna()
    returns = sample["your factor"].to_numpy()
    return returns, np.column_stack([np.ones(len(sample)), sample.drop(columns="your factor").to_numpy()]), sample.index


def alpha_and_t_stat(returns: np.ndarray, regressors: np.ndarray) -> tuple[float, float]:
    """The intercept of a regression and its t-statistic. When the regressors explain the returns
    completely, the intercept is zero by construction and has no t-statistic: a factor that holds
    its target for a whole window earns exactly buy-and-hold there."""
    coefficients = np.linalg.lstsq(regressors, returns, rcond=None)[0]
    residuals = returns - regressors @ coefficients
    residual_variance = residuals @ residuals / (len(returns) - regressors.shape[1])
    if residual_variance <= 1e-12 * np.var(returns):
        return coefficients[0], np.nan
    return coefficients[0], coefficients[0] / np.sqrt(residual_variance * np.linalg.inv(regressors.T @ regressors)[0, 0])


def spanning_alpha(daily_returns: pd.Series, regressors: pd.DataFrame) -> tuple[float, float, int]:
    """The intercept, its t-statistic and the number of sessions when a daily return series is
    regressed on the regressors' return series at once."""
    returns, regressor_values, sessions = regression_sample(daily_returns, regressors)
    if len(sessions) <= regressor_values.shape[1]:
        return np.nan, np.nan, len(sessions)
    alpha, t_stat = alpha_and_t_stat(returns, regressor_values)
    return alpha, t_stat, len(sessions)


def rolling_alpha_t_stats(daily_returns: pd.Series, regressors: pd.DataFrame) -> pd.Series:
    """The alpha's t-statistic over every window of ROLLING_WINDOW sessions, on the sessions where
    every regressor has a return."""
    returns, regressor_values, sessions = regression_sample(daily_returns, regressors)
    t_stats = np.full(len(sessions), np.nan)
    for end in range(ROLLING_WINDOW - 1, len(sessions)):
        window_regressors = regressor_values[end - ROLLING_WINDOW + 1:end + 1]
        # A window where the regression has no single answer, such as a regressor that never
        # moves, gets no alpha.
        if np.linalg.matrix_rank(window_regressors) < window_regressors.shape[1]:
            continue
        t_stats[end] = alpha_and_t_stat(returns[end - ROLLING_WINDOW + 1:end + 1], window_regressors)[1]
    return pd.Series(t_stats, index=sessions).dropna()


def largest(t_stats: pd.Series) -> float:
    """The t-statistic that is largest in size, or NaN when there is none."""
    return t_stats[t_stats.abs().idxmax()] if not t_stats.empty else np.nan


def passing_stretches(t_stats: pd.Series, sessions: pd.DatetimeIndex) -> pd.DataFrame:
    """The stretches of sessions covered by the windows whose t-statistic passes, one row each: the
    first and last session and the t-statistic largest in size. Each t-statistic is stamped at the
    last session of its window, and the windows run over `sessions`."""
    passing = t_stats[t_stats.abs() > T_STAT_NEEDED]
    if passing.empty:
        return pd.DataFrame(columns=["from", "to", "best t-stat"])
    last_rows = sessions.get_indexer(passing.index)
    first_rows = last_rows - (ROLLING_WINDOW - 1)
    # Overlapping windows make one stretch. A window that starts after the one before it ends starts a new stretch.
    stretch_numbers = np.cumsum(np.r_[True, first_rows[1:] > last_rows[:-1]])
    windows = pd.DataFrame({"from": sessions[first_rows], "to": sessions[last_rows], "t-stat": passing.to_numpy()})
    return windows.groupby(stretch_numbers).agg(**{"from": ("from", "min"), "to": ("to", "max"), "best t-stat": ("t-stat", lambda t: t.loc[t.abs().idxmax()])})


def show(title: str, explanation: str, table: pd.DataFrame | None = None) -> None:
    """Shows a heading, how to read the result, and the result's table when it has one."""
    display(Markdown(f"### {title}\n\n{explanation}"))
    if table is not None:
        display(table.round(3))


class FactorResearch:
    """Checks a factor for look-ahead, tests it, and saves its positions for this project's backtest
    and its tested rows for the class check.

    A factor is a DataFrame of values: a row per time a value is known and a column per target. A
    pairs factor is a DataFrame indexed by the time and the pair's two stocks, a and b, with a value
    column and a hedge_ratio column. `rule` turns the values into positions. Without a rule, the
    values are the positions. Each target is judged only against its own history.

    For building a factor:
        start, end   the window the tests cover. Request data from before `start` for a lookback.
        spy          SPY
    """

    def __init__(self, qb: QuantBook, start: datetime, end: datetime | None = None) -> None:
        self.qb = qb
        self.start, self.end = start, end or datetime.now()
        # The sessions are SPY's. On each one, a target's return runs from its open to the next
        # session's open. SPY's closes from before the window give its 200-day average at the start.
        self.spy = qb.add_equity("SPY", Resolution.DAILY).symbol
        spy_bars = qb.history(self.spy, self.start - timedelta(days=400), self.end + timedelta(days=10), Resolution.DAILY).droplevel("symbol")
        self.calendar = session_dates(spy_bars.index)
        self.spy_closes = pd.Series(spy_bars["close"].to_numpy(dtype=float), index=self.calendar)
        self.sessions = self.calendar[(self.calendar >= pd.Timestamp(self.start).normalize()) & (self.calendar <= pd.Timestamp(self.end))].rename("session")
        self.session_opens = self.sessions + pd.Timedelta(hours=9, minutes=30)

        # The daily return series of every factor already in the dataset, which a new factor is
        # compared with
        shared = np.load(io.BytesIO(bytes(qb.object_store.read_bytes(SHARED_INPUTS_KEY))), allow_pickle=False)
        universe_times = pd.DatetimeIndex(shared["universe_times"])
        self.dataset_returns = self.by_session(pd.DataFrame(shared["dataset_spread_returns"], index=universe_times, columns=shared["dataset_spread_names"].tolist())).astype(float)
        # VIX for the regime results: on each session, its last close before the open
        vix = qb.add_index("VIX", Resolution.DAILY).symbol
        vix_closes = qb.history(vix, self.start - timedelta(days=10), self.end + timedelta(days=10), Resolution.DAILY)["close"].droplevel("symbol")
        self.vix = vix_closes.reindex(self.session_opens - pd.Timedelta(nanoseconds=1), method="ffill").set_axis(self.sessions).astype(float)
        print(f"{len(self.sessions)} sessions from {self.sessions[0]:%Y-%m-%d} to {self.sessions[-1]:%Y-%m-%d}, {self.dataset_returns.shape[1]} dataset factors to compare with, shared inputs built {shared['built']}")

    def by_session(self, daily_returns: pd.DataFrame) -> pd.DataFrame:
        """Rows of daily returns, each moved to the session whose open first follows its time, which
        is where its return starts."""
        first_sessions = self.session_opens.searchsorted(daily_returns.index, side="right")
        in_window = first_sessions < len(self.sessions)
        daily_returns = daily_returns[in_window].set_axis(self.sessions[first_sessions[in_window]])
        return daily_returns[~daily_returns.index.duplicated(keep="last")].reindex(self.sessions)

    def factor_rows(self, factor: pd.DataFrame, rule=None) -> pd.DataFrame:
        """The factor as rows: the time each value is known, the target, the value and the position.
        A pairs factor's rows also have the pair's two stocks, a and b, and the hedge ratio."""
        if factor.index.nlevels == 3:
            return self.pair_rows(factor, rule)
        if not isinstance(factor, pd.DataFrame):
            raise ValueError("Return a DataFrame with a row per time and a column per target, even when there's one target.")
        values = factor.astype(float)
        values.index = to_new_york(pd.DatetimeIndex(values.index)).rename("time")
        values = values[~values.index.duplicated(keep="last")].sort_index()
        values.columns = pd.Index(list(values.columns), name="target")
        rows = values.reset_index().melt(id_vars="time", var_name="target", value_name="value")
        if rule is not None:
            positions = rule(values).reindex(index=values.index, columns=values.columns).astype(float)
            rows["position"] = positions.reset_index().melt(id_vars="time", var_name="target", value_name="position")["position"].to_numpy()
            rows = rows.dropna(subset=["value", "position"], how="all")
        else:
            rows = rows.dropna(subset=["value"])
            rows["position"] = rows["value"]
        rows["key"] = rows["target"].map(target_key)
        return rows.reset_index(drop=True)

    def pair_rows(self, factor: pd.DataFrame | pd.Series, rule=None) -> pd.DataFrame:
        """A pairs factor as rows, with each pair as the target."""
        pairs = factor.to_frame("value") if isinstance(factor, pd.Series) else factor.copy()
        if "hedge_ratio" not in pairs:
            pairs["hedge_ratio"] = 1.0
        times = to_new_york(pd.DatetimeIndex(pairs.index.get_level_values(0)))
        pairs.index = pd.MultiIndex.from_arrays([times, pairs.index.get_level_values(1), pairs.index.get_level_values(2)], names=["time", "a", "b"])
        pairs = pairs[~pairs.index.duplicated(keep="last")]
        pairs = pairs.iloc[np.argsort(pairs.index.get_level_values("time"), kind="stable")]
        if rule is not None:
            positions = rule(pairs)
            positions = positions.reindex(pairs.index) if isinstance(positions, pd.Series) else pd.Series(positions, index=pairs.index)
        else:
            positions = pairs["value"]
        rows = pairs[["value", "hedge_ratio"]].astype(float).assign(position=positions.astype(float).to_numpy()).reset_index()
        rows = rows.dropna(subset=["value", "position"], how="all")
        rows["a_key"], rows["b_key"] = rows["a"].map(target_key), rows["b"].map(target_key)
        rows["key"] = rows["a_key"] + "|" + rows["b_key"]
        rows["target"] = list(zip(rows["a"], rows["b"]))
        return rows.reset_index(drop=True)

    def held(self, rows: pd.DataFrame) -> pd.DataFrame:
        """The rows held on each session of the window: on each session, the rows of the factor's
        latest time before the session's open. A target without a row at that time isn't held."""
        times = pd.DatetimeIndex(np.sort(rows["time"].unique()))
        latest = times.searchsorted(self.session_opens, side="left") - 1
        has_time = latest >= 0
        times_by_session = pd.DataFrame({"session": self.sessions[has_time], "time": times[latest[has_time]]})
        return times_by_session.merge(rows, on="time")

    def next_returns(self, symbols: list) -> pd.DataFrame:
        """Each symbol's return on each session of the window, from its open to the next session's
        open, from daily bars requested SYMBOLS_PER_REQUEST symbols at a time. A symbol without
        both opens has no return. The returns are held as 32-bit numbers, half the memory."""
        calendar = self.calendar[self.calendar >= self.sessions[0]]
        column_by_symbol = {symbol: column for column, symbol in enumerate(symbols)}
        opens = np.full((len(calendar), len(symbols)), np.nan, np.float32)
        for first in range(0, len(symbols), SYMBOLS_PER_REQUEST):
            bars = self.qb.history(symbols[first:first + SYMBOLS_PER_REQUEST], calendar[0].to_pydatetime(), (calendar[-1] + timedelta(days=1)).to_pydatetime(), Resolution.DAILY)
            release_memory()
            if bars.empty or "open" not in bars.columns:
                continue
            rows = calendar.get_indexer(session_dates(bars.index.get_level_values("time")))
            columns = np.array([column_by_symbol.get(symbol, -1) for symbol in bars.index.get_level_values("symbol")])
            has_cell = (rows >= 0) & (columns >= 0)
            opens[rows[has_cell], columns[has_cell]] = bars["open"].to_numpy(np.float32)[has_cell]
        returns = np.vstack([opens[1:] / opens[:-1] - 1, np.full((1, len(symbols)), np.nan, np.float32)])
        return pd.DataFrame(returns, index=calendar, columns=pd.Index(symbols)).reindex(self.sessions)

    def tested_rows(self, factor: pd.DataFrame, rule=None) -> pd.DataFrame:
        """The rows the tests use: one per session and target held, with the value, the position and
        the target's next return, from the first open after the value is known to the open after
        that. A pair's return is a's return minus the hedge ratio times b's."""
        rows = self.held(self.factor_rows(factor, rule))
        is_pairs = "a" in rows
        if is_pairs:
            keys = pd.concat([rows[["a_key", "a"]].set_axis(["key", "symbol"], axis=1), rows[["b_key", "b"]].set_axis(["key", "symbol"], axis=1)])
        else:
            keys = rows[["key", "target"]].set_axis(["key", "symbol"], axis=1)
        keys = keys.drop_duplicates("key")
        returns = self.next_returns(keys["symbol"].tolist()).to_numpy()
        key_index = pd.Index(keys["key"])
        session_rows = self.sessions.get_indexer(rows["session"])
        if is_pairs:
            a_returns = returns[session_rows, key_index.get_indexer(rows["a_key"])].astype(float)
            b_returns = returns[session_rows, key_index.get_indexer(rows["b_key"])].astype(float)
            rows["return"] = a_returns - rows["hedge_ratio"].to_numpy() * b_returns
        else:
            rows["return"] = returns[session_rows, key_index.get_indexer(rows["key"])].astype(float)
        return rows

    def test(self, compute, rule=None) -> pd.DataFrame | None:
        """Checks a factor for look-ahead, then tests it and shows the results. Returns the factor's
        values for `save` and `tested_rows`, or None when the factor has look-ahead."""
        factor = compute()
        if self.has_look_ahead(compute, rule, factor):
            return None
        rows = self.tested_rows(factor, rule)
        average_targets = rows.groupby("session")["key"].nunique().mean()
        display(Markdown(f"## Results for your factor\n\n{HOW_TO_READ} On average, your factor held {average_targets:.0f} target{'' if round(average_targets) == 1 else 's'} a session."))

        information_coefficients_by_session = information_coefficients(rows).reindex(self.sessions)
        factor_returns, buy_and_hold = return_series(rows)
        factor_returns = factor_returns.reindex(self.sessions)
        # The alpha is also over buy-and-hold of the factor's targets, so holding them can't be
        # mistaken for timing them.
        buy_and_hold_column = {"buy-and-hold of your targets": buy_and_hold.reindex(self.sessions)}
        regressors = self.dataset_returns.assign(**buy_and_hold_column)
        # Over the full period, a dataset factor earns 0 before its first return, since it held
        # nothing then. A factor with no return in the window is left out. The 6-month windows
        # below use only the sessions on which every dataset factor has a return.
        has_started = self.dataset_returns.notna().cummax()
        dataset_returns_from_start = self.dataset_returns.loc[:, has_started.any()].mask(~has_started, 0.0)
        alpha, alpha_t_stat, alpha_sessions = spanning_alpha(factor_returns, dataset_returns_from_start.assign(**buy_and_hold_column))
        ic_summary, return_summary = summarize(information_coefficients_by_session), summarize(factor_returns)
        # The rank correlation between the factor's returns and each dataset factor's, the largest
        # first in either direction. Each is over the sessions both have a return, and ranks keep
        # one extreme day from deciding it. The first one is the copy check. Returns that never
        # change, such as a factor that stays out, have no correlation.
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            correlations = self.dataset_returns.corrwith(factor_returns, method="spearman")
        correlations = correlations[correlations.abs().sort_values(ascending=False).index]
        most_correlated_factor, largest_correlation = (correlations.index[0], correlations.iloc[0]) if len(correlations) else (None, np.nan)
        # The IC, return and alpha t-stats over every 6-month window, stamped at its last session.
        rolling_tests = [rolling_t_stats(information_coefficients_by_session), rolling_t_stats(factor_returns), rolling_alpha_t_stats(factor_returns, regressors)]
        tests = pd.DataFrame({
            "value": [information_coefficients_by_session.mean(), return_summary["annual return"], alpha * 252, largest_correlation],
            "t-stat": [ic_summary["t-stat"], return_summary["t-stat"], alpha_t_stat, np.nan],
            "best 6-month t-stat": [largest(t_stats) for t_stats in rolling_tests] + [np.nan],
            "sessions": [ic_summary["sessions"], return_summary["sessions"], alpha_sessions,
                         (factor_returns.notna() & self.dataset_returns[most_correlated_factor].notna()).sum() if most_correlated_factor else 0],
        }, index=["IC, average", "Return series, annual return", "Alpha over the dataset's factors and buy-and-hold, annual return", "Largest return correlation with a dataset factor"])
        # A factor can work in either direction, so a test passes on the size of its t-stat. Over the
        # full period all three have to point the way the return series does, because a factor is
        # traded one way. A test also passes when its best 6-month window does, in either direction.
        passes_full_period = (tests["t-stat"].abs() >= T_STAT_NEEDED) & (np.sign(tests["t-stat"]) == np.sign(return_summary["t-stat"]))
        tests["passes"] = passes_full_period | (tests["best 6-month t-stat"].abs() > T_STAT_NEEDED)
        # The copy check has no t-stat. It passes on the size of the correlation.
        tests.loc[tests.index[-1], "passes"] = not abs(largest_correlation) >= COPY_CORRELATION
        show(
            "Tests your factor must pass",
            "Your factor must pass every row. A factor can work in either direction: a negative value means your positions "
            "lost money and the backtest trades them the other way. Each of the first three rows passes in either of two "
            f"ways: over the full period, with a t-stat of at least {T_STAT_NEEDED:g} or at most -{T_STAT_NEEDED:g} that has the "
            f"same sign as the return series; or in its best 6-month window, with a t-stat above {T_STAT_NEEDED:g} or below "
            f"-{T_STAT_NEEDED:g}. The best 6-month t-stat is the largest in size over every window of {ROLLING_WINDOW} sessions. "
            "**IC** is the rank correlation, across the sessions, between each target's values and its own next returns, "
            "averaged over your targets. The **return series** is your positions' daily return: each target gets an equal "
            "share of the capital, and its position is how much of that share it holds. **Alpha** is what is left of the "
            "return series after regressing it on the return series of every factor in the dataset and on buy-and-hold of "
            "your targets, an equal share of each held long, so holding them doesn't count as timing them. Over the full "
            "period, a dataset factor earns 0 before its first return, since the dataset held nothing in it then. The alpha's "
            "6-month windows use only the sessions on which every dataset factor has a return. The last row is the **copy check**: "
            "the rank correlation between your factor's daily returns and those of the dataset factor it's most correlated with, "
            "positively or negatively. Ranks keep one extreme day from deciding it. "
            f"It passes between -{COPY_CORRELATION:g} and {COPY_CORRELATION:g} over all the sessions your factor shares with "
            "that factor. A factor that fails it is a copy of that factor and is rejected whatever it earns.",
            tests.round(3).fillna(""),
        )
        self.plot_rolling_tests(rolling_tests, factor_returns)
        # The stretches of sessions that each test's passing 6-month windows cover. The IC's and the
        # return series' windows run over the sessions they have a value on, and the alpha's over
        # the sessions on which every dataset factor has a return.
        window_sessions = [information_coefficients_by_session.dropna().index, factor_returns.dropna().index, regression_sample(factor_returns, regressors)[2]]
        window_lines = []
        for name, t_stats, sessions in zip(["IC", "Return series", "Alpha"], rolling_tests, window_sessions):
            spans = [f"{stretch['from']:%Y-%m-%d} to {stretch['to']:%Y-%m-%d}, best t-stat {stretch['best t-stat']:.2f}" for _, stretch in passing_stretches(t_stats, sessions).iterrows()]
            window_lines.append(f"- **{name}:** {'; '.join(spans) if spans else 'none'}")
        show("6-month windows that passed",
             f"The stretches of sessions covered by the windows whose t-stat is above {T_STAT_NEEDED:g} or below -{T_STAT_NEEDED:g}, "
             "and the t-stat largest in size in each. A row passes in its best 6-month window when it lists a stretch.\n\n" + "\n".join(window_lines))

        copy_check = correlations.rename("rank correlation of daily returns").to_frame()
        copy_check["passes"] = ~(copy_check["rank correlation of daily returns"].abs() >= COPY_CORRELATION)
        show("Return correlation with the dataset's factors",
             "The rank correlation between your factor's daily returns and those of each factor already in the dataset, the "
             "largest first. The first row is the copy check above.", copy_check)

        # The Sharpe ratio, in the direction the backtest trades
        direction = 1 if factor_returns.mean() >= 0 else -1
        sharpe = sharpe_ratio(direction * factor_returns)
        buy_and_hold_sharpe = sharpe_ratio(buy_and_hold.reindex(factor_returns.dropna().index))
        show("Sharpe ratio",
             f"Your factor's Sharpe ratio is {sharpe:.2f}, against {buy_and_hold_sharpe:.2f} for buy-and-hold of your targets over "
             "the same sessions. These are before costs. The backtest shows the two after costs.")

        show("Results by period and regime",
             "Your factor's daily return on all sessions, in three sub-periods, when VIX is above or below its median, and when "
             "SPY closed above or below its 200-day average the session before. They decide nothing.",
             pd.DataFrame({test: summarize(daily_returns) for test, daily_returns in self.returns_by_period_and_regime(factor_returns).items()}).T)
        show("Turnover", f"On average, your factor trades {self.turnover(rows):.1%} of its portfolio each session.")
        return factor

    def has_look_ahead(self, compute, rule, factor: pd.DataFrame) -> bool:
        """Runs `compute` again with the window ending a year before the factor's last value, and
        shows the values and positions stamped before that end that came out differently. Only data
        from after a value's time can change it, so any difference is look-ahead. Returns whether
        there was any."""
        full_window_rows = self.factor_rows(factor, rule)
        full_end = self.end
        # `compute` requests its data through `research.end`. Moving the end to a year before the
        # factor's last value hides that year from it.
        self.end = (full_window_rows["time"].max() - pd.DateOffset(years=1)).normalize().to_pydatetime()
        try:
            early_factor = compute()
        finally:
            early_end, self.end = self.end, full_end
        columns = ["time", "key", "value", "position"]
        full_rows, early_rows = (rows.loc[rows["time"] < early_end, columns] for rows in (full_window_rows, self.factor_rows(early_factor, rule)))
        both = full_rows.merge(early_rows, on=["time", "key"], how="outer", suffixes=(", full window", ", window ending early"))
        # A cell differs when only one run has it, or when the two numbers aren't the same up to rounding.
        changed = pd.Series(False, index=both.index)
        for column in ["value", "position"]:
            full, early = both[f"{column}, full window"], both[f"{column}, window ending early"]
            changed |= (full.isna() != early.isna()) | (full.notna() & early.notna() & ~np.isclose(full, early, rtol=1e-9, atol=1e-12))
        if not changed.any():
            print(f"No look-ahead: with the window ending {early_end:%Y-%m-%d}, every value and position stamped before then came out the same.")
            return False
        display(Markdown(
            "### Look-ahead bias\n\n"
            f"Your factor has look-ahead bias. `compute` ran again with the window ending {early_end:%Y-%m-%d}. The value or position of "
            f"{changed.sum():,} of the {len(both):,} rows stamped before then came out differently. A value can only use data from before "
            "its time. Something in `compute` or `rule` reaches past it, such as a ranking or an average over the whole window. A history "
            "request that fills forward can do it too: it can give a stock that stops trading filled bars in one run and not the other, so "
            "request bars with `fill_forward=False`. The first differences are below. Fix your factor and run the cell again, because the "
            "tests only run once this check passes."))
        display(both[changed].sort_values("time").head(10).rename(columns={"key": "target"}).set_index(["time", "target"]))
        return True

    def plot_rolling_tests(self, rolling_tests: list[pd.Series], factor_returns: pd.Series) -> None:
        """Charts the IC, return and alpha t-stats over every window of ROLLING_WINDOW sessions, and the
        largest correlation of ranked returns with a dataset factor in each window."""
        tested_returns = factor_returns.dropna()
        # The returns are ranked over all the tested sessions, so one extreme day can't decide a
        # window, as in the copy check
        with np.errstate(divide="ignore", invalid="ignore"):
            rolling_correlations = self.dataset_returns.loc[tested_returns.index].rank().rolling(ROLLING_WINDOW).corr(tested_returns.rank())
        rolling_correlations = rolling_correlations.replace([np.inf, -np.inf], np.nan).dropna(how="all").abs().max(axis=1)
        panels = [(t_stats, label, (T_STAT_NEEDED, -T_STAT_NEEDED)) for t_stats, label in zip(rolling_tests, ["IC t-stat", "return t-stat", "alpha t-stat"])]
        panels.append((rolling_correlations, "largest |correlation|", (COPY_CORRELATION,)))
        figure, axes = plt.subplots(4, 1, figsize=(10, 9), sharex=True)
        for axis, (series, label, bars) in zip(axes, panels):
            # A test with fewer than ROLLING_WINDOW sessions has no windows to draw. A window without
            # a result, such as one where the factor stays out, leaves a gap in the line.
            if not series.empty:
                series.reindex(self.sessions).plot(ax=axis, linewidth=1)
            for bar in bars:
                axis.axhline(bar, color="grey", linestyle="--", linewidth=1)
            axis.set_ylabel(label)
        axes[0].set_title(f"Each test over the {ROLLING_WINDOW} sessions to each date")
        plt.show()

    def returns_by_period_and_regime(self, daily_returns: pd.Series) -> dict[str, pd.Series]:
        """A daily return series on all sessions, in three sub-periods of the sessions it has a return on,
        when VIX is above or below its median, and when SPY closed above or below its 200-day average
        the session before."""
        tested_sessions = daily_returns.dropna().index
        sub_periods = [tested_sessions[i * len(tested_sessions) // 3:(i + 1) * len(tested_sessions) // 3] for i in range(3)]
        spy_is_above_average = (self.spy_closes > self.spy_closes.rolling(200).mean()).shift(1, fill_value=False).reindex(self.sessions)
        returns_by_test = {"All sessions": daily_returns}
        returns_by_test |= {f"{period[0]:%Y-%m} to {period[-1]:%Y-%m}": daily_returns[period] for period in sub_periods if len(period)}
        returns_by_test |= {
            "VIX above its median": daily_returns[self.vix > self.vix.median()],
            "VIX below its median": daily_returns[self.vix <= self.vix.median()],
            "SPY above its 200-day average": daily_returns[spy_is_above_average],
            "SPY below its 200-day average": daily_returns[~spy_is_above_average],
        }
        return returns_by_test

    def turnover(self, rows: pd.DataFrame) -> float:
        """The average share of the portfolio traded each session: half the change in the weights, with
        the weights scaled so that their sizes add up to one on each session."""
        held = rows.dropna(subset=["position"])
        weights = portfolio_weights(held)
        with np.errstate(divide="ignore", invalid="ignore"):
            weights = weights / weights.abs().groupby(held["session"]).transform("sum")
        table = pd.DataFrame({"session": held["session"], "key": held["key"], "weight": weights}).pivot_table(index="session", columns="key", values="weight", aggfunc="sum")
        # From the first session the factor holds anything
        table = table.reindex(self.sessions[self.sessions >= table.index[0]]).fillna(0)
        return float(table.diff().abs().sum(axis=1).iloc[1:].mean() / 2)

    def save(self, factor: pd.DataFrame, rule, name: str) -> None:
        """Saves the factor for two readers. The class check gets the rows the tests used, under the
        factor's name in the dataset. This project's backtest gets the factor's portfolio weights: a
        line for each session on which they change, and the last session. Each line also holds
        buy-and-hold of the factor's targets. A factor can work in either direction, so the weights
        are reversed when the positions lost money in the tests."""
        rows = self.tested_rows(factor, rule)
        direction = 1 if return_series(rows)[0].mean() >= 0 else -1
        # The class check compares with the positions the backtest trades, so they're reversed with it
        self.save_for_check(rows.assign(position=direction * rows["position"]), name)
        held = rows.dropna(subset=["position"]).copy()
        held["weight"] = direction * portfolio_weights(held)
        held["benchmark"] = 1 / held.groupby("session")["key"].transform("count")
        # A pair held long is a dollar long a against the hedge ratio's dollars short b.
        if "a" in held:
            stock_rows = pd.concat([
                pd.DataFrame({"session": held["session"], "security_id": held["a_key"], "weight": held["weight"], "benchmark": held["benchmark"]}),
                pd.DataFrame({"session": held["session"], "security_id": held["b_key"], "weight": -held["weight"] * held["hedge_ratio"], "benchmark": -held["benchmark"] * held["hedge_ratio"]}),
            ])
        else:
            stock_rows = pd.DataFrame({"session": held["session"], "security_id": held["key"], "weight": held["weight"], "benchmark": held["benchmark"]})
        stock_rows = stock_rows.groupby(["session", "security_id"], sort=True)[["weight", "benchmark"]].sum().reset_index()

        lines, before, rebalances = [], None, 0
        sessions = pd.DatetimeIndex(stock_rows["session"].unique())
        for number, (session, session_rows) in enumerate(stock_rows.groupby("session", sort=True)):
            weights = {security_id: float(f"{weight:.10g}") for security_id, weight in zip(session_rows["security_id"], session_rows["weight"]) if weight != 0}
            benchmark = {security_id: float(f"{weight:.10g}") for security_id, weight in zip(session_rows["security_id"], session_rows["benchmark"])}
            if (weights, benchmark) != before or number == len(sessions) - 1:
                lines.append(json.dumps({"date": f"{session:%Y-%m-%d}", "weights": weights, "benchmark": benchmark}))
                rebalances += (weights, benchmark) != before
                before = (weights, benchmark)
        save_stamp = self.save_for_backtest(lines)
        if save_stamp:
            way = "as they are" if direction == 1 else "the other way, because they lost money in the tests"
            print(f"Saved it for this project's backtest as {save_stamp}. The backtest trades your positions {way}, and rebuilds the "
                  f"portfolio on the {rebalances} sessions they change, from {sessions[0]:%Y-%m-%d} to {sessions[-1]:%Y-%m-%d}.")

    def save_for_check(self, rows: pd.DataFrame, name: str) -> None:
        """Saves the rows the tests used, for the class check to compare the factor's C# class with: the
        window on the first line, then each session's targets with their values and the positions the
        backtest trades. A pair's row also has its two stocks and the hedge ratio."""
        targets = ["a_key", "b_key", "hedge_ratio"] if "a" in rows else ["key"]
        table = rows[["session", *targets, "value", "position"]].rename(columns={"key": "target", "a_key": "a", "b_key": "b"})
        text = f"window,{self.start:%Y-%m-%d},{self.end:%Y-%m-%d}\n" + table.to_csv(index=False, date_format="%Y-%m-%d", float_format="%.10g")
        key = f"columbia-factors/{name}.gz"
        saved = self.qb.object_store.save_bytes(key, gzip.compress(text.encode()))
        print(f"Saved {len(table):,} rows of {name} to {key} for the class check." if saved else f"The Object Store didn't save {key}")

    def save_for_backtest(self, lines: list[str]) -> str | None:
        """Saves the lines this project's backtest reads, and returns the name of the save."""
        # The backtest runs the newest file in this project's folder. Each save gets a key of its
        # own, named by when it was saved, because a backtest can go on reading the old contents of
        # a key that is saved again. The files saved before it are deleted.
        folder = f"columbia-factors/{Globals.project_id}/"
        for key in [key for key in self.qb.object_store.keys if key.startswith(folder)]:
            self.qb.object_store.delete(key)
        save_stamp = f"{datetime.now():%Y%m%d-%H%M%S}"
        if self.qb.object_store.save(f"{folder}{save_stamp}.json", "\n".join(lines)):
            return save_stamp
        print(f"The Object Store didn't save {folder}{save_stamp}.json")
        return None

