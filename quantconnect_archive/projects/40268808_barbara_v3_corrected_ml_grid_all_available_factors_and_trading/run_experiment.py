from AlgorithmImports import *
import json
from threadpoolctl import threadpool_limits


def run_full_experiment(qb):
    """Explicitly rerun the registered, computationally intensive experiment."""
    threadpool_limits(limits=1)
    from cloud_dataset import load_cloud_dataset,save_cloud_dataset
    from ml_grid import MLExperiment
    from trading_sensitivity import TradingSensitivity
    from strategy_exports import save_strategy_payloads,standardized_v3_screen
    study=load_cloud_dataset(qb)
    added=study.added_inventory
    study.panel[added]=study.panel.groupby("signal")[added].rank(pct=True)-0.5
    save_cloud_dataset(qb,study)
    experiment=MLExperiment(qb,study)
    experiment.run_model_grid()
    experiment.analyze_factors()
    sensitivity=TradingSensitivity(qb,study,experiment)
    for family in experiment.winners:
        experiment.validation_selected_policies(families=[family])
        experiment.predict_test(families=[family])
        sensitivity.run()
        payloads=save_strategy_payloads(qb,study,experiment,sensitivity)
    best=max(experiment.winners,key=lambda k:experiment.winners[k]["validation_IC"])
    standardized_v3_screen(qb,study,experiment,best)
    standardized_v3_screen(qb,study,experiment,"Ridge","stable_top20")
    from collections import Counter
    from factor_inventory import INVENTORY
    descriptions={r['acronym']:r['description'] for r in INVENTORY}
    counts=Counter(c for k,v in experiment.factor_policies.items() if k!='Dummy' for c in v['stable_top20'] if not c.startswith('state_'))
    consensus=[{'factor':c,'description':descriptions.get(c,c),'stable_model_count':n} for c,n in counts.most_common() if n>=6]
    print('CROSS_MODEL_CORE_FACTORS',json.dumps(consensus))
    comparisons=[]
    for family,payload in payloads.items():
        name=payload['model_variant']
        test=experiment.test_predictions[name]
        month_ics=[g.forecast.corr(g.label,method='spearman') if g.forecast.nunique()>1 else np.nan for _,g in test.groupby('signal')]
        valid=np.array([v for v in month_ics if np.isfinite(v)])
        comparisons.append({'family':family,'variant':name,'validation_IC':experiment.winners[family]['validation_IC'],'test_IC':float(valid.mean()) if len(valid) else None,'IC_months':len(valid),'stock_features':sum(not c.startswith('state_') for c in payload['features']),'controls':sum(c.startswith('state_') for c in payload['features']),'validation_stable':payload['validation_passes_year_stability'],'params':payload['params'],'test_research':payload['test_research']})
    qb.object_store.save(f'barbara-ml/{Globals.project_id}/final_comparison.json',json.dumps({'models':comparisons,'consensus':consensus}))
    print('FINAL_MODEL_COMPARISON',json.dumps([{'family':r['family'],'stock_factors':r['stock_features'],'test_IC':r['test_IC'],'CAGR':r['test_research']['CAGR'],'Sharpe':r['test_research']['Sharpe'],'drawdown':r['test_research']['max_drawdown']} for r in comparisons]))
    print('COMPLETE_REGISTERED_GRID_ROWS',sum(len(t) for t in sensitivity.results.values()))
    return study,experiment,sensitivity,payloads
