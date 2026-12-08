"""Monthly, long-only, retrospective walk-forward comparison in QuantConnect Research.

Only aggregated diagnostics leave the notebook. The enrollment panel, signals, labels,
and order schedules stay in the project's Object Store. Reuse the frozen prepared
panel for every model. The annual model fit precedes each year's first market open.
"""
import gzip
import hashlib
import io
import json
import math
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
from AlgorithmImports import DataNormalizationMode, Resolution, SecurityIdentifier, Symbol


# Reviewed against Factor Test History. Entries differing from the ledger name are
# candidate Object Store mappings, not proof of vintage equality with the 4/4 run.
FILES = {
    "short_interest_finra_spy_quintiles": "short_interest",
    "technical_volume_sd_36m": "volume_sd_36m",
    "technical_bid_ask_spread_cs": "bid_ask_spread_cs",
    "fundamental_gross_profits_to_assets": "gross_profits_to_assets",
    "fundamental_cash_based_operating_profitability": "cash_based_operating_profitability",
    "fundamental_investment_to_revenue_vs_own_mean": "investment_to_revenue_vs_own_mean",
    "fundamental_rd_to_market_value": "rd_to_market_value",
    "fundamental_operating_profitability_rd_adjusted": "operating_profitability_rd_adjusted",
    "fundamental_sales_to_price": "sales_to_price",
    "fundamental_composite_equity_issuance_5y": "composite_equity_issuance_5y",
    "momseason_06_10y_spy_monthly_deciles": "mom_season_6_10y",
    "fundamental_intangible_return_bm": "intangible_return_bm",
    "fundamental_intangible_return_cfp": "intangible_return_cfp",
    "MomSeason11YrPlus": "ruiming_li_v3_run3_momseason11yrplus",
}
for _name in (
    "fundamental_assets_to_market", "fundamental_book_equity_growth",
    "fundamental_net_debt_to_price", "fundamental_capex_change_industry_adjusted",
    "fundamental_intangible_return_sales", "fundamental_equity_duration",
    "price_trend_factor", "price_momentum_off_season_6y_10y", "fundamental_convertible_debt",
    "price_idiosyncratic_skewness_ff3_1m", "price_beta_vix_change",
    "price_long_run_reversal_13m_36m", "fundamental_organizational_capital",
    "price_momentum_off_season_11y_15y",
):
    FILES[_name] = _name

CORE = (
    "short_interest_finra_spy_quintiles", "technical_bid_ask_spread_cs",
    "fundamental_investment_to_revenue_vs_own_mean", "fundamental_sales_to_price",
    "fundamental_composite_equity_issuance_5y", "fundamental_assets_to_market",
    "fundamental_capex_change_industry_adjusted", "fundamental_equity_duration",
    "price_trend_factor", "fundamental_convertible_debt", "price_idiosyncratic_skewness_ff3_1m",
    "price_beta_vix_change", "price_long_run_reversal_13m_36m",
)
FEATURES = CORE + tuple(f for f in FILES if f not in CORE)
FIRST_YEAR = 2011
TEST_YEARS = tuple(range(2020, 2026))
MODELS = ("ridge", "logistic", "rf", "lgb", "xgb")
VARIANTS = ("core13", "all28")
BATCH_SIZE = 60
SEED = 4756
_BOUND_BOOK = None
_SPY_UNIVERSE = None


def _key(pid, file):
    return f"columbia-factors/{int(pid)}/ml-20261201-v1/{file}"


def _save_json(store, key, obj):
    if not store.save(key, json.dumps(obj, separators=(",", ":"), allow_nan=False)):
        raise IOError("Object Store did not save " + key)


def _save_arrays(store, key, **arrays):
    stream = io.BytesIO()
    np.savez_compressed(stream, **arrays)
    if not store.save_bytes(key, stream.getvalue()):
        raise IOError("Object Store did not save " + key)


