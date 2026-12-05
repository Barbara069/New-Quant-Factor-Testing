from AlgorithmImports import *
import io
import json
from IPython.display import display
from factor_inventory import INVENTORY


def show_results(qb,family="Ridge"):
    prefix=f"barbara-ml/{Globals.project_id}/"
    winners=json.loads(qb.object_store.read(prefix+"validation_winners.json"))
    manifest=json.loads(qb.object_store.read(prefix+"executable_strategy_manifest.json"))
    rows=[]
    for name,payload in manifest.items():
        metric=payload["test_research"]
        rows.append({"model":name,"variant":payload["model_variant"],
                     "validation_IC":winners[name]["validation_IC"],
                     "direction":payload["params"]["direction"],"gross":payload["params"]["gross"],
                     "stock_factors":sum(not k.startswith("state_") for k in payload["features"]),
                     "FF_controls":sum(k.startswith("state_") for k in payload["features"]),
                     "test_CAGR_stress5":metric["CAGR"],"test_Sharpe_zeroRF":metric["Sharpe"],
                     "test_max_drawdown":metric["max_drawdown"],
                     "validation_year_stability":payload["validation_passes_year_stability"]})
    display(pd.DataFrame(rows).set_index("model").round(4))
    if family not in manifest:
        print("REQUESTED_FAMILY_NOT_READY",family)
        return
    payload=manifest[family]
    descriptions={r["acronym"]:r["description"] for r in INVENTORY}
    display(pd.DataFrame([{"factor":k,"description":descriptions.get(k,"Lagged FF regime control")} for k in payload["features"]]))
    display(pd.Series(payload["params"],name="validation_selected_rules"))
    print("Research results use a conservative 5 bps per-side traded-notional stress convention. Native LEAN backtests use platform default costs.")
    print("Signals 09:00 ET, submit 09:05 for the open; daily-close risk exits fill next open. Quarterly retraining. No reentry until rebalance.")
    return payload


def show_parameter_slices(qb,family="Ridge"):
    import matplotlib.pyplot as plt
    prefix=f"barbara-ml/{Globals.project_id}/"
    manifest=json.loads(qb.object_store.read(prefix+"executable_strategy_manifest.json"))
    payload=manifest[family]
    table=pd.read_csv(io.StringIO(qb.object_store.read(prefix+"trading_grid_"+payload["model_variant"]+".csv")))
    selected=payload["params"]
    figures=[]
    for a,b in (("stop_loss","take_profit"),("quantile","rebalance_months")):
        mask=table.period.eq("test")
        for key,value in selected.items():
            if key not in (a,b):
                mask &= table[key].eq(value)
        view=table[mask].pivot_table(index=a,columns=b,values="Sharpe",aggfunc="mean")
        display(view.round(3))
        fig,ax=plt.subplots(figsize=(6,3))
        plot=ax.imshow(view.to_numpy(),cmap="RdYlGn",aspect="auto")
        ax.set_xticks(range(len(view.columns)),[str(v) for v in view.columns])
        ax.set_yticks(range(len(view.index)),[str(v) for v in view.index])
        ax.set_xlabel(b)
        ax.set_ylabel(a)
        ax.set_title(f"{family}: retrospective zero-RF Sharpe sensitivity")
        if selected[a] in view.index and selected[b] in view.columns:
            ax.scatter(list(view.columns).index(selected[b]),list(view.index).index(selected[a]),marker="*",s=150,color="black")
        fig.colorbar(plot,ax=ax)
        fig.tight_layout()
        figures.append(fig)
    print("The star marks the pre-2023 selected setting. Test slices describe sensitivity and do not select new parameters.")
    return figures
