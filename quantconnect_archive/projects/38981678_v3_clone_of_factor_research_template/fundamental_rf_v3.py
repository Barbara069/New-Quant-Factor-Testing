"""Fundamental baseline + walk-forward Random Forest for V3.
Original scoring source: project 37643139 / fundamental.ipynb, STEP 8 and STEP 9.
Research trial: vendor filing-date/PIT and share-basis issues remain unresolved.
Historical SPY holdings are a proxy, not official S&P 500 membership.
No automatic submission or Object Store overwrite. Run run() in a research notebook.
"""
from AlgorithmImports import *
from datetime import datetime, timedelta
import gc
import hashlib
import numpy as np
import pandas as pd
from IPython.display import display, Markdown
from sklearn.ensemble import RandomForestRegressor
from factor_research import FactorResearch, session_dates

ORIGINAL_LOADER = "# STEP 8: Self-contained restart-safe bulk loader. Replaces slow individual-stock STEP 8 query.\n# Trial only: inspect candidates; factor choice and score weights are not final.\nfrom AlgorithmImports import *\nfrom datetime import datetime, timedelta\nimport numpy as np\nimport pandas as pd\nfrom IPython.display import display\n\ntrial_qb = QuantBook()\ntrial_qb.set_time_zone(TimeZones.NEW_YORK)\ntrial_symbols = [trial_qb.add_equity(t, Resolution.DAILY).symbol\n                 for t in ['AAPL', 'MSFT', 'NVDA']]\n# Time step: annual comparison of PIT snapshots, NOT two fiscal-period queries.\n# X uses data before t=2024-04-01 09:00 NY; earliest hypothetical order is 09:30.\n# Future y would be execution-to-next-rebalance return; no future y is loaded here.\ntrial_times = [datetime(2023, 4, 3, 9), datetime(2024, 4, 1, 9)]\ntrial_errors = []\n\ndef read_field(f, path):\n    try:\n        value = f\n        for part in path.split('.'):\n            value = getattr(value, part)\n        return value\n    except Exception as e:\n        trial_errors.append((str(f.symbol), path, str(e)[:120]))\n        return None\n\ndef number(f, path):\n    v = read_field(f, path)\n    try:\n        v = float(v)\n        return v if np.isfinite(v) else np.nan\n    except (TypeError, ValueError):\n        return np.nan\n\ndef date_value(f, path):\n    v = read_field(f, path)\n    try:\n        d = pd.Timestamp(datetime(v.year, v.month, v.day))\n        return d if d.year > 1900 else pd.NaT\n    except (AttributeError, ValueError):\n        return pd.NaT\n\n# Explicit periods: ROIC/growth=12M; shares=3M average; balance sheet=3M snapshot.\ntrial_fields = {\n    'earnings_yield': 'valuation_ratios.earning_yield',\n    'fcf_yield': 'valuation_ratios.fcf_yield',\n    'roic_12m': 'operation_ratios.roic.one_year',\n    'revenue_growth_12m': 'operation_ratios.revenue_growth.one_year',\n    'buyback_yield_vendor': 'valuation_ratios.buy_back_yield',\n    'ordinary_shares': 'financial_statements.balance_sheet.ordinary_shares_number.three_months',\n    'basic_avg_shares_3m': 'earning_reports.basic_average_shares.three_months',\n    'diluted_avg_shares_3m': 'earning_reports.diluted_average_shares.three_months',\n    'debt_3m': 'financial_statements.balance_sheet.total_debt.three_months',\n    'assets_3m': 'financial_statements.balance_sheet.total_assets.three_months'}\n\nscore_spec_df = pd.DataFrame([\n    ('earnings_yield', 'value', 1, 0.125),\n    ('fcf_yield', 'value', 1, 0.125),\n    ('roic_12m', 'quality', 1, 0.25),\n    ('revenue_growth_12m', 'growth', 1, 0.25),\n    ('debt_to_assets', 'balance_sheet', -1, 0.25)\n], columns=['feature', 'pillar', 'direction', 'weight'])\n\n\nmonthly_times = []\nmonthly_hours = trial_qb.securities[trial_symbols[0]].exchange.hours\nfor month in pd.date_range('2015-01-01', '2025-12-01', freq='MS'):\n    day = month.to_pydatetime()\n    while not monthly_hours.is_date_open(day, extended_market_hours=False):\n        day += timedelta(days=1)\n    monthly_times.append(day.replace(hour=9, minute=0))\n\nMIN_INDUSTRY_PEERS = 5\nclassification_paths = {\n    'sector_code': 'asset_classification.morningstar_sector_code',\n    'industry_group_code': 'asset_classification.morningstar_industry_group_code',\n    'industry_code': 'asset_classification.morningstar_industry_code'}\ndef classification_names(enum_type):\n    mapping = {}\n    for name in dir(enum_type):\n        if name.startswith('_'):\n            continue\n        try:\n            code = int(getattr(enum_type, name))\n            if code > 0:\n                mapping.setdefault(code, name)\n        except (TypeError, ValueError):\n            pass\n    return mapping\nclassification_maps = {\n    'sector_code': classification_names(MorningstarSectorCode),\n    'industry_group_code': classification_names(MorningstarIndustryGroupCode),\n    'industry_code': classification_names(MorningstarIndustryCode)}\n\n# STEP 7: Historical SPY constituents proxy, monthly 2015-2025.\n# SOURCE: https://www.quantconnect.com/docs/v2/research-environment/universes\n# SPY holdings != official S&P500 membership; publication may lag <=1 week.\n# Use universe selection/index timestamp AND constituent end_time strictly before t.\n# Never reuse today's members for prior dates; missing month remains empty.\nproxy_qb = QuantBook()\nproxy_qb.set_time_zone(TimeZones.NEW_YORK)\nproxy_qb.set_start_date(2026, 1, 1)\nproxy_universe = proxy_qb.add_universe(proxy_qb.universe.etf('SPY', universe_filter_func=lambda cs: [c.symbol for c in cs if c.weight and c.weight > 0]))\ndef ny_naive(value):\n    stamp = pd.Timestamp(value)\n    return stamp.tz_convert('America/New_York').tz_localize(None) if stamp.tzinfo else stamp\nproxy_members_by_signal = {}\nproxy_membership_rows = []\nproxy_membership_coverage = []\nproxy_membership_errors = []\nfor i, signal in enumerate(monthly_times):\n    selected_time = None\n    selected = []\n    try:\n        history = proxy_qb.universe_history(proxy_universe, signal-timedelta(days=14), signal)\n        for index, constituents in history.items():\n            available = ny_naive(index[-1] if isinstance(index, tuple) else index)\n            if available < pd.Timestamp(signal) and (selected_time is None or available > selected_time):\n                selected_time = available\n                selected = list(constituents)\n    except Exception as exc:\n        proxy_membership_errors.append((signal, str(exc)[:240]))\n    members = {}\n    for c in selected:\n        end = ny_naive(c.end_time)\n        if end >= pd.Timestamp(signal) or not c.weight or c.weight <= 0:\n            continue\n        try:\n            updated = ny_naive(c.last_update)\n            if updated.year < 1900:\n                updated = pd.NaT\n        except Exception:\n            updated = pd.NaT\n        if pd.notna(updated) and updated >= pd.Timestamp(signal):\n            continue\n        sid = str(c.symbol.id)\n        members[sid] = c.symbol\n        proxy_membership_rows.append(dict(signal_time_ny=signal, symbol_id=sid, ticker=c.symbol.value,\n            universe_available_time_ny=selected_time, constituent_end_time_ny=end,\n            holdings_last_update=updated, holding_weight=float(c.weight),\n            universe_source='HISTORICAL_SPY_HOLDINGS_PROXY', universe_pit_certified=False))\n    proxy_members_by_signal[signal] = list(members.values())\n    proxy_membership_coverage.append(dict(signal_time_ny=signal, constituents=len(members),\n        universe_available_time_ny=selected_time, status='AVAILABLE_PROXY' if members else 'NO_HISTORICAL_MEMBERSHIP'))\n    if (i+1) % 12 == 0:\n        print(f'Membership {i+1}/{len(monthly_times)} months; latest count={len(members)}', flush=True)\nproxy_membership_df = pd.DataFrame(proxy_membership_rows)\nproxy_membership_coverage_df = pd.DataFrame(proxy_membership_coverage)\nif not proxy_membership_df.empty:\n    assert not proxy_membership_df.duplicated(['signal_time_ny','symbol_id']).any()\n    assert (proxy_membership_df.universe_available_time_ny < proxy_membership_df.signal_time_ny).all()\n    assert (proxy_membership_df.constituent_end_time_ny < proxy_membership_df.signal_time_ny).all()\nprint(f'STEP 7 COMPLETE: membership rows={len(proxy_membership_df)}; missing months={(proxy_membership_coverage_df.constituents == 0).sum()}; query errors={len(proxy_membership_errors)}')\ndisplay(proxy_membership_coverage_df.groupby(proxy_membership_coverage_df.signal_time_ny.dt.year).agg(months=('constituents','size'), min_members=('constituents','min'), max_members=('constituents','max')))\nif proxy_membership_errors:\n    display(pd.DataFrame(proxy_membership_errors,columns=['signal_time_ny','error']).head(10))\n\n# STEP 8: Fundamentals and industry-relative score on historical SPY proxy members.\n# Membership and X both precede 09:00 NY; hypothetical execution >=09:30 NY.\n# Missing universe months remain empty. No present-day or later-month fill.\n# Financial/REIT models pending; share changes excluded; all PIT flags remain False.\nproxy_fundamental_universe = proxy_qb.add_universe(lambda fs: [f.symbol for f in fs])\nproxy_fundamental_rows = []\nproxy_fundamental_errors = []\nfor i, signal in enumerate(monthly_times):\n    symbols = proxy_members_by_signal[signal]\n    latest = {}\n    if symbols:\n        try:\n            wanted = {str(s.id) for s in symbols}\n            prior_day = monthly_hours.get_previous_trading_day(signal.replace(hour=0,minute=0))\n            bulk = proxy_qb.universe_history(proxy_fundamental_universe, prior_day, signal)\n            for selection_index, fundamentals in bulk.items():\n                available = ny_naive(selection_index[-1] if isinstance(selection_index,tuple) else selection_index)\n                if available >= pd.Timestamp(signal):\n                    continue\n                for f in fundamentals:\n                    sid = str(f.symbol.id)\n                    if sid not in wanted:\n                        continue\n                    end = ny_naive(f.end_time)\n                    if end < pd.Timestamp(signal) and (sid not in latest or end > latest[sid][0]):\n                        latest[sid] = (end, f)\n        except Exception as exc:\n            proxy_fundamental_errors.append((signal, str(exc)[:240]))\n    for symbol in symbols:\n        sid = str(symbol.id)\n        row = dict(signal_time_ny=signal, symbol_id=sid, ticker=symbol.value,\n            snapshot_end_time_ny=pd.NaT, snapshot_status='MISSING', has_fundamental_data=False,\n            hypothetical_execution_ny=signal.replace(hour=9,minute=30), report_period_end=pd.NaT,\n            report_file_date=pd.NaT, balance_sheet_file_date=pd.NaT, filing_audit='UNKNOWN')\n        row.update({key: np.nan for key in trial_fields})\n        row.update({key: np.nan for key in classification_paths})\n        row['debt_to_assets'] = np.nan\n        if sid in latest:\n            end, f = latest[sid]\n            row.update(snapshot_end_time_ny=end, snapshot_status='PRE_SIGNAL',has_fundamental_data=bool(f.has_fundamental_data))\n            row.update({key: number(f,path) for key,path in trial_fields.items()})\n            for key,path in classification_paths.items():\n                value = number(f,path)\n                row[key] = int(value) if np.isfinite(value) and value > 0 else np.nan\n            row['report_period_end'] = date_value(f,'earning_reports.period_ending_date.three_months')\n            row['report_file_date'] = date_value(f,'earning_reports.file_date.three_months')\n            row['balance_sheet_file_date'] = date_value(f,'financial_statements.balance_sheet.bs_file_date.three_months')\n            dates = [row['report_file_date'],row['balance_sheet_file_date']]\n            row['filing_audit'] = ('FUTURE_FILE_DATE' if any(pd.notna(d) and d.date() >= signal.date() for d in dates)\n                else 'UNKNOWN' if any(pd.isna(d) for d in dates) else 'DATES_BEFORE_SIGNAL')\n            if pd.notna(row['report_file_date']) and pd.notna(row['report_period_end']) and row['report_file_date'] < row['report_period_end']:\n                row['filing_audit'] = 'FILE_BEFORE_PERIOD_END_REVIEW'\n            if row['assets_3m'] > 0:\n                row['debt_to_assets'] = row['debt_3m']/row['assets_3m']\n        proxy_fundamental_rows.append(row)\n    if (i+1)%3 == 0:\n        print(f'Fundamentals {i+1}/{len(monthly_times)} months; accumulated rows={len(proxy_fundamental_rows)}',flush=True)\nproxy_industry_panel_df = pd.DataFrame(proxy_fundamental_rows)\nif proxy_industry_panel_df.empty:\n    raise RuntimeError('No historical proxy members: see STEP 7 coverage.')\nproxy_industry_panel_df = proxy_industry_panel_df.merge(proxy_membership_df,on=['signal_time_ny','symbol_id','ticker'],how='left',validate='one_to_one')\nfor key,names in classification_maps.items():\n    proxy_industry_panel_df[key.replace('_code','_name')] = proxy_industry_panel_df[key].map(names).fillna('UNKNOWN_CODE')\nfeatures = score_spec_df.feature.tolist()\nproxy_industry_panel_df[features] = proxy_industry_panel_df[features].replace([np.inf,-np.inf],np.nan)\nproxy_industry_panel_df['complete_inputs'] = proxy_industry_panel_df.snapshot_end_time_ny.notna() & proxy_industry_panel_df.has_fundamental_data & proxy_industry_panel_df[features].notna().all(axis=1)\nproxy_industry_panel_df['model_route'] = 'GENERAL_CORPORATE_TRIAL'\nproxy_industry_panel_df.loc[proxy_industry_panel_df.sector_code.eq(103),'model_route'] = 'FINANCIAL_MODEL_PENDING'\nproxy_industry_panel_df.loc[proxy_industry_panel_df.industry_group_code.eq(10420),'model_route'] = 'REIT_MODEL_PENDING'\nproxy_industry_panel_df['industry_score_status'] = 'MISSING_CLASSIFICATION'\nclassified = proxy_industry_panel_df.industry_code.notna()\nproxy_industry_panel_df.loc[classified,'industry_score_status'] = 'MISSING_RATIO_INPUT'\ngeneric = classified & proxy_industry_panel_df.complete_inputs & proxy_industry_panel_df.model_route.eq('GENERAL_CORPORATE_TRIAL')\nproxy_industry_panel_df.loc[generic,'industry_score_status'] = 'INSUFFICIENT_INDUSTRY_PEERS'\nproxy_industry_panel_df.loc[~proxy_industry_panel_df.model_route.eq('GENERAL_CORPORATE_TRIAL'),'industry_score_status'] = 'SPECIALIZED_MODEL_PENDING'\nproxy_industry_panel_df['industry_peer_n'] = 0\nproxy_industry_panel_df['industry_trial_score'] = np.nan\nfor feature in features:\n    proxy_industry_panel_df[feature+'_rank_score'] = np.nan\nfor (signal,industry),group in proxy_industry_panel_df.loc[generic].groupby(['signal_time_ny','industry_code']):\n    idx = group.index\n    n = len(idx)\n    proxy_industry_panel_df.loc[idx,'industry_peer_n'] = n\n    if n < MIN_INDUSTRY_PEERS:\n        continue\n    proxy_industry_panel_df.loc[idx,'industry_trial_score'] = 0.0\n    for spec in score_spec_df.itertuples(index=False):\n        points = (group[spec.feature].rank(method='average',ascending=spec.direction > 0)-1)/(n-1)*100\n        proxy_industry_panel_df.loc[idx,spec.feature+'_rank_score'] = points\n        proxy_industry_panel_df.loc[idx,'industry_trial_score'] += points*spec.weight\n    proxy_industry_panel_df.loc[idx,'industry_score_status'] = 'INDUSTRY_RELATIVE_TRIAL'\nproxy_industry_panel_df['industry_trial_rank'] = proxy_industry_panel_df.groupby(['signal_time_ny','industry_code']).industry_trial_score.rank(method='min',ascending=False)\nproxy_industry_panel_df['audit_status'] = 'DEFERRED_UNRESOLVED'\nfor flag in ['pit_certified','classification_pit_certified','share_basis_verified','share_change_score_eligible','final_score_eligible']:\n    proxy_industry_panel_df[flag] = False\nassert len(proxy_industry_panel_df) == len(proxy_membership_df)\nhave_x = proxy_industry_panel_df.snapshot_end_time_ny.notna()\nassert (proxy_industry_panel_df.loc[have_x,'snapshot_end_time_ny'] < proxy_industry_panel_df.loc[have_x,'signal_time_ny']).all()\nassert proxy_industry_panel_df.loc[proxy_industry_panel_df.industry_peer_n < MIN_INDUSTRY_PEERS,'industry_trial_score'].isna().all()\nproxy_score_coverage_df = proxy_industry_panel_df.groupby('signal_time_ny').agg(fundamental_snapshots=('snapshot_end_time_ny','count'),complete_inputs=('complete_inputs','sum'),industry_scored=('industry_trial_score','count'))\nproxy_score_coverage_df = proxy_membership_coverage_df.set_index('signal_time_ny').join(proxy_score_coverage_df)\nprint(f'STEP 8 COMPLETE: rows={len(proxy_industry_panel_df)}; scored={proxy_industry_panel_df.industry_trial_score.notna().sum()}; query errors={len(proxy_fundamental_errors)}')\ndisplay(proxy_score_coverage_df.loc[proxy_score_coverage_df.constituents.eq(0)])\ndisplay(proxy_industry_panel_df.industry_score_status.value_counts().rename('rows').to_frame())\ndisplay(proxy_score_coverage_df.tail(12))\nlast_signal = proxy_industry_panel_df.signal_time_ny.max()\ndisplay(proxy_industry_panel_df.loc[proxy_industry_panel_df.signal_time_ny.eq(last_signal) & proxy_industry_panel_df.ticker.isin(['AAPL','MSFT','NVDA']),['signal_time_ny','ticker','industry_name','industry_peer_n','industry_trial_score','industry_score_status']])\nif proxy_fundamental_errors:\n    display(pd.DataFrame(proxy_fundamental_errors,columns=['signal_time_ny','error']).head(10))\n"
ORIGINAL_FALLBACK = "# STEP 9: same-month industry-group fallback (trial only)\n# Only pre-signal STEP 8 inputs; no future corporate action enters scores.\nproxy_fallback_panel_df = proxy_industry_panel_df.copy()\np = proxy_fallback_panel_df\np['original_industry_score_status'] = p['industry_score_status']\np['adjusted_trial_score'] = p['industry_trial_score']\np['effective_peer_level'] = np.where(p.industry_trial_score.notna(), 'INDUSTRY', 'NONE')\np['effective_peer_n'] = np.where(p.industry_trial_score.notna(), p.industry_peer_n, 0)\np['industry_group_peer_n'] = 0\neligible = p.complete_inputs & p.model_route.eq('GENERAL_CORPORATE_TRIAL') & p.industry_code.gt(0) & p.industry_group_code.gt(0)\nfor keys, group in p.loc[eligible].groupby(['signal_time_ny','industry_group_code']):\n    n = len(group)\n    p.loc[group.index, 'industry_group_peer_n'] = n\n    target = group.index[group.original_industry_score_status.eq('INSUFFICIENT_INDUSTRY_PEERS')]\n    if n < MIN_INDUSTRY_PEERS or len(target) == 0:\n        continue\n    total = pd.Series(0.0, index=group.index)\n    for spec in score_spec_df.itertuples(index=False):\n        points = 100 * (group[spec.feature].rank(method='average', ascending=(spec.direction > 0)) - 1) / (n - 1)\n        total += spec.weight * points\n    p.loc[target, 'adjusted_trial_score'] = total.loc[target]\n    p.loc[target, 'effective_peer_level'] = 'INDUSTRY_GROUP'\n    p.loc[target, 'effective_peer_n'] = n\n    p.loc[target, 'industry_score_status'] = 'INDUSTRY_GROUP_FALLBACK_TRIAL'\nassert p.loc[p.effective_peer_level.eq('INDUSTRY'), 'adjusted_trial_score'].equals(p.loc[p.effective_peer_level.eq('INDUSTRY'), 'industry_trial_score'])\nprint('STEP 9 complete. Scored:', int(p.adjusted_trial_score.notna().sum()), 'of', len(p))\nprint(p.industry_score_status.value_counts().to_string())\nprint('Same-month peers only; group ranks use ALL eligible group peers. PIT/final eligibility remain False.')\nprint(p.loc[p.signal_time_ny.eq(p.signal_time_ny.max()) & p.ticker.isin(['AAPL','MSFT','NVDA']), ['ticker','effective_peer_level','effective_peer_n','adjusted_trial_score']].to_string(index=False))\n"
FEATURES = ['earnings_yield', 'fcf_yield', 'roic_12m', 'revenue_growth_12m', 'debt_to_assets']
SOURCE_SHA256 = hashlib.sha256((ORIGINAL_LOADER + ORIGINAL_FALLBACK).encode()).hexdigest()
PANEL_VERSION = 'original-step8-step9-v3-1'
TEST_START, TEST_END = datetime(2023, 1, 1), datetime(2025, 12, 31, 23, 59)


