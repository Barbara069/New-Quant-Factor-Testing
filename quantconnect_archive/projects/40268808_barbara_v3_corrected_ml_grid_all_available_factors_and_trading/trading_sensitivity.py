from AlgorithmImports import *
import json
from itertools import product
import statsmodels.api as sm
from factor_research import session_dates

TRADING_GRID={
    "quantile":[0.1,0.2,0.3],
    "weighting":["equal","inverse_vol"],
    "rebalance_months":[1,3],
    "max_hold_sessions":[21,63],
    "direction":["long_short","long_only"],
    "stop_loss":[0.0,0.05,0.10],
    "take_profit":[0.0,0.10,0.20],
    "trailing":[0.0,0.05,0.10],
    "gross":[0.5,1.0],
    "cost_stress_bps":[0,5,10],
}
RISK_GRID=list(product(TRADING_GRID["max_hold_sessions"],TRADING_GRID["stop_loss"],
                       TRADING_GRID["take_profit"],TRADING_GRID["trailing"],TRADING_GRID["gross"]))


def portfolio_metrics(r):
    r=np.asarray(r,dtype=float)
    if len(r)==0:
        return {"CAGR":0.0,"Sharpe":0.0,"max_drawdown":0.0,"total_return":0.0}
    wealth=np.cumprod(1+r)
    peak=np.maximum.accumulate(np.r_[1.0,wealth])[1:]
    volatility=float(np.std(r,ddof=1))
    return {"CAGR":float(wealth[-1]**(252/len(r))-1) if wealth[-1]>0 else -1.0,
            "Sharpe":float(np.mean(r)/volatility*np.sqrt(252)) if volatility>1e-12 else 0.0,
            "max_drawdown":float(np.min(wealth/peak-1)),
            "total_return":float(wealth[-1]-1),
            "annual_volatility":volatility*np.sqrt(252),
            "sessions":len(r)}


def target_weights(frame,q,weighting,direction,study,signal):
    values=frame.set_index("target").forecast
    if values.nunique()<2:
        return pd.Series(dtype=float)
    ranks=values.rank(pct=True)
    longs=ranks>1-q
    shorts=(ranks<=q) if direction=="long_short" else pd.Series(False,index=ranks.index)
    if not longs.any() or (direction=="long_short" and not shorts.any()):
        return pd.Series(dtype=float)
    base=pd.Series(1.0,index=values.index)
    if weighting=="inverse_vol":
        cut=int(study.daily_closes.index.searchsorted(signal.normalize()))
        past=study.daily_closes.iloc[max(0,cut-64):cut].reindex(columns=values.index)
        vol=past.pct_change(fill_method=None).std()
        base=1/vol.clip(lower=0.005)
        base=base.replace([np.inf,-np.inf],np.nan).fillna(base.median())
    result=pd.Series(0.0,index=values.index)
    long_cap=0.5 if direction=="long_short" else 1.0
    result.loc[longs]=long_cap*base[longs]/base[longs].sum()
    if shorts.any():
        result.loc[shorts]=-0.5*base[shorts]/base[shorts].sum()
    return result[result.ne(0)]