def _arrays(store, key):
    with np.load(io.BytesIO(bytes(store.read_bytes(key))), allow_pickle=False) as data:
        return {name: data[name] for name in data.files}


def _sid(symbol):
    return str(symbol.id) if hasattr(symbol, "id") else str(symbol)


def _ny(times):
    times = pd.DatetimeIndex(times)
    return times.tz_convert("America/New_York").tz_localize(None) if times.tz is not None else times


def _session_dates(times):
    return (_ny(times) - pd.Timedelta(microseconds=1)).normalize()


def _calendar(qb, pid):
    store = qb.object_store
    key = _key(pid, "cache/calendar.json")
    if store.contains_key(key):
        return json.loads(store.read(key))
    spy = qb.add_equity("SPY", Resolution.DAILY).symbol
    bars = qb.history(spy, datetime(2010, 12, 1), datetime(2026, 1, 8),
                      Resolution.DAILY, fill_forward=False)
    days = _session_dates(bars.index.get_level_values("time")).unique().sort_values()
    first = pd.Series(days, index=days).groupby(days.to_period("M")).min()
    calendar = []
    for month in pd.period_range("2011-01", "2025-12", freq="M"):
        entry = first.loc[month]
        idx = days.get_loc(entry)
        if idx == 0:
            raise ValueError("No preceding SPY trading session")
        previous, exit_day = days[idx-1], first.loc[month+1]
        calendar.append([d.strftime("%Y-%m-%d") for d in (entry, previous, exit_day)])
    _save_json(store, key, calendar)
    return calendar


def prepare_universe(qb, project_id, year):
    """Cache one year's actual, time-available SPY membership, not current constituents."""
    key = _key(project_id, f"cache/universe_{year}.npz")
    if qb.object_store.contains_key(key):
        return
    calendar = [c for c in _calendar(qb, project_id) if int(c[0][:4]) == year]
    if len(calendar) != 12:
        raise ValueError("Expected 12 formation dates")
    global _BOUND_BOOK, _SPY_UNIVERSE
    if _BOUND_BOOK is not qb:
        spy = qb.add_equity("SPY", Resolution.DAILY).symbol
        _SPY_UNIVERSE = qb.add_universe(qb.universe.etf(spy))
        _BOUND_BOOK = qb
    history = qb.universe_history(_SPY_UNIVERSE, datetime(year-1, 10, 1), datetime(year, 12, 10), flatten=True)
    times = _ny(history.index.get_level_values("time"))
    ids = history.index.get_level_values("symbol").map(_sid)
    dates, lags, exits, sids = [], [], [], []
    for day, lag, exit_day in calendar:
        cutoff = pd.Timestamp(day) + pd.Timedelta(hours=9, minutes=15)
        stamp = times[times < cutoff].max()
        if pd.isna(stamp):
            raise ValueError("No known membership before " + day)
        members = sorted(set(ids[times == stamp]))
        if len(members) < 350:
            raise ValueError(f"Unexpectedly small SPY snapshot at {day}: {len(members)}")
        dates.extend([day] * len(members))
        lags.extend([lag] * len(members))
        exits.extend([exit_day] * len(members))
        sids.extend(members)
    _save_arrays(qb.object_store, key, day=dates, lag=lags, exit=exits, sid=sids)


def _base(qb, pid):
    key = _key(pid, "cache/base.npz")
    if not qb.object_store.contains_key(key):
        parts = []
        for year in range(FIRST_YEAR, TEST_YEARS[-1] + 1):
            prepare_universe(qb, pid, year)
            parts.append(_arrays(qb.object_store, _key(pid, f"cache/universe_{year}.npz")))
        _save_arrays(qb.object_store, key, **{c: np.concatenate([p[c] for p in parts]) for c in parts[0]})
    return _arrays(qb.object_store, key)