def load_original_panel():
    """Execute recovered historical loader and same-month scoring without changing weights."""
    cache = f'fundamental_panel_{SOURCE_SHA256[:12]}.pkl'
    import os
    if os.path.exists(cache):
        payload = pd.read_pickle(cache)
        print('Loaded source-matched panel cache:', cache, flush=True)
        return payload
    ns = {'__name__': 'fundamental_original_loader'}
    exec(compile(ORIGINAL_LOADER, 'original_fundamental_step8', 'exec'), ns)
    exec(compile(ORIGINAL_FALLBACK, 'original_fundamental_step9', 'exec'), ns)
    errors = ns['proxy_membership_errors'] + ns['proxy_fundamental_errors']
    if errors:
        raise RuntimeError(f'{len(errors)} historical data query errors; review before testing: {errors[:3]}')
    panel = ns['proxy_fallback_panel_df'].copy()
    symbol_map = {str(s.id): s for members in ns['proxy_members_by_signal'].values() for s in members}
    # Preserve stable identifiers in disk cache, recreate Symbol objects on reload.
    payload = {'panel': panel, 'members': {t: [str(s.id) for s in ss] for t, ss in ns['proxy_members_by_signal'].items()},
               'source_sha256': SOURCE_SHA256, 'version': PANEL_VERSION}
    pd.to_pickle(payload, cache)
    return payload


