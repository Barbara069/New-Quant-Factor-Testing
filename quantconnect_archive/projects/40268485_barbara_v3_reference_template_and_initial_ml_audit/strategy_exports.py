from AlgorithmImports import *
import json
from trading_sensitivity import target_weights


def save_strategy_payloads(qb,study,experiment,sensitivity):
    payloads={}
    # One validation-selected feature policy per family, never selected by test returns.
    families=sorted(experiment.winners)
    for family in families:
        names=[n for n in sensitivity.selected if n.startswith(family+"__")]
        names.sort(key=lambda n:(sensitivity.selected[n]["validation"]["passes_year_stability"],
                                 sensitivity.selected[n]["validation"]["selection_score"]),reverse=True)
        selected=names[0]
        report=sensitivity.selected[selected]
        params=report["validation_selected_parameters"]
        predictions=experiment.test_predictions[selected]
        lines=[]
        for signal,frame in predictions.groupby("signal"):
            if ((signal.year-2023)*12+signal.month-1)%int(params["rebalance_months"]):
                continue
            weights=target_weights(frame,float(params["quantile"]),params["weighting"],params["direction"],study,signal)
            weights=weights*float(params["gross"])
            benchmark={k:1/len(frame) for k in frame.target}
            lines.append(json.dumps({"date":str(signal.date()),"weights":weights.to_dict(),
                                     "benchmark":benchmark,"terminal":False}))
        last=json.loads(lines[-1])
        last["date"]="2025-12-31"
        last["terminal"]=True
        lines.append(json.dumps(last))
        key=f"columbia-factors/{Globals.project_id}/ML_{family}_2023_2025.json"
        qb.object_store.save(key,"\n".join(lines))
        payloads[family]={"model_variant":selected,"positions_key":key,
                          "backtest_parameters":{"positions-key":key,"stop-loss":float(params["stop_loss"]),
                            "take-profit":float(params["take_profit"]),"trailing":float(params["trailing"]),
                            "max-hold-sessions":int(params["max_hold_sessions"])},
                          "validation_passes_year_stability":bool(report["validation"]["passes_year_stability"]),
                          "features":experiment.factor_policies[family][selected.split("__")[1]],
                          "params":params,"validation":report["validation"],"test_research":report["test"]}
    qb.object_store.save(f"barbara-ml/{Globals.project_id}/executable_strategy_manifest.json",json.dumps(payloads))
    print("EXECUTABLE_STRATEGY_MANIFEST",json.dumps({k:{"variant":v["model_variant"],
          "backtest_parameters":v["backtest_parameters"],"validation_stable":v["validation_passes_year_stability"],
          "params":v["params"],"features":v["features"]} for k,v in payloads.items()}))
    return payloads


def standardized_v3_screen(qb,study,experiment,family,policy="all"):
    import factor_research as fr
    from inventory_lasso import rule, symbol_from_id
    tables={}
    def compact_show(title,explanation,table=None):
        if table is not None:
            tables[title]=table
            if title=="Tests your factor must pass":
                print("STANDARDIZED_V3",family,table.to_json(orient="index"))
    fr.show=compact_show
    fr.FactorResearch.plot_rolling_tests=lambda *a:None
    research=fr.FactorResearch(qb,datetime(2023,1,1),datetime(2025,12,31))
    from ml_grid import make_model
    features=experiment.factor_policies[family][policy]
    params=dict(experiment.winners[family]["params"])
    if family in ("PCR","PLS") and features:
        params["n_components"]=min(params["n_components"],len(features))
    def compute():
        parts=[]
        fitted_models={}
        sample=experiment.panel[(experiment.panel.signal.dt.year.between(2023,2025)) &
                                (experiment.panel.signal < research.end)]
        for signal,current in sample.groupby("signal"):
            if not features:
                pred=np.zeros(len(current))
            else:
                quarter=(signal.year,(signal.month-1)//3)
                if quarter not in fitted_models:
                    train=experiment.train_before(signal)
                    model=make_model(family,params)
                    model.fit(train[features],train.label)
                    fitted_models[quarter]=model
                pred=np.asarray(fitted_models[quarter].predict(current[features])).ravel()
            values=pd.Series(pred).rank(pct=True)-0.5
            if np.ptp(pred)<=1e-12:
                values[:]=0
            parts.append(pd.Series(values.to_numpy(),index=[symbol_from_id(k) for k in current.target],name=signal))
        return pd.DataFrame(parts).sort_index()
    outcome=research.test(compute,rule)
    assert outcome is not None
    qb.object_store.save(f"barbara-ml/{Globals.project_id}/v3_screen_{family}_{policy}.json",
                         tables["Tests your factor must pass"].to_json(orient="index"))
    return tables
