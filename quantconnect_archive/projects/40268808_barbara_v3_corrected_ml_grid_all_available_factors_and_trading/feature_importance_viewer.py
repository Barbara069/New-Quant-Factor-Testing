from AlgorithmImports import *
import json
import matplotlib.pyplot as plt
from IPython.display import display


def show_feature_importance(qb, family="Ridge", top_n=20):
    """Display existing pre-2023 validation importance; do not select on test."""
    prefix = f"barbara-ml/{Globals.project_id}/"
    importance = json.loads(qb.object_store.read(prefix + "factor_importance.json"))
    policies = json.loads(qb.object_store.read(prefix + "factor_policies.json"))
    records = []
    for name, values in importance.items():
        for row in values:
            record = dict(row)
            record["model"] = name
            record["control"] = row["factor"].startswith("state_")
            record["retained_stable"] = (
                row["factor"] in policies[name]["stable_top20"]
                and not record["control"]
            )
            records.append(record)
    full = pd.DataFrame(records)
    view = full[full.model.eq(family) & ~full.control].copy()
    view = view.sort_values("mean_IC_drop", ascending=False)
    view["reason"] = np.where(
        view.retained_stable, "Retained: positive mean and >=3/4 years",
        np.where(view.mean_IC_drop.le(0), "Excluded: nonpositive mean",
                 "Excluded: fewer than 3/4 positive years")
    )
    display(view[["factor", "mean_IC_drop", "positive_folds",
                  "retained_stable", "reason"]].head(top_n))
    bars = view.head(top_n).iloc[::-1]
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(bars.factor, bars.mean_IC_drop,
            color=np.where(bars.retained_stable, "#197c80", "#aaaaaa"))
    ax.axvline(0, color="black", linewidth=0.8)
    ax.set(xlabel="Validation Spearman IC drop after within-month permutation",
           title=f"{family}: feature importance, 2019-2022")
    fig.tight_layout()
    display(fig)
    plt.close(fig)
    stock = full[~full.control & full.model.ne("Dummy")]
    consensus = stock.groupby("factor").agg(
        retained_models=("retained_stable", "sum"),
        mean_IC_drop=("mean_IC_drop", "mean")
    ).sort_values(["retained_models", "mean_IC_drop"], ascending=False)
    display(consensus.head(top_n))
    selected = consensus.head(top_n).index
    heat = stock[stock.factor.isin(selected)].pivot(
        index="factor", columns="model", values="mean_IC_drop"
    ).reindex(selected)
    fig, ax = plt.subplots(figsize=(12, 7))
    bound = max(float(np.nanmax(np.abs(heat.to_numpy()))), 1e-9)
    plot = ax.imshow(heat.to_numpy(), aspect="auto", cmap="RdBu_r",
                     vmin=-bound, vmax=bound)
    ax.set_xticks(range(len(heat.columns)), heat.columns, rotation=45, ha="right")
    ax.set_yticks(range(len(heat.index)), heat.index)
    ax.set_title("Pre-2023 validation importance across models")
    fig.colorbar(plot, ax=ax, label="Mean IC drop")
    fig.tight_layout()
    display(fig)
    plt.close(fig)
    print("Importance measures predictive dependence, not portfolio weights, causal effects or return attribution.")
    print("Existing scores use one permutation per feature per annual fold; no confidence intervals.")
    print("Correlated substitutes can dilute individual scores. Positive-year counts are stability diagnostics, not p-values.")
    print("FF states are constant within month: this permutation cannot assess their regime-control value.")
    assert not full.loc[full.retained_stable, "control"].any()
    assert (full.loc[full.retained_stable, "positive_folds"] >= 3).all()
    assert (full.loc[full.retained_stable, "mean_IC_drop"] > 0).all()
    print("FEATURE_IMPORTANCE_SELECTION_CHECKS_PASS")
    return full, consensus