class TradingSensitivity:
    def __init__(self,qb,study,experiment):
        self.qb,self.study,self.experiment=qb,study,experiment
        self.results={}
        self.selected={}
        self.baseline={}
        self.daily_paths={}
        self.calendar=study.daily_opens.index

    def run_group(self,predictions,period,q,weighting,months,direction,return_paths=False):
        year0,year1=(2019,2022) if period=="validation" else (2023,2025)
        boundary=pd.Timestamp(2022,12,1) if period=="validation" else pd.Timestamp(year1+1,1,1)
        endpoint=self.calendar[self.calendar>=boundary][0]
        calendar=self.calendar[(self.calendar>=pd.Timestamp(year0,1,1)) & (self.calendar<=endpoint)]
        frames=list(predictions.groupby("signal"))
        frames=[(s,f) for s,f in frames if year0<=s.year<=year1]
        # Select a schedule by elapsed calendar months from the first available signal.
        scheduled=[(s,f) for s,f in frames if ((s.year-year0)*12+s.month-1)%months==0]
        risk_count=len(RISK_GRID)
        returns=np.zeros((risk_count,len(calendar)-1))
        turnover=np.zeros_like(returns)
        for number,(signal,frame) in enumerate(scheduled):
            start=int(calendar.searchsorted(signal.normalize()))
            if start>=len(calendar)-1:
                continue
            next_signal=scheduled[number+1][0].normalize() if number+1<len(scheduled) else pd.Timestamp(year1+1,1,1)
            end=int(calendar.searchsorted(next_signal))
            end=min(end,len(calendar)-1)
            if end<=start:
                continue
            dates=calendar[start:end+1]
            weights=target_weights(frame,q,weighting,direction,self.study,signal)
            if weights.empty:
                continue
            prices=self.study.daily_opens.reindex(index=dates,columns=weights.index).ffill()
            closes=self.study.daily_closes.reindex(index=dates[:-1],columns=weights.index).ffill()
            eligible=prices.iloc[0].notna() & prices.iloc[0].gt(0)
            weights=weights[eligible]
            prices=prices.loc[:,eligible]
            closes=closes.loc[:,eligible]
            if weights.empty:
                continue
            p=prices.to_numpy(dtype=float)
            c=closes.to_numpy(dtype=float)
            # No future-based removal: gaps after entry use last observable marks.
            for j in range(len(c)):
                bad=~np.isfinite(c[j])
                c[j,bad]=p[j,bad]
            side=np.sign(weights.to_numpy())
            profit=side*(c/p[0]-1)
            peaks=np.maximum.accumulate(np.maximum(0,profit),axis=0)
            n=len(dates)-1
            trigger_cache={}
            path_cache={}
            for row,(holding,stop,take,trail,gross) in enumerate(RISK_GRID):
                trigger_key=(stop,take,trail)
                if trigger_key not in trigger_cache:
                    hits=np.zeros_like(profit,dtype=bool)
                    if stop:
                        hits |= profit<=-stop
                    if take:
                        hits |= profit>=take
                    if trail:
                        hits |= peaks-profit>=trail
                    trigger_cache[trigger_key]=np.where(hits.any(axis=0),hits.argmax(axis=0)+1,n)
                path_key=(holding,stop,take,trail)
                if path_key not in path_cache:
                    exit_index=np.minimum(trigger_cache[trigger_key],min(holding,n))
                    path=p[np.minimum(np.arange(n+1)[:,None],exit_index[None,:]),np.arange(len(weights))[None,:]]
                    pnl=np.nansum((path/p[0]-1)*weights.to_numpy(),axis=1)
                    exit_base=np.abs(weights.to_numpy())*path[-1]/p[0]
                    path_cache[path_key]=(exit_index,pnl,exit_base)
                exit_index,pnl,exit_base=path_cache[path_key]
                w=weights.to_numpy()*gross
                wealth=1+gross*pnl
                if np.any(wealth<=0):
                    raise ValueError("Research portfolio insolvent")
                returns[row,start:end]=wealth[1:]/wealth[:-1]-1
                turnover[row,start]+=np.abs(w).sum()
                exit_notional=exit_base*gross
                np.add.at(turnover[row],start+exit_index-1,exit_notional/wealth[exit_index])
        # Cost stress is a reporting deduction with conservative full round trips.
        # Executable backtests retain LEAN default costs; this does not override them.
        all_rows=[]
        for row,(holding,stop,take,trail,gross) in enumerate(RISK_GRID):
            for bps in TRADING_GRID["cost_stress_bps"]:
                r=returns[row]-turnover[row]*bps/10000
                year_scores=[portfolio_metrics(r[calendar[:-1].year==year])["Sharpe"] for year in range(year0,year1+1)]
                record={"yearly_median_Sharpe":float(np.median(year_scores)),
                        "yearly_Sharpe_std":float(np.std(year_scores)),
                        "positive_years":int(sum(v>0 for v in year_scores)),
                        "period":period,"quantile":q,"weighting":weighting,"rebalance_months":months,
                        "direction":direction,"max_hold_sessions":holding,"stop_loss":stop,
                        "take_profit":take,"trailing":trail,"gross":gross,"cost_stress_bps":bps,
                        **portfolio_metrics(r)}
                all_rows.append(record)
        if return_paths:
            return all_rows,calendar[:-1],returns,turnover
        return all_rows

    def run(self):
        for model,valid in self.experiment.validation_predictions.items():
            if model in self.selected or model not in self.experiment.test_predictions:
                continue
            rows=[]
            test=self.experiment.test_predictions[model]
            for period,predictions in (("validation",valid),("test",test)):
                for q,weighting,months,direction in product(TRADING_GRID["quantile"],TRADING_GRID["weighting"],
                                                           TRADING_GRID["rebalance_months"],TRADING_GRID["direction"]):
                    rows.extend(self.run_group(predictions,period,q,weighting,months,direction))
            table=pd.DataFrame(rows)
            self.results[model]=table
            self.qb.object_store.save(f"barbara-ml/{Globals.project_id}/trading_grid_{model}.csv",table.to_csv(index=False))
            # Select on pre-2023 validation at the middle stress level only.
            candidates=table[table.period.eq("validation") & table.cost_stress_bps.eq(5)].copy()
            candidates["selection_score"]=candidates.yearly_median_Sharpe-0.5*candidates.yearly_Sharpe_std
            candidates["passes_year_stability"]=candidates.positive_years.ge(3)
            best=candidates.sort_values(["passes_year_stability","selection_score","gross"],ascending=[False,False,True]).iloc[0]
            params={k:best[k].item() if hasattr(best[k],"item") else best[k] for k in TRADING_GRID}
            mask=table.period.eq("test")
            for k,v in params.items():
                mask &= table[k].eq(v)
            report={"model":model,"validation_selected_parameters":params,
                    "validation":{k:v.item() if hasattr(v,"item") else v for k,v in best.to_dict().items()},
                    "test":{k:v.item() if hasattr(v,"item") else v for k,v in table[mask].iloc[0].to_dict().items()}}
            _,dates,paths,turns=self.run_group(test,"test",float(params["quantile"]),params["weighting"],
                                               int(params["rebalance_months"]),params["direction"],return_paths=True)
            risk_key=(int(params["max_hold_sessions"]),float(params["stop_loss"]),float(params["take_profit"]),
                      float(params["trailing"]),float(params["gross"]))
            risk_row=RISK_GRID.index(risk_key)
            daily=pd.Series(paths[risk_row]-turns[risk_row]*float(params["cost_stress_bps"])/10000,index=dates)
            self.daily_paths[model]=daily
            aligned=pd.concat([daily.rename("strategy"),self.study.ff_daily],axis=1).reindex(dates).dropna()
            regressors=[c for c in aligned if c.startswith("FF_")]
            if len(aligned)>100 and len(regressors)==6 and aligned.strategy.std()>1e-12:
                fit=sm.OLS(aligned.strategy-aligned.RF,sm.add_constant(aligned[regressors])).fit(
                    cov_type="HAC",cov_kwds={"maxlags":21})
                report["approx_FF6_alpha_annual"]=float(fit.params["const"]*252)
                report["approx_FF6_alpha_HAC_t"]=float(fit.tvalues["const"])
            report["annual_one_way_turnover"]=float(turns[risk_row].mean()*252/2)
            report["FF_alignment_caveat"]="Open to open strategy versus close based QC factors is approximate"
            self.selected[model]=report
            self.qb.object_store.save(f"barbara-ml/{Globals.project_id}/selected_strategies.json",json.dumps(self.selected))
            marginals=table.groupby(["period","quantile","weighting","direction"]).agg(
                median_Sharpe=("Sharpe","median"),worst_Sharpe=("Sharpe","min"),best_Sharpe=("Sharpe","max"),
                median_CAGR=("CAGR","median"),worst_drawdown=("max_drawdown","min")).reset_index()
            self.qb.object_store.save(f"barbara-ml/{Globals.project_id}/sensitivity_summary_{model}.csv",marginals.to_csv(index=False))
            print("TRADING_SENSITIVITY_COMPLETE",model,"rows",len(table),"test_CAGR",round(report["test"]["CAGR"],5),flush=True)
        return self.selected