def as_symbol(sid):
    return Symbol(SecurityIdentifier.parse(sid), sid.split(' ')[0])


def build_monthly_labels(qb, panel):
    """Next monthly open / current monthly open - 1, less SPY, with explicit availability.
    Request no filled bars; missing endpoint/delisting returns stay missing and are reported.
    Labels are only used for training after their end open is strictly in the past.
    """
    # Calendar months stay present even when membership is unavailable.
    _h = qb.securities[qb.add_equity('SPY', Resolution.DAILY).symbol].exchange.hours
    _times = []
    for _m in pd.date_range(panel.signal_time_ny.min().replace(day=1, hour=0), panel.signal_time_ny.max(), freq='MS'):
        _d = _m.to_pydatetime()
        while not _h.is_date_open(_d, extended_market_hours=False):
            _d += timedelta(days=1)
        _times.append(_d.replace(hour=9, minute=0))
    times = pd.DatetimeIndex(_times)
    hours = qb.securities[qb.add_equity('SPY', Resolution.DAILY).symbol].exchange.hours
    following = (times[-1] + pd.offsets.MonthBegin(1)).to_pydatetime().replace(hour=9, minute=0)
    while not hours.is_date_open(following, extended_market_hours=False):
        following += timedelta(days=1)
    dates = times.append(pd.DatetimeIndex([following]))
    sids = sorted(panel.symbol_id.unique())
    spy = qb.add_equity('SPY', Resolution.DAILY).symbol
    symbols = [as_symbol(s) for s in sids] + [spy]
    opens = pd.DataFrame(index=dates.normalize(), columns=sids + ['__SPY__'], dtype=float)
    for first in range(0, len(symbols), 40):
        batch = symbols[first:first + 40]
        bars = qb.history(batch, dates[0].normalize().to_pydatetime(),
                          (dates[-1].normalize() + pd.Timedelta(days=2)).to_pydatetime(),
                          Resolution.DAILY, fill_forward=False,
                          data_normalization_mode=DataNormalizationMode.ADJUSTED)
        if not bars.empty:
            for symbol in batch:
                try:
                    b = bars.xs(symbol, level='symbol')
                except KeyError:
                    continue
                o = pd.Series(b['open'].to_numpy(dtype=float), index=session_dates(b.index))
                key = '__SPY__' if symbol == spy else str(symbol.id)
                opens[key] = o[~o.index.duplicated(keep='last')].reindex(opens.index)
        del bars
        gc.collect()
        print(f'Label prices: {min(first+40,len(symbols))}/{len(symbols)} symbols', flush=True)
    forward = opens.shift(-1) / opens - 1
    excess = forward[sids].sub(forward['__SPY__'], axis=0).iloc[:-1]
    excess.index = times
    labels = excess.rename_axis(index='signal_time_ny', columns='symbol_id').stack(dropna=False).rename('forward_excess_return').reset_index()
    label_ends = pd.Series(dates[1:] + pd.Timedelta(minutes=30), index=times)
    labels['label_available_time'] = labels.signal_time_ny.map(label_ends)
    result = panel.merge(labels, on=['signal_time_ny','symbol_id'], how='left', validate='one_to_one')
    print('Monthly labels:', result.forward_excess_return.notna().sum(), 'available;', result.forward_excess_return.isna().sum(), 'missing (not filled).')
    return result


