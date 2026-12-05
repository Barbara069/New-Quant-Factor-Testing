from AlgorithmImports import *
from factor_inventory import INVENTORY
import gc
import gzip
import io
import json
import hashlib
from sklearn.linear_model import Lasso, LinearRegression
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler

# Exact acronym mapping; missing mappings remain explicitly unavailable.
ALIASES = {
    "TrendFactor": ["trend_factor", "price_trend_factor"],
    "STreversal": ["ruiming_streversal_37891397_run1"],
    "ChTax": ["fundamental_chtax_p37800560_run1", "ruiming_chtax_37891397_run1"],
    "IndRetBig": ["industry_return_big"],
    "ShareVol": ["share_volume"],
    "InvestPPEInv": ["investment_ppe_inventory"],
    "ShareIss1Y": ["share_issuance_1y"],
    "MomSeason11YrPlus": ["momentum_season_11y_15y", "ruiming_li_v3_run3_momseason11yrplus"],
    "MomSeason06YrPlus": ["mom_season_6_10y"],
    "AM": ["assets_to_market", "fundamental_assets_to_market"],
    "MomOffSeason": ["technical_mom_off_season_2_5y"],
    "ChEQ": ["book_equity_growth", "fundamental_book_equity_growth"],
    "MomSeason": ["mom_season"],
    "IntanCFP": ["intangible_return_cfp"],
    "MomOffSeason06YrPlus": ["momentum_off_season_6y_10y", "price_momentum_off_season_6y_10y"],
    "ConvDebt": ["convertible_debt", "fundamental_convertible_debt"],
    "CompEquIss": ["composite_equity_issuance_5y"],
    "EquityDuration": ["equity_duration", "fundamental_equity_duration"],
    "ReturnSkew3F": ["idiosyncratic_skewness_ff3_1m", "price_idiosyncratic_skewness_ff3_1m"],
    "IntanSP": ["intangible_return_sales", "fundamental_intangible_return_sales"],
    "IntanBM": ["intangible_return_bm"],
    "betaVIX": ["beta_vix_change", "price_beta_vix_change"],
    "VolSD": ["volume_sd_36m"],
    "LRreversal": ["long_run_reversal_13m_36m", "lr_reversal", "technical_lrreversal_36_13"],
    "CBOperProf": ["cash_based_operating_profitability"],
    "ChInvIA": ["capex_change_industry_adjusted", "fundamental_capex_change_industry_adjusted"],
    "Investment": ["investment_to_revenue_vs_own_mean"],
    "OrgCap": ["organizational_capital", "fundamental_organizational_capital"],
    "MaxRet": ["maxret_prev_calendar_month"],
    "SP": ["sales_to_price"],
    "GP": ["gross_profits_to_assets"],
    "NetDebtPrice": ["net_debt_to_price", "fundamental_net_debt_to_price"],
    "OperProfRD": ["operating_profitability_rd_adjusted"],
    "MomOffSeason11YrPlus": ["momentum_off_season_11y_15y", "price_momentum_off_season_11y_15y"],
    "RD": ["rd_to_market_value"],
    "BidAskSpread": ["bid_ask_spread_cs"],
    "NumEarnIncrease": ["earnings_increase_streak"],
    "ShortInterest": ["short_interest", "alternative_short_interest_ratio_p37800560_run2"],
}
RETURN_ALIASES = {names[0]: acronym for acronym, names in ALIASES.items()}
FF_FIELDS = {
    "FF_MKT": "marketexcessreturn", "FF_SMB": "smb", "FF_HML": "hml",
    "FF_RMW": "rmw", "FF_CMA": "cma", "FF_MOM": "momentum",
}
START = datetime(2014, 1, 1)
END = datetime(2025, 12, 31, 23, 59)
EVAL_START = datetime(2023, 1, 1)
METHOD_ID = "inventory151-ff6-lasso-v1-20261130"


