"""Build exact prior-session full Ridge scores for the 2026 cadence dates."""
import hashlib
import json
from datetime import datetime

import numpy as np
import pandas as pd
from AlgorithmImports import Resolution

import factor_holdout as holdout
import ml_research as base


HOLDOUT_PROJECT = 40479191
SOURCE_PROJECT = 40312832
PREFIX = "sp500-cadence-20261206"
FULL_SCHEDULE_SHA = "2ffeacd648c7ae748d4e7442833a0ac5d953eaa0254cd948bad4698a540f2313"
FULL_COEFFICIENTS_SHA = "35bca7cb2dd34108ffe4359defe1856e975f5d4ed6b91f7b96af8ab2ffe8d9d7"


def _path(pid, name):
    return f"columbia-factors/{int(pid)}/{PREFIX}/2026/{name}"


def _sha(content):
    return hashlib.sha256(content).hexdigest()


def _json_record(obj):
    return json.dumps(obj, separators=(",", ":"), allow_nan=False)


def _save_json(store, key, value):
    body = _json_record(value)
    if not store.save(key, body) or store.read(key) != body:
        raise IOError(f"Failed exact Object Store readback for {key}")


def _dates(sessions):
    dates = sorted(set(str(day) for day in sessions))
    if not dates or dates[0] < "2026-01-02" or dates[-1] > "2026-08-31":
        raise ValueError("Require valid dates in the 2026 holdout")
    return dates


def _pool(qb, pid, dates):
    store = qb.object_store
    path = _path(pid, "pool.json")
    panel_path = _path(pid, "pool.npz")
    if store.contains_key(path) and store.contains_key(panel_path):
        receipt = json.loads(store.read(path))
        if receipt["dates"] == dates:
            return base._arrays(store, panel_path), receipt
        raise ValueError("The 2026 cadence date set differs from the frozen pool")
    spy = qb.add_equity("SPY", Resolution.DAILY).symbol
    start = datetime(2025, 12, 10)
    end = datetime(2026, 9, 2)
    bars = qb.history(spy, start, end, Resolution.DAILY, fill_forward=False)
    sessions = base._session_dates(bars.index.get_level_values("time")).unique().sort_values()
    universe = qb.add_universe(qb.universe.etf(spy))
    history = qb.universe_history(universe, start, end, flatten=True)
    stamps = base._ny(history.index.get_level_values("time"))
    ids = history.index.get_level_values("symbol").map(base._sid)
    rows = {key: [] for key in ("date", "lag", "sid")}
    receipt = {"dates": dates, "snapshots": {}}
    for day in dates:
        decision = pd.Timestamp(day)
        pos = sessions.get_indexer([decision])[0]
        if pos <= 0:
            raise ValueError("SPY history does not contain the decision and previous session for " + day)
        lag = sessions[pos - 1].strftime("%Y-%m-%d")
        cutoff = decision + pd.Timedelta(hours=9, minutes=15)
        stamp = stamps[stamps < cutoff].max()
        if pd.isna(stamp):
            raise ValueError("No historical membership available for " + day)
        members = sorted(set(ids[stamps == stamp]))
        if len(members) < 350:
            raise ValueError("Unexpected historical pool size for " + day)
        rows["sid"].extend(members)
        rows["date"].extend([day] * len(members))
        rows["lag"].extend([lag] * len(members))
        receipt["snapshots"][day] = {"lag": lag, "membership_stamp": str(stamp), "members": len(members)}
    panel = {key: np.asarray(value, dtype=str) for key, value in rows.items()}
    base._save_arrays(store, panel_path, **panel)
    _save_json(store, path, receipt)
    return panel, receipt