class FundamentalComparison:
    def __init__(self, qb, panel, members):
        self.qb, self.panel, self.members = qb, panel, members
        self.baseline_research = FactorResearch(qb, TEST_START, TEST_END)
        self.rf_research = FactorResearch(qb, TEST_START, TEST_END)
        self.training_audit = []

    def wide(self, scored, score_column, end):
        scored = scored[scored.signal_time_ny.lt(pd.Timestamp(end))]
        dates = sorted(t for t in self.members if TEST_START <= t < end)
        ids = sorted(self.panel.symbol_id.unique())
        frame = scored.pivot(index='signal_time_ny', columns='symbol_id', values=score_column).reindex(index=dates, columns=ids)
        # NaN = outside eligible universe. Explicit 0 retains an eligible zero-score target.
        frame.columns = [as_symbol(s) for s in frame.columns]
        frame.index = pd.DatetimeIndex(frame.index, name='time')
        if frame.notna().sum().sum() == 0:
            raise RuntimeError('No eligible factor values in evaluation window.')
        return frame

    def compute_baseline(self):
        return self.wide(self.panel, 'adjusted_trial_score', self.baseline_research.end)

    @staticmethod
    def baseline_rule(values):
        return values / 100.0

    def compute_rf(self):
        end = self.rf_research.end
        p = self.panel
        complete = p.adjusted_trial_score.notna() & np.isfinite(p[FEATURES]).all(axis=1)
        predictions, audit = [], []
        for t in sorted(p.loc[complete & p.signal_time_ny.ge(TEST_START) & p.signal_time_ny.lt(end), 'signal_time_ny'].unique()):
            t = pd.Timestamp(t)
            train = p.loc[complete & p.signal_time_ny.lt(t) & p.label_available_time.lt(t) & p.forward_excess_return.notna()]
            test = p.loc[complete & p.signal_time_ny.eq(t)].copy()
            if train.signal_time_ny.nunique() < 60 or len(train) < 1000:
                raise RuntimeError(f'Insufficient historical training data before {t}')
            assert train.label_available_time.max() < t
            model = RandomForestRegressor(n_estimators=200, max_depth=5, min_samples_leaf=100,
                                          max_features=1.0, random_state=4511, n_jobs=2)
            model.fit(train[FEATURES], train.forward_excess_return)
            test['rf_prediction'] = model.predict(test[FEATURES])
            predictions.append(test[['signal_time_ny','symbol_id','rf_prediction']])
            audit.append({'prediction_time': t, 'training_rows': len(train),
                          'last_label_available': train.label_available_time.max(),
                          'training_months': train.signal_time_ny.nunique()})
            print(f'RF {t:%Y-%m}: {len(train)} train / {len(test)} predict', flush=True)
        self.training_audit = pd.concat([pd.DataFrame(self.training_audit), pd.DataFrame(audit).assign(compute_end=end)], ignore_index=True)
        if not predictions:
            raise RuntimeError('No RF predictions.')
        return self.wide(pd.concat(predictions), 'rf_prediction', end)

    @staticmethod
    def rf_rule(values):
        # Rank predictions only inside each current monthly universe. Long-only, 0..1 exposure.
        ranks = values.rank(axis=1, method='average')
        n = values.count(axis=1)
        return ranks.sub(1).div(n.sub(1).replace(0, np.nan), axis=0)