def prepare_features(qb, project_id, start=0, stop=28):
    """Ingest finite raw signal values for previous-session keys. No trading-position sign flip."""
    base = _base(qb, project_id)
    index = pd.MultiIndex.from_arrays([base["lag"], base["sid"]])
    if not index.is_unique:
        raise ValueError("Duplicate pool keys")
    date_set = set(base["lag"])
    for name in FEATURES[start:stop]:
        cache = _key(project_id, f"cache/features/{name}.npz")
        if qb.object_store.contains_key(cache):
            continue
        source = "columbia-factors/" + FILES[name] + ".gz"
        payload = bytes(qb.object_store.read_bytes(source))
        values = np.full(len(index), np.nan, np.float64)
        with gzip.GzipFile(fileobj=io.BytesIO(payload)) as file:
            if not file.readline().startswith(b"window,"):
                file.seek(0)
            chunks = pd.read_csv(file, usecols=["session", "target", "value"],
                                 dtype={"session": str, "target": str}, chunksize=100000)
            for part in chunks:
                days = part["session"].str.slice(0, 10)
                take = days.isin(date_set)
                if not take.any():
                    continue
                selected = part.loc[take]
                pos = index.get_indexer(pd.MultiIndex.from_arrays([days.loc[take], selected["target"]]))
                numbers = pd.to_numeric(selected["value"], errors="coerce").to_numpy(dtype=float)
                keep = (pos >= 0) & np.isfinite(numbers)
                found = pos[keep]
                if len(np.unique(found)) != len(found) or np.isfinite(values[found]).any():
                    raise ValueError("Duplicate finite feature rows: " + name)
                values[found] = numbers[keep]
        if not np.isfinite(values).any():
            raise ValueError("No matching in-pool values: " + name)
        _save_arrays(qb.object_store, cache, value=values, sha256=hashlib.sha256(payload).hexdigest())


def prepare_prices(qb, project_id, start_batch=0, stop_batch=None):
    """Cache adjusted entry/exit opens. Unpriced exits are retained as unknown outcomes."""
    base = _base(qb, project_id)
    # PythonNET requires native str for SecurityIdentifier.parse and Symbol.
    all_ids = sorted(set(base["sid"].tolist()))
    n_batches = math.ceil(len(all_ids)/BATCH_SIZE)
    for batch in range(start_batch, min(stop_batch or n_batches, n_batches)):
        key = _key(project_id, f"cache/prices_{batch}.npz")
        if qb.object_store.contains_key(key):
            continue
        ids = all_ids[batch*BATCH_SIZE:(batch+1)*BATCH_SIZE]
        pos = np.flatnonzero(np.isin(base["sid"], ids))
        lookup_days = set(base["day"][pos]) | set(base["exit"][pos])
        symbols = [Symbol(SecurityIdentifier.parse(s), s.split(" ")[0]) for s in ids]
        quotes = {}
        # Keep request memory bounded even on smaller Research nodes.
        for from_year, to_year in ((2011, 2016), (2016, 2021), (2021, 2027)):
            begin = datetime(from_year, 1, 1)
            end = min(datetime(to_year, 1, 1), datetime(2026, 1, 8))
            bars = qb.history(symbols, begin, end, Resolution.DAILY, fill_forward=False,
                              data_normalization_mode=DataNormalizationMode.ADJUSTED)
            if bars.empty:
                continue
            days = _session_dates(bars.index.get_level_values("time")).strftime("%Y-%m-%d")
            take = days.isin(lookup_days)
            for date, symbol, price in zip(days[take], bars.index.get_level_values("symbol")[take],
                                           bars.loc[take, "open"]):
                if np.isfinite(price) and price > 0:
                    quotes[(date, _sid(symbol))] = float(price)
        sid = base["sid"][pos]
        entries = [quotes.get(k, np.nan) for k in zip(base["day"][pos], sid)]
        exits = [quotes.get(k, np.nan) for k in zip(base["exit"][pos], sid)]
        if not np.isfinite(entries).any():
            raise ValueError(f"No matching price rows in batch {batch}")
        _save_arrays(qb.object_store, key, pos=pos, entry=entries, exit=exits)
    return n_batches


