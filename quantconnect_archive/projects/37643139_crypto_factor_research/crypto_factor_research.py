"""Crypto version of the company's three-file factor workflow.

Data: QuantConnect historical Bitfinex CryptoUniverse, USD pairs only.
PIT = point in time. IC = Spearman information coefficient.
EW = equal weight. HAC = heteroskedasticity/autocorrelation-consistent errors.
No API keys, today's symbol list, future-return eligibility, or price filling.
"""
from AlgorithmImports import *
from QuantConnect.Research import QuantBook
import pandas as pd
import numpy as np
import statsmodels.api as sm
from IPython.display import display, Markdown

START = datetime(2023, 10, 1)
VALIDATION = datetime(2025, 1, 1)
TEST = datetime(2025, 10, 1)
END = datetime(2026, 10, 15)
TOP_N = 100
MIN_USD_VOLUME = 100000
STABLE_BASES = {'USD','USDT','UST','USDC','DAI','TUSD','FDUSD','USDD','PYUSD','EUR','EURS','EURT','XAUT','PAXG'}

def eligible_ticker(ticker):
    # Selection uses historical row values; this fixed rule does not select winners ex post.
    return ticker.endswith('USD') and ticker[:-3] not in STABLE_BASES

def select_rows(rows):
    eligible = [x for x in rows if eligible_ticker(x.symbol.value)
                and x.close > 0 and x.volume_in_usd is not None
                and x.volume_in_usd >= MIN_USD_VOLUME]
    return sorted(eligible, key=lambda x: (-float(x.volume_in_usd), x.symbol.value))[:TOP_N]