def symbol_from_id(key):
    return Symbol(SecurityIdentifier.parse(key), key.split(" ")[0])


def summarize_series(returns):
    r = returns.dropna()
    if len(r) < 2 or r.std() <= 0:
        return {"observations": len(r)}
    wealth = (1 + r).cumprod()
    drawdown = wealth / wealth.cummax().clip(lower=1) - 1
    return {
        "observations": len(r), "annualized_mean": float(r.mean() * 252),
        "compound_return": float(wealth.iloc[-1] - 1),
        "sharpe_zero_rf": float(r.mean() / r.std() * np.sqrt(252)),
        "max_drawdown": float(drawdown.min()),
    }


class InventoryLassoStudy:
    """Historical saved signal values, not a claim to reconstruct unavailable inventory items."""

    def __init__(self, qb):
        self.qb = qb
        self.manifest = []
        self.features = []
        self.prediction_audit = {}
        self._predictions = {}
        self.spy = qb.add_equity("SPY", Resolution.DAILY).symbol
        self._prepare()

    def _monthly_saved_values(self, key):
        raw = bytes(self.qb.object_store.read_bytes(key))
        partials = []
        with gzip.GzipFile(fileobj=io.BytesIO(raw)) as source:
            source.readline()
            header = source.readline().decode().strip().split(",")
        wide = not {"target", "value"}.issubset(header)
        with gzip.GzipFile(fileobj=io.BytesIO(raw)) as source:
            options = {"skiprows": 1, "chunksize": 1000 if wide else 250000}
            if not wide:
                options.update(usecols=["session", "target", "value"],
                               dtype={"session": str, "target": str, "value": float})
            for chunk in pd.read_csv(source, **options):
                if wide:
                    chunk = chunk.rename(columns={chunk.columns[0]: "session"})
                    chunk = chunk.melt(id_vars="session", var_name="target", value_name="value")
                chunk = chunk[(chunk.session >= "2014-01-01") & (chunk.session < "2026-01-01")].dropna(subset=["value"])
                if chunk.empty:
                    continue
                chunk["month"] = pd.to_datetime(chunk.session).dt.to_period("M")
                partials.append(chunk.sort_values("session").groupby(["month", "target"], observed=True).tail(1))
        if not partials:
            return pd.DataFrame(columns=["month", "target", "session", "value"])
        result = pd.concat(partials, ignore_index=True).sort_values("session")
        result = result.groupby(["month", "target"], observed=True).tail(1)
        # Do not carry an old observation through a missing formation month.
        age = result["month"].dt.to_timestamp(how="end").dt.normalize() - pd.to_datetime(result.session)
        return result[age <= pd.Timedelta(days=7)].copy()

    def _prepare(self):
        keys = set(self.qb.object_store.keys)
        columns = []
        for record in INVENTORY:
            acronym = record["acronym"]
            choices = ALIASES.get(acronym, [])
            present = [f"columbia-factors/{n}.gz" for n in choices
                       if f"columbia-factors/{n}.gz" in keys]
            status = "NO_VERIFIED_SAVED_SERIES"
            cells = 0
            if present:
                monthly = self._monthly_saved_values(present[0])
                if not monthly.empty:
                    frame = monthly.set_index(["month", "target"])["value"].rename(acronym)
                    columns.append(frame)
                    cells = len(frame)
                    status = "SAVED_QC_ADAPTATION_AVAILABLE"
            self.manifest.append({
                "acronym": acronym, "status": status,
                "source": present[0] if present else "", "monthly_cells": cells,
                "definition": record["definition"],
            })
            gc.collect()
        if not columns:
            raise ValueError("No verified inventory signal histories are available")
        panel = pd.concat(columns, axis=1).replace([np.inf, -np.inf], np.nan)
        if "GP" not in panel:
            raise ValueError("The prespecified historical GP target universe is unavailable")
        panel = panel[panel.GP.notna()].copy()
        self.features = list(panel.columns)
        # Monthly cross-sectional ranks make heterogeneous saved signal units comparable.
        panel[self.features] = panel[self.features].groupby(level="month").rank(pct=True) - 0.5
        panel = panel[panel[self.features].notna().mean(axis=1) >= 0.5].copy()

        bars = self.qb.history(self.spy, START, datetime(2026, 1, 10),
                               Resolution.DAILY, fill_forward=False)
        sessions = (pd.DatetimeIndex(bars.index.get_level_values("time")) -
                    pd.Timedelta(nanoseconds=1)).normalize().unique().sort_values()
        first = pd.Series(sessions, index=sessions.to_period("M")).groupby(level=0).min()
        # Prior-month input values become eligible only at the next month's first session, 09:00.
        panel = panel.reset_index()
        panel["formation_month"] = panel["month"] + 1
        panel["signal"] = panel.formation_month.map(first) + pd.Timedelta(hours=9)
        panel = panel[panel.signal.notna() & (panel.signal <= END)].copy()
        self.signal_calendar = pd.DatetimeIndex(first.to_numpy()) + pd.Timedelta(hours=9)

        self.ff_symbol = self.qb.add_data(FamaFrench, "FF", Resolution.DAILY).symbol
        raw_ff = self.qb.history(self.ff_symbol, START, datetime(2026, 1, 10),
                                  Resolution.DAILY, fill_forward=False)
        times = pd.DatetimeIndex(raw_ff.index.get_level_values("time"))
        self.ff_known = raw_ff[list(FF_FIELDS.values()) + ["riskfreerate"]].copy()
        self.ff_known.index = times
        self.ff_known = self.ff_known[~self.ff_known.index.duplicated(keep="last")].sort_index()
        self.ff_known.columns = list(FF_FIELDS) + ["RF"]
        self.ff_daily = self.ff_known.copy()
        self.ff_daily.index = self.ff_daily.index.normalize() - pd.Timedelta(days=1)
        # FF state predictors use only observations strictly before each 09:00 formation.
        states = []
        for signal in sorted(panel.signal.unique()):
            past = self.ff_known.loc[self.ff_known.index < signal, list(FF_FIELDS)].tail(21)
            if len(past) < 15:
                continue
            values = (1 + past).prod() - 1
            states.append(dict(signal=signal, **{"state_" + k: v for k, v in values.items()}))
        state_frame = pd.DataFrame(states)
        panel = panel.merge(state_frame, on="signal", how="inner", validate="many_to_one")
        self.features += ["state_" + k for k in FF_FIELDS]

        symbols = sorted(panel.target.unique())
        self.symbols = {key: symbol_from_id(key) for key in symbols}
        opens_parts = []
        for i in range(0, len(symbols), 150):
            batch = symbols[i:i+150]
            history = self.qb.history([self.symbols[k] for k in batch], START, datetime(2026,1,10),
                                      Resolution.DAILY, fill_forward=False)
            if history.empty:
                continue
            opens = history["open"].unstack("symbol")
            opens.index = (pd.DatetimeIndex(opens.index) - pd.Timedelta(nanoseconds=1)).normalize()
            opens.columns = [str(s.id) for s in opens.columns]
            opens_parts.append(opens.reindex(pd.DatetimeIndex(first.to_numpy())))
            gc.collect()
        self.monthly_opens = pd.concat(opens_parts, axis=1).sort_index()
        month_returns = self.monthly_opens.shift(-1) / self.monthly_opens - 1
        # The label ends at next month's open; it cannot train a prediction before that.
        label_end = dict(zip(first.iloc[:-1], first.iloc[1:] + pd.Timedelta(hours=9, minutes=30)))
        panel["target_return"] = [
            month_returns.at[pd.Timestamp(t).normalize(), k]
            if pd.Timestamp(t).normalize() in month_returns.index and k in month_returns
            else np.nan for t, k in zip(panel.signal, panel.target)]
        panel["label_end"] = panel.signal.dt.normalize().map(label_end)
        panel["label"] = panel.groupby("signal").target_return.rank(pct=True) - 0.5
        self.panel = panel
        payload = json.dumps(self.manifest)
        self.qb.object_store.save(f"barbara-lasso/{Globals.project_id}/inventory_audit.json", payload)
        print("INVENTORY_AUDIT", json.dumps({
            "requested": len(INVENTORY), "available_saved_adaptations": len(columns),
            "missing": len(INVENTORY)-len(columns), "ff_factors": len(FF_FIELDS),
            "stock_months": len(panel), "predictors": len(self.features),
            "universe": "historical targets with a valid saved GP signal; >=50pct feature coverage",
            "source_vintages": "saved adaptations, not original CRSP/Compustat replication",
        }))
        print("UNAVAILABLE_ACRONYMS", [r["acronym"] for r in self.manifest if r["status"] != "SAVED_QC_ADAPTATION_AVAILABLE"])

    def _select_fit(self, train, current):
        features = [c for c in self.features if train[c].notna().mean() >= 0.20]
        months = np.array(sorted(train.signal.unique()))
        # Expanding, strictly ordered folds; training labels must finish before validation starts.
        fold_points = [int(len(months)*x) for x in (0.55, 0.70, 0.85)]
        alphas = np.logspace(-4, -1, 10)
        losses = []
        for point in fold_points:
            validation_start = pd.Timestamp(months[point])
            validation_end = pd.Timestamp(months[min(point+4,len(months)-1)])
            a = train[(train.signal < validation_start) & (train.label_end < validation_start)]
            b = train[(train.signal >= validation_start) & (train.signal <= validation_end)]
            if len(a) < 500 or b.empty:
                continue
            imputer = SimpleImputer(strategy="median")
            scaler = StandardScaler()
            ax = scaler.fit_transform(imputer.fit_transform(a[features]))
            bx = scaler.transform(imputer.transform(b[features]))
            fold = []
            for penalty in alphas:
                model = Lasso(alpha=float(penalty), max_iter=3000, tol=1e-4)
                model.fit(ax, a.label)
                fold.append(float(np.mean((model.predict(bx)-b.label.to_numpy())**2)))
            losses.append(fold)
        if len(losses) < 2:
            raise ValueError("Insufficient time-ordered CV folds")
        loss = np.array(losses)
        mean, se = loss.mean(axis=0), loss.std(axis=0, ddof=1)/np.sqrt(len(loss))
        best = int(np.argmin(mean))
        chosen = np.flatnonzero(mean <= mean[best]+se[best])[-1]
        imputer = SimpleImputer(strategy="median")
        scaler = StandardScaler()
        tx = scaler.fit_transform(imputer.fit_transform(train[features]))
        cx = scaler.transform(imputer.transform(current[features]))
        model = Lasso(alpha=float(alphas[chosen]), max_iter=5000, tol=1e-4)
        model.fit(tx, train.label)
        selected = np.abs(model.coef_) > 1e-10
        prediction = model.predict(cx)
        post = prediction.copy()
        if selected.any():
            ols = LinearRegression().fit(tx[:, selected], train.label)
            post = ols.predict(cx[:, selected])
        return prediction, post, [f for f,s in zip(features, selected) if s], float(alphas[chosen])

    def compute(self, research, method="lasso"):
        end = pd.Timestamp(research.end)
        key = (method, pd.Timestamp(research.start), end)
        if key in self._predictions:
            return self._predictions[key].copy()
        output, audit = [], []
        signals = self.signal_calendar[(self.signal_calendar >= pd.Timestamp(research.start)) &
                                       (self.signal_calendar < end)]
        for signal in signals:
            current = self.panel[self.panel.signal.eq(signal)].copy()
            if current.empty:
                # Explicit flat row, so missing coverage does not carry an old portfolio forward.
                prior = self.panel[self.panel.signal.lt(signal)]
                known = prior[prior.signal.eq(prior.signal.max())].target
                output.append(pd.Series(0.0, index=[self.symbols[k] for k in known], name=signal))
                audit.append({"signal": str(signal), "status": "FLAT_MISSING_UNIVERSE"})
                continue
            train = self.panel[(self.panel.signal < signal) &
                               (self.panel.signal >= signal-pd.DateOffset(months=48)) &
                               (self.panel.label_end < signal)].dropna(subset=["label"])
            if train.signal.nunique() < 36 or len(train) < 2000:
                raise ValueError("Insufficient prior completed training labels")
            if not hasattr(self, "_monthly_fits"):
                self._monthly_fits = {}
            if signal not in self._monthly_fits:
                self._monthly_fits[signal] = self._select_fit(train, current)
            predictions, post, selected, penalty = self._monthly_fits[signal]
            values = post if method == "post_lasso" else predictions
            if np.ptp(values) <= 1e-12:
                position = np.zeros(len(values))
            else:
                ranks = pd.Series(values).rank(pct=True, method="average")
                long = ranks > 0.90
                short = ranks <= 0.10
                position = np.zeros(len(values))
                if long.sum() and short.sum():
                    position[long.to_numpy()] = len(values)*0.5/long.sum()
                    position[short.to_numpy()] = -len(values)*0.5/short.sum()
            # Continuous relative forecasts for IC; positions are produced separately in rule.
            scale = pd.Series(values).rank(pct=True, method="average") - 0.5
            if np.ptp(values) <= 1e-12:
                scale[:] = 0
            output.append(pd.Series(scale.to_numpy(), index=[self.symbols[k] for k in current.target], name=signal))
            audit.append({"signal": str(signal), "training_months": int(train.signal.nunique()),
                          "training_rows": len(train), "last_label": str(train.label_end.max()),
                          "selected": selected, "lambda": penalty, "status": "PREDICTED"})
            print("LASSO_MONTH", str(signal.date()), method, "selected", len(selected), flush=True)
        result = pd.DataFrame(output).sort_index()
        self.prediction_audit[key] = audit
        self.qb.object_store.save(f"barbara-lasso/{Globals.project_id}/training_audit_{method}_{pd.Timestamp(research.start):%Y%m%d}_{end:%Y%m%d}.json", json.dumps(audit))
        self._predictions[key] = result
        return result.copy()