def prepare_features(qb, pid, dates, start=0, stop=28):
    """Extract the exact date/SID matches from the same archives as the original Ridge."""
    dates = _dates(dates)
    pool, receipt = _pool(qb, pid, dates)
    if not 0 <= start < stop <= len(base.FEATURES):
        raise ValueError("Invalid feature batch")
    store = qb.object_store
    canonical = json.loads(store.read(base._key(SOURCE_PROJECT, "panel_summary.json")))
    if canonical["features"] != list(base.FEATURES) or canonical["core_features"] != list(base.CORE):
        raise ValueError("Canonical feature ordering differs")
    idx = pd.MultiIndex.from_arrays([pool["lag"], pool["sid"]])
    if not idx.is_unique:
        raise ValueError("Duplicate security and feature lag date")
    output = {}
    for feature in base.FEATURES[start:stop]:
        cache = _path(pid, f"features/{feature}.npz")
        audit_path = _path(pid, f"coverage/{feature}.json")
        if store.contains_key(cache) and store.contains_key(audit_path):
            output[feature] = json.loads(store.read(audit_path))
            continue
        source = "columbia-factors/" + base.FILES[feature] + ".gz"
        raw = bytes(store.read_bytes(source))
        digest = _sha(raw)
        if digest != canonical["feature_source_sha256"][feature]:
            raise ValueError("Factor source differs from the original frozen archive: " + feature)
        value, _, audit = holdout._scan(raw, idx)
        missing_dates = [d for d in dates if not np.isfinite(value[pool["date"] == d]).any()]
        if missing_dates:
            raise ValueError(f"Missing complete factor dates for {feature}: {missing_dates}")
        audit.update(
            source=source,
            archive_sha256=digest,
            dates_checked=len(receipt["dates"]),
            min_finite_in_pool=int(min(np.isfinite(value[pool["date"] == d]).sum() for d in dates)),
        )
        base._save_arrays(store, cache, value=value)
        _save_json(store, audit_path, audit)
        output[feature] = audit
    return output


def score(qb, pid, dates):
    """Use the frozen full January fit and independently match all eight monthly anchors."""
    dates = _dates(dates)
    store = qb.object_store
    pool, coverage = _pool(qb, pid, dates)
    columns = np.column_stack([
        base._arrays(store, _path(pid, f"features/{feature}.npz"))["value"]
        for feature in base.FEATURES
    ])
    valid, design, _ = holdout._get_design({"day": pool["date"]}, columns)
    original = base._arrays(store, base._key(SOURCE_PROJECT, "cache/panel.npz"))
    models, fit = holdout._fits(original)
    model, subset = models["full"]
    reference = json.loads(store.read(holdout.key(HOLDOUT_PROJECT, "manifest.json")))
    if subset is not None or fit["full_coef_sha256"] != FULL_COEFFICIENTS_SHA or fit != reference["settings"]:
        raise ValueError("The full 2026 fit differs from the previously validated fit")
    ref_meta = reference["schedules"]["full"]
    raw = store.read(ref_meta["key"])
    if _sha(raw.encode()) != FULL_SCHEDULE_SHA or ref_meta["sha256"] != FULL_SCHEDULE_SHA:
        raise ValueError("The published 2026 monthly anchor digest differs")
    picks = {row["date"]: row["symbols"] for row in json.loads(raw)}
    anchored_pool = {row["date"]: row["eligible_sha256"] for row in reference["months"] if row["date"] in picks}
    if len(picks) != 8 or not set(picks).issubset(dates):
        raise ValueError("The required 2026 monthly anchors are incomplete")
    forecast = {}
    for day in dates:
        day_rows = np.flatnonzero((pool["date"] == day) & valid)
        ids = pool["sid"][day_rows]
        if not len(ids) or len(set(ids)) != len(ids):
            raise ValueError("Invalid eligible 2026 pool for " + day)
        scores = model.predict(design[day_rows])
        if not np.isfinite(scores).all():
            raise ValueError("Nonfinite 2026 model scores for " + day)
        order = np.lexsort((ids, -scores))
        chosen = ids[order[:(len(ids) + 9) // 10]].tolist()
        pool_hash = _sha(_json_record({"date": day, "symbols": sorted(ids.tolist())}).encode())
        if day in picks and (chosen != picks[day] or pool_hash != anchored_pool[day]):
            raise ValueError("The 2026 pool or rankings differ from the published monthly anchor for " + day)
        forecast[day] = {
            "symbols": chosen,
            "eligible": len(ids),
            "eligible_sha256": pool_hash,
            "verified_monthly_anchor": day in picks,
            **coverage["snapshots"][day],
        }
    _save_json(store, _path(pid, "forecast.json"), forecast)
    return forecast