class CryptoFactorResearch:
    def __init__(self, qb, start=START, end=END):
        self.qb = qb
        qb.set_time_zone(TimeZones.UTC)
        universe = qb.add_universe(CryptoUniverse.bitfinex(lambda rows: [x.symbol for x in rows]))
        self.raw = qb.history(universe, start-timedelta(days=400), end, flatten=True)
        if self.raw.empty:
            raise ValueError('Historical CryptoUniverse is empty: cannot replace it with current symbols.')
        frame = self.raw.reset_index()
        # Flattened CryptoUniverse rows carry the underlying pair in the symbol index.
        frame['time'] = pd.to_datetime(frame['time']).dt.tz_localize(None)
        frame['ticker'] = frame['symbol'].map(lambda x: x.value if hasattr(x,'value') else str(x).split(' ')[0])
        if frame.duplicated(['time','ticker']).any():
            raise ValueError('Duplicate timestamp/pair rows need inspection before testing.')
        self.frame = frame
        self.close = frame.pivot(index='time',columns='ticker',values='close').sort_index()
        self.open = frame.pivot(index='time',columns='ticker',values='open').reindex(self.close.index)
        self.volume = frame.pivot(index='time',columns='ticker',values='volumeinUsd' if 'volumeinUsd' in frame else 'volumeinusd').reindex_like(self.close)
        # Reindex natural days: a gap stays NaN, never compressed into a one-day return.
        days = pd.date_range(self.close.index.min(),self.close.index.max(),freq='D')
        self.close,self.open,self.volume = [x.reindex(days) for x in (self.close,self.open,self.volume)]
        self.candidate = pd.DataFrame(False,index=days,columns=self.close.columns)
        for time, row in self.volume.iterrows():
            valid = row.where(self.close.loc[time]>0).dropna()
            valid = valid[[eligible_ticker(c) for c in valid.index]]
            valid = valid[valid>=MIN_USD_VOLUME].sort_values(ascending=False,kind='stable').head(TOP_N)
            self.candidate.loc[time,valid.index] = True
        # 30 consecutive historical valid daily rows; never require future survival.
        valid = (self.close>0)&(self.volume>0)
        self.member = self.candidate & valid.rolling(30,min_periods=30).sum().eq(30)
        self.start,self.end = pd.Timestamp(start),pd.Timestamp(end)
        # Conservative full extra day of delay: row t is known by t; enter open t+1.
        # Universe OHLC at timestamp t describes the day ending at t, not starting at t.
        # Thus raw open[t+2] is the actual t+1 open and raw open[t+3] the t+2 open.
        self.forward = self.open.shift(-3)/self.open.shift(-2)-1
        self.daily = self.close/self.close.shift(1)-1
        self.audit()

    def audit(self):
        observed = self.close.notna()
        counts = self.member.loc[self.start:self.end].sum(axis=1)
        audit = pd.DataFrame({'first_row':observed.idxmax(),
                              'last_row':observed.iloc[::-1].idxmax(),
                              'observed_days':observed.sum(),
                              'ever_selected':self.member.any()})
        display(audit.sort_values('first_row'))
        display(counts.describe().to_frame('historically_selected_coins'))
        print('PIT selection: historical rows, lagged execution, no current-list intersection.')
        print('SURVIVORSHIP: historical membership used; complete exchange delisting coverage UNKNOWN.')
        print('NaN = missing/unavailable data, NOT bankruptcy. No zero return or ffill replacement.')
        self.audit_table = audit
        # This is an audit gate, NOT a retrospective deletion of losing observations.
        usd=self.frame[self.frame.ticker.map(eligible_ticker)].copy()
        self.suspect_quotes=usd[(usd.low<=0)|(usd.high/usd.low>1000)]
        self.data_valid=self.suspect_quotes.empty
        display(self.suspect_quotes[['time','ticker','open','high','low','close','volumeinusd']].head(20))
        print('DATA VALIDITY GATE:', 'PASS basic sanity only' if self.data_valid else 'FAILED: extreme OHLC scale discrepancies; results below are DIAGNOSTIC ONLY', 'suspect_rows',len(self.suspect_quotes))

    def score(self,j=1,s=0):
        return (self.close.shift(s)/self.close.shift(s+j)-1).where(self.member)

    def portfolio(self,score,k=1,direction=1):
        # Equal-count deciles, deterministic ticker tie break, known information only.
        targets = pd.DataFrame(0.0,index=score.index,columns=score.columns)
        for n in range(0,len(score),k):
            row = score.iloc[n].dropna().sort_values(kind='stable')
            if len(row)<20: continue
            leg = max(1,int(len(row)*0.1))
            targets.iloc[n:n+k,targets.columns.get_indexer(row.index[-leg:])] = direction*0.5/leg
            targets.iloc[n:n+k,targets.columns.get_indexer(row.index[:leg])] = -direction*0.5/leg
        # Signal t targets the return from t+1 open to t+2 open.
        missing_held = ((targets!=0)&self.forward.isna()).any(axis=1)
        returns = (targets*self.forward).sum(axis=1).mask(missing_held)
        # Dollar turnover accounts for buy-and-hold weight drift between executions.
        previous = targets.shift(1).fillna(0)
        previous_r = self.forward.shift(1)
        previous_portfolio_r = (previous*previous_r).sum(axis=1)
        drifted = previous*(1+previous_r.fillna(0)).div(1+previous_portfolio_r,axis=0)
        turnover = (targets-drifted).abs().sum(axis=1)
        ic = score.rank(axis=1).corrwith(self.forward.rank(axis=1),axis=1)
        return {'r':returns,'turnover':turnover,'ic':ic,'weights':targets,'missing':missing_held}

    @staticmethod
    def mean_test(series):
        x=series.dropna()
        if len(x)<40 or x.std()==0: return np.nan,np.nan,len(x)
        iid=x.mean()/x.std()*np.sqrt(len(x))
        fits=[sm.OLS(x.to_numpy(),np.ones((len(x),1))).fit(cov_type='HAC',cov_kwds={'maxlags':lag}) for lag in (7,14,30)]
        worst=min(fits,key=lambda f:abs(float(f.tvalues[0])))
        return iid,float(worst.tvalues[0]),len(x)

    def test(self,j=1,s=0,k=1):
        result=self.portfolio(self.score(j,s),k)
        train=result['r'].loc[(result['r'].index>=self.start)&(result['r'].index<pd.Timestamp(VALIDATION)-pd.Timedelta(days=2))]
        # Template allows either sign; direction uses TRAIN only, never test returns.
        direction=1 if train.mean()>=0 else -1
        result=self.portfolio(self.score(j,s),k,direction)
        benchmark=self.forward['BTCUSD']
        # Crypto analogues, not claimed to be the published CMKT/CSMB/CMOM factors.
        control_scores={'lagged_volume':self.volume.shift(1).where(self.member),
                        'volatility_30d':self.daily.rolling(30).std().where(self.member),
                        'momentum_21d':self.score(21,0)}
        controls=pd.DataFrame({name:self.portfolio(v)['r'] for name,v in control_scores.items()})
        factors=pd.concat([benchmark.rename('BTC'),controls],axis=1)
        tables=[]
        for stage,a,b in [('train',self.start,pd.Timestamp(VALIDATION)),('validation',pd.Timestamp(VALIDATION),pd.Timestamp(TEST)),('test',pd.Timestamp(TEST),self.end)]:
            # Purge forward-return endpoints across the train/validation/test boundaries.
            mask=(result['r'].index>=a)&(result['r'].index+pd.Timedelta(days=2)<b)
            r=result['r'][mask]; ic=direction*result['ic'][mask]
            iid,t,n=self.mean_test(r); ic_iid,ic_t,ic_n=self.mean_test(ic)
            sample=pd.concat([r.rename('strategy'),factors],axis=1).loc[mask].dropna()
            model=sm.OLS(sample.strategy,sm.add_constant(sample.drop(columns='strategy')))
            iid_fit=model.fit()
            fit=model.fit(cov_type='HAC',cov_kwds={'maxlags':30})
            display(Markdown('### '+stage+' regression — full HAC(30) summary'))
            print(fit.summary())
            correlations=factors.loc[mask].corrwith(r)
            copy=float(correlations.abs().max())
            complete=not bool(result['missing'][mask].any())
            table=pd.DataFrame({'value':[ic.mean(),r.mean()*365,float(fit.params['const'])*365,copy],
                 'template_t':[ic_iid,iid,float(iid_fit.tvalues['const']),np.nan],
                 'HAC_t':[ic_t,t,float(fit.tvalues['const']),np.nan]},index=['IC','spread gross1 annual mean','alpha annual mean','copy correlation'])
            table['passes']=[ic_t>=3,t>=3,float(fit.tvalues['const'])>=3,copy<0.7]
            table['template_passes']=[ic_iid>=3,iid>=3,float(iid_fit.tvalues['const'])>=3,copy<0.7]
            table['data_valid']=self.data_valid
            table['stage']=stage; tables.append(table)
            display(table)
            print('Finding:',stage,'direction',direction,'complete held-price path',complete,'all statistical gates',bool(table.passes.all()),'n',n)
            print('Gross cumulative (only meaningful if complete):',float((1+r).prod()-1) if complete else 'UNKNOWN')
            print('Mean absolute traded weight/day:',result['turnover'][mask].mean())
            # Research graph, one stage at a time; missing returns visibly break the curve.
            import matplotlib.pyplot as plt
            fig,ax=plt.subplots(figsize=(10,3)); (1+r).cumprod(skipna=False).plot(ax=ax,title=f'{stage}: J{j} S{s} K{k} days, gross exposure=1'); ax.set_ylabel('Gross wealth'); plt.show()
        self.result,self.tables,self.direction=result,pd.concat(tables),direction
        print('FINAL:', 'DATA FAILED; no accepted alpha conclusion' if not self.data_valid else 'Statistical results require historical-coverage and borrow/cost validation; these remain UNKNOWN until audited.')
        return self.tables

    def save(self,name='crypto_template_1d'):
        import json
        # Preserve all existing Object Store keys. One versioned key for this replication.
        rows=[]
        for stamp,weights in self.result['weights'].iterrows():
            entry=stamp+pd.Timedelta(days=1,minutes=5)
            if entry<pd.Timestamp(TEST) or entry>=self.end: continue
            rows.append({'entry':entry.isoformat(),'weights':{str(k):float(v) for k,v in weights.items() if v!=0}})
        payload={'name':name,'data_valid':self.data_valid,'direction_train_only':self.direction,'source':'QC Bitfinex historical CryptoUniverse',
                 'coverage':'historical delisting completeness UNKNOWN','rows':rows}
        key='crypto-factor-template/v1/targets.json'
        assert self.qb.object_store.save(key,json.dumps(payload))
        print('Saved targets:',key,'days',len(rows),'test only; no API key.')