def prepare(qb, project_id):
    """Create or reload the frozen common training panel. All phase caches are restartable."""
    store = qb.object_store
    key = _key(project_id, "cache/panel.npz")
    summary_key = _key(project_id, "panel_summary.json")
    if store.contains_key(key) and store.contains_key(summary_key):
        saved = json.loads(store.read(summary_key))
        print(json.dumps({k: v for k, v in saved.items() if k not in ("features", "core_features", "feature_source_sha256")}))
        return saved
    base = _base(qb, project_id)
    prepare_features(qb, project_id)
    n_batches = prepare_prices(qb, project_id)
    entries = np.full(len(base["day"]), np.nan)
    exits = entries.copy()
    for batch in range(n_batches):
        part = _arrays(store, _key(project_id, f"cache/prices_{batch}.npz"))
        entries[part["pos"]] = part["entry"]
        exits[part["pos"]] = part["exit"]
    signals, fingerprints = {}, {}
    for name in FEATURES:
        part = _arrays(store, _key(project_id, f"cache/features/{name}.npz"))
        signals[name] = part["value"]
        fingerprints[name] = str(part["sha256"].item())
    frame = pd.DataFrame(signals)
    has = frame.notna()
    common = has[list(CORE)].all(axis=1) & (has.sum(axis=1) >= 20)
    selected = common.to_numpy()
    if not selected.any():
        raise ValueError("Common universe has no observations")
    # Cross-sectional feature normalization uses only stocks in the known membership
    # and finite factor values at that time. Preserve missingness as separate inputs.
    ranks = frame.groupby(base["day"], sort=False).rank(method="average", pct=True) - 0.5
    masked = ~np.isfinite(ranks.to_numpy())
    matrix = ranks.fillna(0.0).to_numpy(dtype=np.float32)
    labels = exits / entries - 1
    summary = {
        "months": len(set(base["day"])), "membership_rows": len(selected),
        "eligible_rows": int(selected.sum()), "rows_with_valid_labels": int(np.isfinite(labels[selected]).sum()),
        "eligible_missing_entry": int(np.isnan(entries[selected]).sum()),
        "eligible_missing_exit": int(np.isnan(exits[selected]).sum()),
        "first_eligible_formation": str(min(base["day"][selected])),
        "signal_lag_trading_sessions": 1, "feature_source_sha256": fingerprints,
        "features": list(FEATURES), "core_features": list(CORE),
        "covered_months_in_test": int(len(set(base["day"][selected & (base["day"] >= "2020")]))),
    }
    _save_arrays(store, key, day=base["day"][selected], sid=base["sid"][selected],
                 exit=base["exit"][selected], label=labels[selected],
                 X=matrix[selected], missing=masked[selected, len(CORE):],
                 all_months=np.unique(base["day"]))
    _save_json(store, summary_key, summary)
    print(json.dumps({k: v for k, v in summary.items() if k not in ("features", "core_features", "feature_source_sha256")}))
    return summary


def _estimator(name):
    if name == "ridge":
        from sklearn.linear_model import Ridge
        return Ridge(alpha=10, solver="lsqr", tol=1e-6)
    if name == "logistic":
        from sklearn.linear_model import LogisticRegression
        return LogisticRegression(C=0.5, max_iter=400, random_state=SEED)
    if name == "rf":
        from sklearn.ensemble import RandomForestRegressor
        return RandomForestRegressor(n_estimators=60, max_depth=5, min_samples_leaf=50,
                                     max_features=0.7, random_state=SEED, n_jobs=2)
    if name == "lgb":
        from lightgbm import LGBMRegressor
        return LGBMRegressor(n_estimators=70, learning_rate=0.04, num_leaves=15, max_depth=4,
                             min_child_samples=60, verbosity=-1, random_state=SEED,
                             deterministic=True, force_col_wise=True, n_jobs=2)
    if name == "xgb":
        from xgboost import XGBRegressor
        return XGBRegressor(n_estimators=70, max_depth=4, learning_rate=0.04,
                            min_child_weight=60, objective="reg:squarederror",
                            tree_method="hist", random_state=SEED, n_jobs=2)
    raise ValueError("Unknown model: " + name)