def rule(values):
    """Top/bottom deciles, equal weights per leg; 50pct long and 50pct short, no leverage."""
    longs, shorts = values > 0.4, values <= -0.4
    n = values.notna().sum(axis=1)
    long_n, short_n = longs.sum(axis=1), shorts.sum(axis=1)
    positions = longs.mul(n*0.5/long_n.replace(0,np.nan),axis=0).fillna(0)
    positions -= shorts.mul(n*0.5/short_n.replace(0,np.nan),axis=0).fillna(0)
    both = (long_n > 0) & (short_n > 0)
    return positions.where(both, 0).where(values.notna())


def freeze_original_direction(research, factor, position_rule, name):
    """Write unchanged official V3 positions without choosing direction from test-period returns."""
    # Official save reverses a negative full-test return. Override only that export behavior,
    # in this export helper, leaving the official research and main files byte-identical.
    rows = research.tested_rows(factor, position_rule)
    held = rows.dropna(subset=["position"]).copy()
    from factor_research import portfolio_weights
    held["weight"] = portfolio_weights(held)
    held["benchmark"] = 1/held.groupby("session")["key"].transform("count")
    lines = []
    previous = None
    last_session = held.session.max()
    for session, group in held.groupby("session", sort=True):
        weights = {str(s.id): float(w) for s,w in zip(group.target,group.weight) if w != 0}
        benchmark = {str(s.id): float(w) for s,w in zip(group.target,group.benchmark)}
        state = (weights, benchmark)
        if state != previous or session == last_session:
            lines.append(json.dumps({"date":str(pd.Timestamp(session).date()),
                                     "weights":weights,"benchmark":benchmark}))
            previous = state
    # A dedicated key in this new project only; do not modify other projects' saved positions.
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    key = f"columbia-factors/{Globals.project_id}/{stamp}.json"
    if not research.qb.object_store.save(key,"\n".join(lines)):
        raise RuntimeError("Could not save V3 backtest positions")
    research.save_for_check(rows,name)
    print("ORIGINAL_DIRECTION_SAVE",stamp,"rows",len(lines))
    return stamp


