"""Rolling 48-month post-LASSO attribution, independent of stock prediction."""
from AlgorithmImports import *
import json
import statsmodels.api as sm
from sklearn.linear_model import Lasso
from sklearn.preprocessing import StandardScaler
from inventory_lasso import FF_FIELDS
from factor_research import return_series

def evaluate_attribution(research, factor, rule, study, evaluation_start="2023-01-01"):
    daily, _ = return_series(research.tested_rows(factor, rule))
    y = daily.resample("ME").apply(lambda x: (1+x.dropna()).prod()-1)
    ff = study.ff_daily.resample("ME").apply(lambda x: (1+x.dropna()).prod()-1)
    existing = research.dataset_returns.resample("ME").apply(lambda x: (1+x.dropna()).prod()-1)
    candidates = pd.concat([ff[list(FF_FIELDS)], existing],axis=1)
    sample = pd.concat([y.rename("strategy"),ff.RF,candidates],axis=1)
    records=[]
    for month in y.index[y.index >= pd.Timestamp(evaluation_start)]:
        train=sample.loc[sample.index < month].tail(48)
        if len(train)!=48 or train[["strategy","RF"]].isna().any().any():
            continue
        pool=[]
        eligible=[c for c in candidates if train[c].notna().all() and train[c].std()>1e-10]
        for c in eligible:
            if c in FF_FIELDS or not any(abs(train[c].corr(train[k]))>0.9 for k in pool):
                pool.append(c)
        if not all(c in pool for c in FF_FIELDS):
            continue
        target=train.strategy-train.RF
        grid=np.logspace(-5,-2,10)
        errors=[]
        for cut in (24,30,36):
            scaler=StandardScaler().fit(train[pool].iloc[:cut])
            a=scaler.transform(train[pool].iloc[:cut])
            b=scaler.transform(train[pool].iloc[cut:cut+6])
            errors.append([np.mean((Lasso(alpha=v,max_iter=100000).fit(a,target.iloc[:cut]).predict(b)-target.iloc[cut:cut+6])**2) for v in grid])
        errors=np.array(errors)
        mean=errors.mean(axis=0)
        se=errors.std(axis=0,ddof=1)/np.sqrt(len(errors))
        best=mean.argmin()
        penalty=grid[np.flatnonzero(mean <= mean[best]+se[best])[-1]]
        scaler=StandardScaler().fit(train[pool])
        fit=Lasso(alpha=penalty,max_iter=100000).fit(scaler.transform(train[pool]),target)
        chosen=[c for c,b in zip(pool,fit.coef_) if abs(b)>1e-10]
        now=sample.loc[month]
        if now[chosen+list(FF_FIELDS)].isna().any():
            continue
        if chosen:
            post=sm.OLS(target,sm.add_constant(train[chosen],has_constant="add")).fit(cov_type="HAC",cov_kwds={"maxlags":3})
            exposure=float(np.dot(post.params[chosen],now[chosen]))
        else:
            exposure=0.0
        ff_fit=sm.OLS(target,sm.add_constant(train[list(FF_FIELDS)],has_constant="add")).fit()
        ff_exposure=float(np.dot(ff_fit.params[list(FF_FIELDS)],now[list(FF_FIELDS)]))
        records.append({"month":str(month.date()),"selected":chosen,"lambda":float(penalty),
                        "post_lasso_forward_alpha":float(now.strategy-now.RF-exposure),
                        "ff6_forward_alpha":float(now.strategy-now.RF-ff_exposure)})
    summary={}
    for field in ("post_lasso_forward_alpha","ff6_forward_alpha"):
        a=np.array([r[field] for r in records])
        if len(a)>6 and a.std()>1e-12:
            fit=sm.OLS(a,np.ones((len(a),1))).fit(cov_type="HAC",cov_kwds={"maxlags":3})
            summary[field]={"monthly_mean":float(a.mean()),"HAC_t":float(fit.tvalues[0]),"months":len(a)}
        else:
            summary[field]={"months":len(a),"monthly_mean":float(a.mean()) if len(a) else None}
    summary["rolling_training_months"]=48
    summary["caveat"]="QC-calculated FF, approximate open-to-open versus close factor alignment; historical saved signal point-in-time provenance not independently verified."
    research.qb.object_store.save(f"barbara-lasso/{Globals.project_id}/attribution48.json",json.dumps({"summary":summary,"records":records}))
    print("ATTRIBUTION48",json.dumps(summary))
    return summary,records