def _panel(qb, pid):
    key = _key(pid, "cache/panel.npz")
    if not qb.object_store.contains_key(key):
        prepare(qb, pid)
    return _arrays(qb.object_store, key)


def run_fold(qb, project_id, model, variant, year, panel=None):
    """Train once as of January and score only that year's cohorts, including unknown future labels."""
    if model not in MODELS or variant not in VARIANTS or year not in TEST_YEARS:
        raise ValueError("Invalid model, feature set, or evaluation year")
    store = qb.object_store
    key = _key(project_id, f"cache/folds/{variant}_{model}_{year}.json")
    if store.contains_key(key):
        return json.loads(store.read(key))["training"]
    p = panel if panel is not None else _panel(qb, project_id)
    months = [str(d) for d in p["all_months"] if int(d[:4]) == year]
    if len(months) != 12:
        raise ValueError("Incomplete formation calendar for evaluation year")
    X = p["X"][:, :len(CORE)] if variant == "core13" else np.column_stack((p["X"], p["missing"]))
    y = p["label"]
    train = (p["exit"] < months[0]) & np.isfinite(y)
    train_days = np.unique(p["day"][train])
    if train.sum() < 500 or len(train_days) < 12:
        raise ValueError(f"Insufficient matured training history in {year}: {train.sum()} rows, {len(train_days)} months")
    if model == "logistic" and len(np.unique(y[train] > 0)) < 2:
        raise ValueError("Only one outcome class in training period")
    learner = _estimator(model)
    learner.fit(X[train], y[train] > 0 if model == "logistic" else y[train])
    training = {"year": year, "first_train_month": str(train_days[0]),
                "last_train_month": str(train_days[-1]), "last_train_label_exit": str(max(p["exit"][train])),
                "fit_cutoff": months[0], "train_months": len(train_days), "train_rows": int(train.sum())}
    picks, diagnostics = [], []
    for month in months:
        rows = np.flatnonzero(p["day"] == month)
        if not len(rows):
            picks.append({"date": month, "symbols": []})
            diagnostics.append({"date": month, "universe": 0, "picks": 0, "missing": 0,
                                "flat_missing": 0, "loss_missing": 0, "ic": None})
            continue
        score = learner.predict_proba(X[rows])[:, 1] if model == "logistic" else learner.predict(X[rows])
        if not np.isfinite(score).all():
            raise ValueError("Non-finite prediction")
        # Security ID breaks ties. Form the picks before reading any evaluation returns.
        order = np.lexsort((p["sid"][rows], -score))
        chosen = rows[order[:math.ceil(len(rows) / 10)]]
        picks.append({"date": month, "symbols": p["sid"][chosen].tolist()})
        returns = y[chosen]
        known = np.isfinite(returns)
        # Research-only forward-return sensitivities. The LEAN fill/portfolio run handles
        # delistings, corporate actions, cash, and trading costs for the strategy report.
        flat_missing = float(np.where(known, returns, 0.0).mean()) * 0.98
        loss_missing = float(np.where(known, returns, -1.0).mean()) * 0.98
        valid = np.isfinite(y[rows])
        ic = None
        if valid.sum() > 2 and np.ptp(score[valid]) > 0 and np.ptp(y[rows][valid]) > 0:
            ic = float(pd.Series(score[valid]).rank().corr(pd.Series(y[rows][valid]).rank()))
        diagnostics.append({"date": month, "universe": len(rows), "picks": len(chosen),
                            "missing": int((~known).sum()), "flat_missing": flat_missing,
                            "loss_missing": loss_missing, "ic": ic})
    _save_json(store, key, {"training": training, "picks": picks, "diagnostics": diagnostics})
    return training