def run():
    global comparison, baseline_factor, rf_factor, fundamental_panel
    display(Markdown("""## Fundamental V3 comparison
Original five-feature weights retained. RF predicts next-month excess return using only labels already observed.
**Exploratory:** unresolved vendor PIT/filing issues and SPY proxy coverage remain. No buyback/dilution inputs.
V3 tests use daily returns; RF training target is monthly. Fixed RF parameters, no test-period tuning."""))
    payload = load_original_panel()
    qb = QuantBook()
    qb.set_time_zone(TimeZones.NEW_YORK)
    fundamental_panel = build_monthly_labels(qb, payload['panel'])
    comparison = FundamentalComparison(qb, fundamental_panel, payload['members'])
    display(Markdown('## Original weighted score: V3 tests'))
    baseline_factor = comparison.baseline_research.test(comparison.compute_baseline, comparison.baseline_rule)
    display(Markdown('## Walk-forward Random Forest: V3 tests'))
    rf_factor = comparison.rf_research.test(comparison.compute_rf, comparison.rf_rule)
    display(comparison.training_audit)
    print('V3 research checks complete. No factor submitted and no existing backtest positions overwritten.')
    return comparison



class CalendarMonthlyResearch(FactorResearch):
    """Exclude unavailable monthly universes instead of carrying old positions."""
    def held(self, rows):
        first = pd.Series(self.sessions, index=self.sessions).groupby(self.sessions.to_period("M")).first()
        times = pd.DatetimeIndex(first.to_numpy()) + pd.Timedelta(hours=9)
        latest = times.searchsorted(self.session_opens, side="left") - 1
        valid = latest >= 0
        schedule = pd.DataFrame({"session": self.sessions[valid], "time": times[latest[valid]]})
        return schedule.merge(rows, on="time")

FactorResearch = CalendarMonthlyResearch
