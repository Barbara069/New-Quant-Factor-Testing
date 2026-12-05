from AlgorithmImports import *
import json
from itertools import product
from threadpoolctl import threadpool_limits
from sklearn.base import clone
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import Ridge, Lasso, ElasticNet, LinearRegression
from sklearn.decomposition import PCA
from sklearn.cross_decomposition import PLSRegression
from sklearn.ensemble import RandomForestRegressor, ExtraTreesRegressor, HistGradientBoostingRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.dummy import DummyRegressor
from xgboost import XGBRegressor
from lightgbm import LGBMRegressor


MODEL_GRIDS = {
    "OLS": {},
    "Ridge":{"alpha":[0.1,10,1000,100000]},
    "Lasso":{"alpha":[0.0001,0.001,0.01,0.1]},
    "ElasticNet":{"alpha":[0.0001,0.001,0.01],"l1_ratio":[0.1,0.5,0.9]},
    "PCR":{"n_components":[5,10,20]},
    "PLS":{"n_components":[2,5,10]},
    "RandomForest":{"n_estimators":[100],"max_depth":[3,6],"min_samples_leaf":[20,100],"max_features":[0.5,1.0]},
    "ExtraTrees":{"n_estimators":[100],"max_depth":[3,6],"min_samples_leaf":[20,100],"max_features":[0.5,1.0]},
    "HistGB":{"learning_rate":[0.03,0.1],"max_leaf_nodes":[7,15],"l2_regularization":[0.0,10.0]},
    "XGBoost":{"n_estimators":[100,250],"max_depth":[2,4],"learning_rate":[0.03,0.1],"reg_lambda":[1.0,10.0]},
    "LightGBM":{"n_estimators":[100,250],"num_leaves":[7,15],"learning_rate":[0.03,0.1],"reg_lambda":[0.0,10.0]},
    "MLP":{"hidden_layer_sizes":[(16,)],"alpha":[0.01,0.1]},
    "Dummy":{},
}


def parameter_grid(grid):
    keys=list(grid)
    return [dict(zip(keys,v)) for v in product(*(grid[k] for k in keys))]


def make_model(family, params):
    threadpool_limits(limits=1)
    if family=="OLS":
        model=LinearRegression()
    elif family=="Ridge":
        model=Ridge(**params)
    elif family=="Lasso":
        model=Lasso(**params,max_iter=20000)
    elif family=="ElasticNet":
        model=ElasticNet(**params,max_iter=20000)
    elif family=="PCR":
        return make_pipeline(SimpleImputer(strategy="median").set_output(transform="pandas"),StandardScaler().set_output(transform="pandas"),PCA(**params,random_state=4511),Ridge(alpha=10))
    elif family=="PLS":
        model=PLSRegression(**params,max_iter=1000)
    elif family=="RandomForest":
        model=RandomForestRegressor(**params,random_state=4511,n_jobs=1)
    elif family=="ExtraTrees":
        model=ExtraTreesRegressor(**params,random_state=4511,n_jobs=1)
    elif family=="HistGB":
        model=HistGradientBoostingRegressor(**params,max_iter=100,early_stopping=False,random_state=4511)
    elif family=="XGBoost":
        model=XGBRegressor(**params,tree_method="hist",subsample=0.8,colsample_bytree=0.8,random_state=4511,n_jobs=1,verbosity=0)
    elif family=="LightGBM":
        model=LGBMRegressor(**params,min_child_samples=50,random_state=4511,n_jobs=1,verbosity=-1)
    elif family=="MLP":
        model=MLPRegressor(**params,random_state=4511,max_iter=300,tol=0.001,early_stopping=False)
    elif family=="Dummy":
        model=DummyRegressor()
    else:
        raise ValueError("Unknown model family")
    return make_pipeline(SimpleImputer(strategy="median").set_output(transform="pandas"),StandardScaler().set_output(transform="pandas"),model)