def _metrics(returns):
    r = np.asarray(returns, dtype=float)
    wealth = np.r_[1.0, np.cumprod(1+r)]
    return {"total_return": float(wealth[-1]-1), "cagr": float(wealth[-1]**(12/len(r))-1),
            "sharpe_rf0": float(r.mean()/r.std(ddof=1)*np.sqrt(12)) if r.std(ddof=1) > 0 else None,
            "max_drawdown_monthly": float((wealth/np.maximum.accumulate(wealth)-1).min())}


def finish_model(qb, project_id, model, variant):
    """Verify all 72 cohorts, then publish an executable schedule and aggregate receipt."""
    if model not in MODELS or variant not in VARIANTS:
        raise ValueError("Invalid model or feature set")
    store = qb.object_store
    schedule, metrics, training = [], [], []
    for year in TEST_YEARS:
        fold = json.loads(store.read(_key(project_id, f"cache/folds/{variant}_{model}_{year}.json")))
        schedule.extend(fold["picks"])
        metrics.extend(fold["diagnostics"])
        training.append(fold["training"])
    expected = [r[0] for r in _calendar(qb, project_id) if 2020 <= int(r[0][:4]) <= 2025]
    if [m["date"] for m in schedule] != expected or len(expected) != 72:
        raise ValueError("Schedule does not cover all 72 expected months")
    for m in schedule:
        if len(m["symbols"]) != len(set(m["symbols"])):
            raise ValueError("Duplicate securities in schedule")
    if not any(m["symbols"] for m in schedule):
        raise ValueError("All formation months have zero investments")
    payload = json.dumps(schedule, separators=(",", ":"), allow_nan=False)
    picks_key = _key(project_id, f"{variant}_{model}.json")
    if not store.save(picks_key, payload):
        raise IOError("Object Store did not save LEAN schedule")
    if store.read(picks_key) != payload:
        raise IOError("Saved schedule differs from read-back")
    usable_ics = [m["ic"] for m in metrics if m["ic"] is not None]
    summary = {"variant": variant, "model": model, "formation_months": len(schedule),
               "months_invested": sum(bool(m["symbols"]) for m in schedule),
               "test_stock_months": sum(m["universe"] for m in metrics),
               "selected_stock_months": sum(m["picks"] for m in metrics),
               "selected_missing_open_to_open_label": sum(m["missing"] for m in metrics),
               "mean_monthly_rank_ic": float(np.mean(usable_ics)) if usable_ics else None,
               "rank_ic_months": len(usable_ics), "fit_folds": training,
               "research_gross_98pct_missing_return_zero": _metrics([m["flat_missing"] for m in metrics]),
               "research_gross_98pct_missing_return_minus_one": _metrics([m["loss_missing"] for m in metrics]),
               "schedule_sha256": hashlib.sha256(payload.encode()).hexdigest(),
               "schedule_key": picks_key}
    _save_json(store, _key(project_id, f"summary_{variant}_{model}.json"), summary)
    return summary


def run_model(qb, project_id, model):
    """Run and publish core13 and all28 for the same model; print only portfolio aggregates."""
    if model not in MODELS:
        raise ValueError("Invalid model")
    panel = _panel(qb, project_id)
    result = {}
    for variant in VARIANTS:
        for year in TEST_YEARS:
            run_fold(qb, project_id, model, variant, year, panel)
        result[variant] = finish_model(qb, project_id, model, variant)
        brief = {k: v for k, v in result[variant].items() if k != "fit_folds"}
        print(json.dumps(brief, allow_nan=False))
    return result
