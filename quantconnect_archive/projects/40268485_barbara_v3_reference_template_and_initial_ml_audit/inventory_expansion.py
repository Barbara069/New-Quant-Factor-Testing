from AlgorithmImports import *
import gc
from factor_research import release_memory, session_dates


def expand_price_inventory(qb, study):
    """Four further inventory adaptations, computed with past completed daily bars."""
    opens, closes, additions = [], [], []
    keys = sorted(study.symbols)
    for start in range(0,len(keys),100):
        batch = keys[start:start+100]
        h = qb.history([study.symbols[k] for k in batch],datetime(2014,1,1),datetime(2026,1,10),
                       Resolution.DAILY,fill_forward=False,data_normalization_mode=DataNormalizationMode.ADJUSTED)
        if h.empty:
            continue
        o=h.open.unstack("symbol")
        c=h.close.unstack("symbol")
        for f in (o,c):
            f.index=session_dates(pd.DatetimeIndex(f.index))
            f.columns=[str(s.id) for s in f.columns]
        opens.append(o)
        closes.append(c)
        monthly=c.groupby(c.index.to_period("M")).last()
        returns=c.pct_change(fill_method=None)
        fields={
            "Mom6m":monthly/monthly.shift(6)-1,
            "MRreversal":monthly.shift(12)/monthly.shift(18)-1,
            "High52":(c/c.rolling(252,min_periods=200).max()).groupby(c.index.to_period("M")).last(),
            "ReturnSkew":returns.groupby(returns.index.to_period("M")).skew(),
        }
        for name,values in fields.items():
            long=values.rename_axis(index="month",columns="target").stack().rename(name)
            additions.append(long)
        del h
        release_memory()
        print("PRICE_EXPANSION_BATCH",start//100+1,flush=True)
    study.daily_opens=pd.concat(opens,axis=1).sort_index()
    study.daily_closes=pd.concat(closes,axis=1).sort_index()
    extra=pd.concat(additions,axis=1).groupby(level=["month","target"]).first()
    # Batch concatenation creates duplicate factor column names. Consolidate horizontally.
    extra=extra.T.groupby(level=0).first().T
    study.panel=study.panel.merge(extra.reset_index(),on=["month","target"],how="left",validate="many_to_one")
    # Rank only the historically eligible, point-in-time GP targets.
    study.panel[list(extra.columns)]=study.panel.groupby("signal")[list(extra.columns)].rank(pct=True)-0.5
    study.features += list(extra.columns)
    study.added_inventory=list(extra.columns)
    print("EXPANDED_INVENTORY",{"requested":151,"available":37+len(extra.columns),
                               "missing":114-len(extra.columns),"FF_states":6,
                               "adaptation":"QC adjusted daily prices; not exact CRSP replication"})
    return study
