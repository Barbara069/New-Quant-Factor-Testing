from AlgorithmImports import *
import json
from factor_research import FactorResearch,portfolio_weights,return_series,summarize
from inventory_lasso import symbol_from_id


NAMES=["Mom12m","IntMom","Mom12mOffSeason","MomSeasonShort","VolumeTrend"]


class MissingPriceBatch:
    def __init__(self,qb,study):
        self.qb,self.study=qb,study
        c=study.daily_closes
        monthly=c.groupby(c.index.to_period("M")).last()
        monthly=monthly.reindex(pd.period_range(monthly.index.min(),monthly.index.max(),freq="M"))
        r=monthly.pct_change(fill_method=None)
        r=r.mask(monthly.notna() & r.isna(),0.0)
        self.raw={}
        self.raw["Mom12m"]=np.expm1(np.log1p(r).shift(1).rolling(11,min_periods=11).sum())
        self.raw["IntMom"]=np.expm1(np.log1p(r).shift(7).rolling(6,min_periods=6).sum())
        self.raw["Mom12mOffSeason"]=r.shift(1).rolling(10,min_periods=1).mean()
        self.raw["MomSeasonShort"]=r.shift(11)
        parts=[]
        keys=sorted(study.symbols)
        from factor_research import release_memory,session_dates
        for k in range(0,len(keys),100):
            h=qb.history([study.symbols[s] for s in keys[k:k+100]],datetime(2014,1,1),datetime(2026,1,10),
                         Resolution.DAILY,fill_forward=False,data_normalization_mode=DataNormalizationMode.RAW)
            v=h.volume.unstack("symbol")
            v.index=session_dates(pd.DatetimeIndex(v.index))
            v.columns=[str(s.id) for s in v.columns]
            parts.append(v.groupby(v.index.to_period("M")).sum(min_count=1))
            del h
            release_memory()
        v=pd.concat(parts,axis=1).reindex(monthly.index)
        x=pd.Series(np.arange(len(v),dtype=float),index=v.index)
        present=v.notna().astype(float)
        n=present.rolling(60,min_periods=30).sum()
        sx=present.mul(x,axis=0).rolling(60,min_periods=30).sum()
        sx2=present.mul(x*x,axis=0).rolling(60,min_periods=30).sum()
        sy=v.rolling(60,min_periods=30).sum()
        sxy=v.mul(x,axis=0).rolling(60,min_periods=30).sum()
        self.raw["VolumeTrend"]=(sxy-sx*sy/n)/(sx2-sx*sx/n)/(sy/n)
        self.results={}
        self.payloads={}

    def compute(self,research,name):
        frames=[]
        seen=set()
        calendar=self.study.panel[["signal","month"]].drop_duplicates().sort_values("signal")
        calendar=calendar[(calendar.signal>=pd.Timestamp(research.start)-pd.DateOffset(years=1)) &
                          (calendar.signal<pd.Timestamp(research.end))]
        for signal,month in calendar.itertuples(index=False,name=None):
            if name=="Mom12m" and signal.month not in (3,6,9,12):
                continue
            if name=="VolumeTrend" and signal.month!=6:
                continue
            eligible=self.study.panel.loc[self.study.panel.signal.eq(signal),"target"]
            values=self.raw[name].loc[month].reindex(eligible).replace([np.inf,-np.inf],np.nan)
            if name=="VolumeTrend":
                low,high=values.quantile([0.01,0.99])
                values=values.where(values.between(low,high))
                values=-values
            seen.update(eligible)
            result=pd.Series(0.0,index=[self.study.symbols[k] for k in sorted(seen)],name=signal)
            ranks=values.rank(pct=True)-0.5
            for target,value in ranks.dropna().items():
                result[self.study.symbols[target]]=float(value)
            frames.append(result)
        return pd.DataFrame(frames)

    @staticmethod
    def rule(values):
        # Source orientation fixed before results; normalize each long-short leg.
        q=0.2 if MissingPriceBatch.current_name=="VolumeTrend" else 0.1
        long,short=values>0.5-q,values<=q-0.5
        n=values.notna().sum(axis=1)
        a=long.sum(axis=1).replace(0,np.nan)
        b=short.sum(axis=1).replace(0,np.nan)
        p=long.mul(n*0.5/a,axis=0).fillna(0)-short.mul(n*0.5/b,axis=0).fillna(0)
        return p.where((a.notna() & b.notna()),0).where(values.notna())

    def run(self):
        import factor_research as fr
        for name in NAMES:
            MissingPriceBatch.current_name=name
            research=FactorResearch(self.qb,datetime(2023,1,1),datetime(2025,12,31))
            capture={}
            def concise(title,explanation,table=None):
                if table is not None and title=="Tests your factor must pass":
                    capture["tests"]=json.loads(table.to_json(orient="index"))
            fr.show=concise
            fr.FactorResearch.plot_rolling_tests=lambda *a:None
            factor=research.test(lambda:self.compute(research,name),self.rule)
            if factor is None:
                raise ValueError("Temporal truncation failed")
            rows=research.tested_rows(factor,self.rule)
            daily,benchmark=return_series(rows)
            record={"name":name,"tests":capture["tests"],"annualized_mean":float(daily.mean()*252),
                    "Sharpe_original":float(daily.mean()/daily.std()*np.sqrt(252)) if daily.std()>0 else None,
                    "sessions":len(daily),"lookahead_truncation":"PASS",
                    "caveat":"Historical GP/coverage universe; QC adjusted returns; no exact CRSP replication. IntMom uses EW instead of source VW. Exchange filters unavailable. VolumeTrend uses causal cross-sectional trimming."}
            held=rows.dropna(subset=["position"]).copy()
            held["weight"]=portfolio_weights(held)
            lines=[]
            previous=None
            for session,group in held.groupby("session",sort=True):
                weights={str(s.id):float(w) for s,w in zip(group.target,group.weight) if w!=0}
                bench={str(s.id):1/len(group) for s in group.target}
                state=(weights,bench)
                if state!=previous or session==held.session.max():
                    lines.append(json.dumps({"date":str(pd.Timestamp(session).date()),"weights":weights,"benchmark":bench}))
                    previous=state
            key=f"columbia-factors/{Globals.project_id}/OpenAP_{name}.json"
            self.qb.object_store.save(key,"\n".join(lines))
            record["positions_key"]=key
            self.results[name]=record
            self.qb.object_store.save(f"openap-missing/{Globals.project_id}/research_results.json",json.dumps(self.results))
            print("NEW_FACTOR_SCREEN",json.dumps(record),flush=True)
        return self.results