def monthly_ic(frame, prediction):
    f=frame[["signal","label"]].copy()
    f["p"]=np.asarray(prediction).ravel()
    values=[]
    for _,g in f.groupby("signal"):
        value=g.p.corr(g.label,method="spearman") if g.p.nunique()>1 else 0.0
        values.append(0.0 if not np.isfinite(value) else float(value))
    return float(np.mean(values)) if values else 0.0


class MLExperiment:
    def __init__(self,qb,study):
        self.qb,self.study=qb,study
        self.features=list(study.features)
        self.panel=study.panel.sort_values(["signal","target"]).reset_index(drop=True)
        self.cutoff=pd.Timestamp(self.panel.loc[self.panel.signal.dt.year.eq(2023),"signal"].min())
        self.cv_records=[]
        self.winners={}
        self.importances={}
        self.validation_predictions={}
        self.test_predictions={}
        self.model_audit=[]
        self.factor_policies={}

    def train_before(self,signal):
        return self.panel[(self.panel.signal < signal) &
                          (self.panel.signal >= signal-pd.DateOffset(months=48)) &
                          (self.panel.label_end < signal)].dropna(subset=["label"])

    def validation_folds(self):
        for year in (2019,2020,2021,2022):
            current=self.panel[self.panel.signal.dt.year.eq(year)]
            signal=current.signal.min()
            train=self.train_before(signal)
            valid=current[current.label_end < self.cutoff]
            assert train.label_end.max() < signal
            yield year,train,valid

    def save(self,name,value):
        self.qb.object_store.save(f"barbara-ml/{Globals.project_id}/{name}.json",json.dumps(value))

    def run_model_grid(self):
        for family,grid in MODEL_GRIDS.items():
            configs=parameter_grid(grid)
            candidates=[]
            for number,params in enumerate(configs):
                fold_scores=[]
                for year,train,valid in self.validation_folds():
                    model=make_model(family,params)
                    model.fit(train[self.features],train.label)
                    pred=np.asarray(model.predict(valid[self.features])).ravel()
                    score=monthly_ic(valid,pred)
                    fold_scores.append(score)
                    self.cv_records.append({"family":family,"params":params,"fold_year":year,"IC":score,
                                            "rank_MSE":float(np.nanmean((pred-valid.label.to_numpy())**2))})
                candidates.append((float(np.mean(fold_scores)),params))
            candidates.sort(key=lambda x:x[0],reverse=True)
            self.winners[family]={"params":candidates[0][1],"validation_IC":candidates[0][0],"tested_configs":len(configs)}
            self.save("model_cv_grid",self.cv_records)
            self.save("validation_winners",self.winners)
            print("MODEL_GRID_COMPLETE",family,json.dumps(self.winners[family]),flush=True)
        return self.winners

    def analyze_factors(self):
        rng=np.random.default_rng(4511)
        for family,winner in self.winners.items():
            drops=[]
            forecasts=[]
            for year,train,valid in self.validation_folds():
                model=make_model(family,winner["params"])
                model.fit(train[self.features],train.label)
                base=np.asarray(model.predict(valid[self.features])).ravel()
                f=valid[["signal","target","target_return","label"]].copy()
                f["forecast"]=base
                forecasts.append(f)
                baseline=monthly_ic(valid,base)
                row={}
                # Shuffle within each month; never mix training and validation.
                for name in self.features:
                    altered=valid[self.features].copy()
                    altered[name]=altered.groupby(valid.signal)[name].transform(lambda x:rng.permutation(x.to_numpy()))
                    perm=np.asarray(model.predict(altered)).ravel()
                    row[name]=baseline-monthly_ic(valid,perm)
                drops.append(row)
            importance=pd.DataFrame(drops)
            ranking=pd.DataFrame({"factor":self.features,
                                  "mean_IC_drop":[importance[c].mean() for c in self.features],
                                  "positive_folds":[int((importance[c]>0).sum()) for c in self.features]})
            ranking=ranking.sort_values("mean_IC_drop",ascending=False)
            # FF states are month-constant controls, not cross-sectional stock selectors.
            stable=ranking[(ranking.mean_IC_drop>0) & (ranking.positive_folds>=3) &
                           ~ranking.factor.str.startswith("state_")].factor.head(20).tolist()
            self.importances[family]=ranking.to_dict(orient="records")
            controls=[c for c in self.features if c.startswith("state_")]
            self.factor_policies[family]={"all":self.features.copy(),"stable_top20":stable+controls if stable else []}
            self.validation_predictions[family+"__all"]=pd.concat(forecasts,ignore_index=True)
            self.save("factor_importance",self.importances)
            self.save("factor_policies",self.factor_policies)
            print("FACTOR_STABILITY",family,"stable_count",len(stable),"factors",stable,flush=True)
        return self.importances

    def predict_test(self,families=None):
        for family,winner in self.winners.items():
            if families is not None and family not in families:
                continue
            for policy,features in self.factor_policies[family].items():
                name=family+"__"+policy
                pieces=[]
                fitted_models={}
                # Empty stable sets are explicit cash signals.
                for signal,current in self.panel[self.panel.signal.dt.year.between(2023,2025)].groupby("signal"):
                    train=self.train_before(signal)
                    frame=current[["signal","target","target_return","label"]].copy()
                    if not features:
                        frame["forecast"]=0.0
                    else:
                        quarter=(signal.year,(signal.month-1)//3)
                        if quarter not in fitted_models:
                            params=dict(winner["params"])
                            if family in ("PCR","PLS"):
                                params["n_components"]=min(params["n_components"],len(features))
                            model=make_model(family,params)
                            model.fit(train[features],train.label)
                            fitted_models[quarter]=(model,train.label_end.max(),len(train))
                        model,last_label,train_rows=fitted_models[quarter]
                        assert last_label < signal
                        frame["forecast"]=np.asarray(model.predict(current[features])).ravel()
                    pieces.append(frame)
                    self.model_audit.append({"model":name,"signal":str(signal),"last_training_label":str(last_label) if features else str(train.label_end.max()),
                                             "features":features,"training_rows":train_rows if features else len(train),
                                             "refit_frequency":"quarterly"})
                self.test_predictions[name]=pd.concat(pieces,ignore_index=True)
                print("TEST_FORECASTS_READY",name,"IC",monthly_ic(self.test_predictions[name],self.test_predictions[name].forecast),flush=True)
                # Predictions stay in the organization's Object Store.
                self.qb.object_store.save(f"barbara-ml/{Globals.project_id}/forecasts_{name}.csv",
                                         self.test_predictions[name].to_csv(index=False))
            self.save("training_audit",self.model_audit)
        return self.test_predictions

    def validation_selected_policies(self,families=None):
        # Refit monthly for the strategy calibration, matching the test trading process.
        # Hyperparameters and stable subsets remain selected exclusively before 2023.
        for family in self.winners:
            if families is not None and family not in families:
                continue
            for policy,features in self.factor_policies[family].items():
                rows=[]
                fitted_models={}
                validation=self.panel[self.panel.signal.dt.year.between(2019,2022)]
                validation=validation[validation.label_end < self.cutoff]
                for signal,valid in validation.groupby("signal"):
                    train=self.train_before(signal)
                    frame=valid[["signal","target","target_return","label"]].copy()
                    if not features:
                        frame["forecast"]=0.0
                    else:
                        quarter=(signal.year,(signal.month-1)//3)
                        if quarter not in fitted_models:
                            params=dict(self.winners[family]["params"])
                            if family in ("PCR","PLS"):
                                params["n_components"]=min(params["n_components"],len(features))
                            m=make_model(family,params)
                            m.fit(train[features],train.label)
                            fitted_models[quarter]=m
                        frame["forecast"]=np.asarray(fitted_models[quarter].predict(valid[features])).ravel()
                    rows.append(frame)
                self.validation_predictions[family+"__"+policy]=pd.concat(rows,ignore_index=True)
                print("MONTHLY_VALIDATION_READY",family,policy,flush=True)
        return self.validation_predictions