def post_lasso_attribution(research, factor, position_rule, study):
    """Separate diagnostic: contemporaneous FF/QC-spread exposure attribution, never a new signal."""
    import statsmodels.api as sm
    from factor_research import return_series
    rows = research.tested_rows(factor, position_rule)
    returns, benchmark = return_series(rows)
    y = returns.resample("ME").apply(lambda x:(1+x.dropna()).prod()-1)
    ff = study.ff_daily.resample("ME").apply(lambda x:(1+x.dropna()).prod()-1)
    existing = research.dataset_returns.resample("ME").apply(lambda x:(1+x.dropna()).prod()-1)
    candidates = pd.concat([ff[list(FF_FIELDS)], existing],axis=1)
    # Only an exploratory 36-month evaluation is presently available; fit exposure diagnostics
    # on 24 prior monthly observations and score the next month. Do not claim paper's 48m replication.
    observations = pd.concat([y.rename("strategy"),ff.RF, candidates],axis=1)
    records = []
    for j in range(24,len(y)):
        train = observations.loc[y.index[:j]].tail(24)
        eligible = [c for c in candidates if train[c].notna().all() and train[c].std()>1e-10]
        if len(eligible)<6 or len(train.dropna(subset=["strategy","RF"]))<24:
            continue
        # Correlation pruning uses training data only. Protect the six FF series.
        selected_pool = []
        for c in eligible:
            if c in FF_FIELDS or not any(abs(train[c].corr(train[k]))>0.9 for k in selected_pool):
                selected_pool.append(c)
        x = train[selected_pool]
        scaler = StandardScaler().fit(x)
        tx = scaler.transform(x)
        target = train.strategy-train.RF
        # Conservative fixed penalty for descriptive exposure selection; not tuned for alpha.
        fitted = Lasso(alpha=0.005,max_iter=5000).fit(tx,target)
        chosen = [c for c,b in zip(selected_pool,fitted.coef_) if abs(b)>1e-10]
        chosen = chosen or ["FF_MKT"]
        ols = sm.OLS(target,sm.add_constant(train[chosen],has_constant="add")).fit(
            cov_type="HAC",cov_kwds={"maxlags":3})
        now = observations.loc[y.index[j]]
        if now[chosen].isna().any():
            continue
        unexplained = float(now.strategy-now.RF-np.dot(ols.params[chosen],now[chosen]))
        records.append({"month":str(y.index[j].date()),"selected":chosen,
                        "training_alpha":float(ols.params["const"]),
                        "training_alpha_t":float(ols.tvalues["const"]),
                        "forward_unexplained_return":unexplained})
    research.qb.object_store.save(f"barbara-lasso/{Globals.project_id}/post_lasso_diagnostic.json",
                                  json.dumps(records))
    print("ATTRIBUTION_DIAGNOSTIC",json.dumps({
        "forward_months":len(records),"window_months":24,
        "mean_forward_unexplained":float(np.mean([r["forward_unexplained_return"] for r in records])) if records else None,
        "caveat":"Research open-to-open returns versus FF calendar close-based factors; descriptive alignment approximation, not exact paper replication",
    }))
    return records
