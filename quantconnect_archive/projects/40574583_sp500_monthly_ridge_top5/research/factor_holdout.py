"""2026 prospective-period replay of the existing annual Ridge with one predefined flag removed.

Only a matching archived signal dated on the preceding SPY session enters the design.
Outcomes are fetched in a separate step after both schedules and digests are frozen.
"""
from datetime import datetime
import gzip
import hashlib
import io
import json
import math
import numpy as np
import pandas as pd
import ml_research as original
from AlgorithmImports import DataNormalizationMode, Resolution, SecurityIdentifier, Symbol

SOURCE = 40312832
TARGET = "fundamental_intangible_return_sales"
MODES = ("full", "no_sales_flag")
FIRST = "2026-01-02"
LIMIT = "2026-09-01"  # Last planned liquidation; full month holding closes at its first open.
HISTORY_STOP = datetime(2026, 9, 4)
PREFIX = "intangible-holdout-20261204"


def key(pid, name):
    return f"columbia-factors/{int(pid)}/{PREFIX}/{name}"


def _dump(x):
    return json.dumps(x, separators=(",", ":"), allow_nan=False)


def _hash(x):
    return hashlib.sha256(x.encode()).hexdigest()


def _j(store, pid, name):
    return json.loads(store.read(key(pid, name)))


def _a(store, pid, name):
    return original._arrays(store, key(pid, name))


def _put(store, pid, name, value):
    path, text = key(pid, name), _dump(value)
    if not store.save(path, text) or store.read(path) != text:
        raise IOError("Failed readback "+path)
    return _hash(text)


def _savea(store, pid, name, **kw):
    return original._save_arrays(store, key(pid,name), **kw)


def prepare_pool(qb, pid):
    store=qb.object_store
    if store.contains_key(key(pid,"pool.json")) and store.contains_key(key(pid,"cache/pool.npz")):
        return _j(store,pid,"pool.json")
    spy=qb.add_equity("SPY",Resolution.DAILY).symbol
    h=qb.history(spy, datetime(2025,12,10), HISTORY_STOP, Resolution.DAILY, fill_forward=False)
    if h.empty:
        raise ValueError("No actual SPY history for holdout")
    days=original._session_dates(h.index.get_level_values("time")).unique().sort_values()
    if days.max() < pd.Timestamp(FIRST):
        raise ValueError("SPY history ends before holdout")
    month_start=pd.Series(days, index=days).groupby(days.to_period("M")).min()
    cohorts=[]
    for period in pd.period_range("2026-01","2026-08",freq="M"):
        if period not in month_start or period+1 not in month_start:
            break
        entry,ex=month_start[period],month_start[period+1]
        lag=days[days.get_loc(entry)-1]
        if not (lag<entry<ex) or ex>pd.Timestamp(LIMIT):
            raise ValueError("Unexpected monthly calendar ordering")
        cohorts.append([v.strftime("%Y-%m-%d") for v in (entry,lag,ex)])
    if not cohorts or cohorts[0][:2]!=[FIRST,"2025-12-31"]:
        raise ValueError("No complete monthly price-calendar interval from 2026-01-02")
    etf=qb.add_universe(qb.universe.etf(spy))
    history=qb.universe_history(etf, datetime(2025,10,1), HISTORY_STOP, flatten=True)
    if history.empty:
        raise ValueError("Historical SPY-constituent snapshots absent")
    times=original._ny(history.index.get_level_values("time"))
    ids=history.index.get_level_values("symbol").map(original._sid)
    output={n:[] for n in ("day","lag","exit","sid")}
    snapshots=[]
    for entry,lag,ex in cohorts:
        cutoff=pd.Timestamp(entry)+pd.Timedelta(hours=9,minutes=15)
        stamp=times[times<cutoff].max()
        if pd.isna(stamp) or stamp >= cutoff:
            raise ValueError("Unavailable decision-time membership "+entry)
        members=sorted(set(ids[times==stamp]))
        if len(members)<350:
            raise ValueError("Too few SPY members "+entry)
        snapshots.append(dict(date=entry,lag=lag,exit=ex,published=str(stamp),members=len(members),
                              days_since_publication=float((cutoff-stamp)/pd.Timedelta(days=1))))
        for col, val in (("day",entry),("lag",lag),("exit",ex)):
            output[col].extend([val]*len(members))
        output["sid"].extend(members)
    _savea(store,pid,"cache/pool.npz",**{col:np.asarray(v,dtype=str) for col,v in output.items()})
    receipt=dict(months=snapshots,calendar_first=str(days[0].date()),calendar_last=str(days[-1].date()),
                 upper_liquidation_limit=LIMIT,previous_session_lag=1,
                 member_rule="Most recent available historical SPY constituent snapshot strictly before 09:15 NY")
    _put(store,pid,"pool.json",receipt)
    return receipt


def _scan(payload, idx, extra=None):
    """Read frozen-format archive; duplicate finite matches fail as in original monthly pipeline."""
    dates=idx.get_level_values(0)
    target_dates=set(dates)
    relevant=target_dates | (set(extra.get_level_values(0)) if extra is not None else set())
    vals=np.full(len(idx),np.nan)
    prior=np.full(len(extra),np.nan) if extra is not None else None
    counts={str(t):0 for t in sorted(target_dates)}
    first,last=None,None
    def fill(index, buf, tt, names, nums):
        i=index.get_indexer(pd.MultiIndex.from_arrays((tt,names)))
        keep=(i>=0) & np.isfinite(nums)
        pos=i[keep]
        if len(pos)!=len(np.unique(pos)) or np.isfinite(buf[pos]).any():
            raise ValueError("Duplicate finite archive values on the same date and canonical security")
        buf[pos]=nums[keep]
    with gzip.GzipFile(fileobj=io.BytesIO(payload)) as stream:
        if not stream.readline().startswith(b"window,"):
            stream.seek(0)
        for chunk in pd.read_csv(stream,usecols=["session","target","value"],dtype={"session":str,"target":str},chunksize=100000):
            d=chunk["session"].str.slice(0,10)
            good=d.dropna()
            if len(good):
                f,l=str(good.min()),str(good.max())
                first=f if first is None else min(first,f)
                last=l if last is None else max(last,l)
            take=d.isin(relevant)
            if not take.any():
                continue
            part=chunk[take]
            dd=d[take]
            for v,c in dd[dd.isin(target_dates)].value_counts().items():
                counts[v]+=int(c)
            nums=pd.to_numeric(part["value"],errors="coerce").to_numpy(dtype=float)
            fill(idx,vals,dd,part["target"],nums)
            if extra is not None:
                fill(extra,prior,dd,part["target"],nums)
    return vals,prior,dict(first_session=first,last_session=last,archive_rows_by_lag=counts)


def prepare_features(qb,pid,start=0,stop=28,refresh=False):
    """Resumable archive ingestion. Each completed feature has data and an audit record."""
    store=qb.object_store
    if not (0<=start<stop<=len(original.FEATURES)):
        raise ValueError("Invalid feature slice")
    prepare_pool(qb,pid)
    pool=_a(store,pid,"cache/pool.npz")
    idx=pd.MultiIndex.from_arrays((pool["lag"],pool["sid"]))
    if not idx.is_unique:
        raise ValueError("Duplicate holdout membership date and security")
    prior=json.loads(store.read(original._key(SOURCE,"panel_summary.json")))
    if list(original.FEATURES)!=prior["features"] or list(original.CORE)!=prior["core_features"]:
        raise ValueError("Canonical feature order mismatch")
    old_ref=None
    result={}
    for n in original.FEATURES[start:stop]:
        rk=f"cache/coverage/{n}.json"
        ck=f"cache/features/{n}.npz"
        if not refresh and store.contains_key(key(pid,rk)) and store.contains_key(key(pid,ck)):
            result[n]=_j(store,pid,rk)
            continue
        archive="columbia-factors/"+original.FILES[n]+".gz"
        if not store.contains_key(archive):
            raise ValueError("Missing original source Object Store archive "+archive)
        payload=bytes(store.read_bytes(archive))
        digest=hashlib.sha256(payload).hexdigest()
        matches=digest==prior["feature_source_sha256"][n]
        extra=None
        if not matches:
            if old_ref is None:
                b=original._arrays(store,original._key(SOURCE,"cache/base.npz"))
                take=np.flatnonzero((b["day"]>="2020") & (b["day"]<"2026"))
                old_ref=(pd.MultiIndex.from_arrays((b["lag"][take],b["sid"][take])),take)
            extra=old_ref[0]
        values,past,audit=_scan(payload,idx,extra)
        old_rows=0
        if not matches:
            prev=original._arrays(store,original._key(SOURCE,f"cache/features/{n}.npz"))
            prev_vals=prev["value"][old_ref[1]]
            if not np.array_equal(prev_vals,past,equal_nan=True):
                raise ValueError("Revised archive alters historical 2020–25 raw observations: "+n)
            old_rows=len(prev_vals)
        num={str(lag):int(np.isfinite(values[pool["lag"]==lag]).sum()) for lag in sorted(set(pool["lag"]))}
        audit.update(name=n,archive=archive,sha256=digest,original_sha256=prior["feature_source_sha256"][n],
                     original_archive_byte_identical=bool(matches),revalidated_historical_stock_months=old_rows,
                     in_pool_finite_by_lag=num)
        _savea(store,pid,ck,value=values)
        _put(store,pid,rk,audit)
        result[n]=audit
    return result


def _get_design(pool,columns):
    frame=pd.DataFrame(columns,columns=original.FEATURES)
    has=frame.notna()
    keep=has[list(original.CORE)].all(axis=1).to_numpy() & (has.sum(axis=1).to_numpy()>=20)
    ranks=frame.groupby(pool["day"],sort=False).rank(method="average",pct=True)-0.5
    missing=~np.isfinite(ranks.to_numpy()[:,len(original.CORE):])
    return keep,np.column_stack((ranks.fillna(0.).to_numpy(dtype=np.float32),missing)),missing


def _fits(panel):
    cutoff=FIRST
    known=(panel["exit"]<cutoff)&np.isfinite(panel["label"])
    if not known.any():
        raise ValueError("No matured training rows")
    names=list(original.FEATURES)
    extras=names[len(original.CORE):]
    ix=len(names)+extras.index(TARGET)
    full=np.column_stack((panel["X"],panel["missing"]))
    train=full[known]
    y=panel["label"][known]
    ix_keep=np.delete(np.arange(full.shape[1]),ix)
    result={}
    for mode,cols in (("full",None),("no_sales_flag",ix_keep)):
        est=original._estimator("ridge")
        est.fit(train if cols is None else train[:,cols],y)
        result[mode]=(est,cols)
    days=np.unique(panel["day"][known])
    last_exit=str(max(panel["exit"][known]))
    if not (last_exit < cutoff and len(days)>=81 and str(days[-1])[:7]=="2025-11"):
        raise ValueError("Canonical frozen training panel is not complete through November 2025")
    return result,dict(cutoff=cutoff,first_train_month=str(days[0]),last_train_month=str(days[-1]),
                       last_train_label_exit=last_exit,train_rows=int(known.sum()),train_months=len(days),
                       excluded_finite_labels_ending_at_first_auction=int(((panel["exit"]==cutoff)&np.isfinite(panel["label"])).sum()),
                       feature_count=len(names),full_design_columns=train.shape[1],restricted_design_columns=len(ix_keep),
                       removed_column="missing:"+TARGET,kept_underlying_factor=TARGET,
                       removed_flag_train_positives=int(train[:,ix].sum()),removed_flag_full_coefficient=float(result["full"][0].coef_[ix]),
                       full_coef_sha256=hashlib.sha256(result["full"][0].coef_.tobytes()).hexdigest(),
                       restricted_coef_sha256=hashlib.sha256(result["no_sales_flag"][0].coef_.tobytes()).hexdigest(),
                       learner=result["full"][0].get_params(),model="annual expanding Ridge")


def finish(qb,pid):
    store=qb.object_store
    pool_info=prepare_pool(qb,pid)
    pool=_a(store,pid,"cache/pool.npz")
    coverage={n:_j(store,pid,f"cache/coverage/{n}.json") for n in original.FEATURES}
    columns={n:_a(store,pid,f"cache/features/{n}.npz")["value"] for n in original.FEATURES}
    keep,design,miss=_get_design(pool,columns)
    old=original._arrays(store,original._key(SOURCE,"cache/panel.npz"))
    models,training=_fits(old)
    schedules={m:[] for m in MODES}
    mindex=list(original.FEATURES[len(original.CORE):]).index(TARGET)
    month_records=[]
    valid_months=[]
    stopped=False
    frozen_pool=[]
    raw_scores=[]
    for cal in pool_info["months"]:
        d,lag,ex=cal["date"],cal["lag"],cal["exit"]
        expired=[n for n,v in coverage.items() if not (v["first_session"] and v["first_session"]<=lag<=v["last_session"])]
        no_dated_rows=[n for n,v in coverage.items() if v["archive_rows_by_lag"].get(lag,0)==0]
        zero_pool=[n for n,v in coverage.items() if v["in_pool_finite_by_lag"].get(lag,0)==0]
        rows=np.flatnonzero((pool["day"]==d)&keep)
        # A no-row internal gap can be genuine in a sparse noncore column. Here all 28 original
        # archives represent daily snapshots; without any dated records archive activity is unknown.
        reason=[]
        if expired: reason.append("outside archived sessions")
        if no_dated_rows: reason.append("no exact session rows in an archive")
        if not len(rows): reason.append("no eligible stocks")
        if reason: stopped=True
        r=dict(date=d,lag=lag,exit=ex,eligible=len(rows),outside_archive=expired,no_exact_date_rows=no_dated_rows,
               no_finite_in_pool=zero_pool,status="excluded" if stopped else "used",reasons=reason,
               previously_truncated=bool(stopped and not reason))
        month_records.append(r)
        if stopped:
            continue
        ids=pool["sid"][rows]
        if len(set(ids))!=len(ids):
            raise ValueError("Duplicate eligible SID on "+d)
        frozen_pool.append({"date":d,"symbols":sorted(ids.tolist())})
        r["eligible_sha256"]=_hash(_dump(frozen_pool[-1]))
        r["eligible_sales_missing"]=int(miss[rows,mindex].sum())
        picks={}
        stock_scores={}
        for m,(model,cols) in models.items():
            xx=design[rows]
            scores=model.predict(xx if cols is None else xx[:,cols])
            if not np.isfinite(scores).all():
                raise ValueError("Nonfinite stock predictions")
            order=np.lexsort((ids,-scores))[:math.ceil(len(rows)/10)]
            chosen=ids[order].tolist()
            if len(set(chosen))!=len(chosen) or any(s not in set(ids) for s in chosen):
                raise ValueError("Invalid picks")
            schedules[m].append({"date":d,"symbols":chosen})
            stock_scores[m]=scores.tolist()
            picks[m]=set(chosen)
            r[m+"_selected_sales_missing"]=int(miss[rows[order],mindex].sum())
        r["top_n"]=len(picks["full"])
        r["common_picks"]=len(picks["full"] & picks["no_sales_flag"])
        raw_scores.append(dict(date=d,exit=ex,symbols=ids.tolist(),**stock_scores))
        valid_months.append(d)
    manifest=dict(schema=1,source_project=SOURCE,research_project=int(pid),settings=training,months=month_records,
                  formations=valid_months,terminal_exit=(month_records[len(valid_months)-1]["exit"] if valid_months else None),
                  first_formation=valid_months[0] if valid_months else None,last_formation=valid_months[-1] if valid_months else None,
                  schedule_count=len(valid_months),pool_sha256=_hash(_dump(frozen_pool)),
                  planned_liquidation_by=LIMIT,common_eligible_pool=True,
                  source_keys={n:v["archive"] for n,v in coverage.items()},
                  all_original_archives_byte_identical=all(v["original_archive_byte_identical"] for v in coverage.values()),
                  member_snapshot_rule=pool_info["member_rule"],schedules={},
                  output_kind="order schedules only; never used 2026 security returns in scoring")
    if valid_months:
        for m,s in schedules.items():
            manifest["schedules"][m]={"key":key(pid,m+".json"),"sha256":_put(store,pid,m+".json",s),
                                      "months":len(s),"selected_stock_months":sum(len(d["symbols"]) for d in s)}
        _put(store,pid,"cache/scores.json",raw_scores)
    manifest["status"]="ready" if valid_months else "missing original dated factor data at start"
    _put(store,pid,"archive-coverage.json",coverage)
    _put(store,pid,"manifest.json",manifest)
    return manifest


def _frozen(qb,pid):
    s=qb.object_store
    m=_j(s,pid,"manifest.json")
    if m["status"]!="ready":
        raise ValueError("No independently frozen schedules")
    schedules={}
    for mode in MODES:
        info=m["schedules"][mode]
        raw=s.read(info["key"])
        if _hash(raw)!=info["sha256"]:
            raise ValueError("Saved schedule changed: "+mode)
        schedules[mode]={d["date"]:d["symbols"] for d in json.loads(raw)}
    scored=_j(s,pid,"cache/scores.json")
    if [d["date"] for d in scored]!=m["formations"]:
        raise ValueError("Unexpected cached scoring dates")
    for row in scored:
        sid=np.array(row["symbols"])
        for mode in MODES:
            order=np.lexsort((sid,-np.array(row[mode])))[:math.ceil(len(sid)/10)]
            if sid[order].tolist()!=schedules[mode][row["date"]]:
                raise ValueError("Stored predictions do not reproduce both frozen schedules")
    return m,schedules,scored


def _batch_count(scored,batch_size):
    symbols=sorted({s for row in scored for s in row["symbols"]})
    return [symbols[i:i+batch_size] for i in range(0,len(symbols),batch_size)]


def prepare_labels(qb,pid,start=0,stop=None,batch_size=50):
    """Optional resumable scoring of realized returns. No training or picks are changed."""
    store=qb.object_store
    m,schedules,scored=_frozen(qb,pid)
    parts=_batch_count(scored,batch_size)
    dates=sorted({d[k] for d in scored for k in ("date","exit")})
    begin=datetime.fromisoformat(dates[0])
    end=(pd.Timestamp(dates[-1])+pd.Timedelta(days=2)).to_pydatetime()
    for i in range(start,min(len(parts),len(parts) if stop is None else stop)):
        name=f"cache/label-quotes-{batch_size}-{i}.json"
        if store.contains_key(key(pid,name)):
            ready=_j(store,pid,name)
            if ready["pool_sha256"]!=m["pool_sha256"] or ready["ids_sha256"]!=_hash(_dump(parts[i])):
                raise ValueError("Existing price cache is linked to different frozen cohorts")
            continue
        syms=[Symbol(SecurityIdentifier.parse(s), s.split(" ")[0]) for s in parts[i]]
        h=qb.history(syms,begin,end,Resolution.DAILY,fill_forward=False,data_normalization_mode=DataNormalizationMode.ADJUSTED)
        quotes=[]
        if not h.empty:
            ds=original._session_dates(h.index.get_level_values("time")).strftime("%Y-%m-%d")
            sel=ds.isin(dates)
            for d,s,val in zip(ds[sel],h.index.get_level_values("symbol")[sel],h.loc[sel,"open"]):
                if np.isfinite(val) and val>0:
                    quotes.append([str(d),original._sid(s),float(val)])
        if not quotes:
            raise ValueError("No valid opening prices in batch "+str(i))
        _put(store,pid,name,dict(pool_sha256=m["pool_sha256"],ids_sha256=_hash(_dump(parts[i])),quotes=quotes))
    return len(parts)


def _benchmark(qb,first,terminal):
    spy=qb.add_equity("SPY",Resolution.DAILY).symbol
    h=qb.history(spy,datetime.fromisoformat(first),(pd.Timestamp(terminal)+pd.Timedelta(days=2)).to_pydatetime(),
                 Resolution.DAILY,fill_forward=False,data_normalization_mode=DataNormalizationMode.ADJUSTED)
    ds=original._session_dates(h.index.get_level_values("time")).strftime("%Y-%m-%d")
    frame=pd.DataFrame({"open":h.open.to_numpy(),"close":h.close.to_numpy()},index=ds)
    if not frame.index.is_unique or first not in frame.index or terminal not in frame.index:
        raise ValueError("SPY open missing at either end of holdout")
    p0=float(frame.loc[first,"open"])
    p1=float(frame.loc[terminal,"open"])
    nav=np.r_[p0,frame.loc[(frame.index>=first)&(frame.index<terminal),"close"],p1].astype(float)
    return {"ticker":"SPY","entry":first,"exit":terminal,"entry_adjusted_open":p0,"exit_adjusted_open":p1,
            "gross_total_return":p1/p0-1.,"max_drawdown":float((1-nav/np.maximum.accumulate(nav)).max()),
            "nav_rule":"Entry open, daily adjusted closes up to the session before exit, exit adjusted open. No fees."},frame


def label_diagnostics(qb,pid,batch_size=50):
    """Report actual observable adjusted open-to-open monthly labels after schedules are frozen."""
    store=qb.object_store
    m,schedules,scored=_frozen(qb,pid)
    n=prepare_labels(qb,pid,batch_size=batch_size)
    quotes={}
    for i in range(n):
        data=_j(store,pid,f"cache/label-quotes-{batch_size}-{i}.json")
        for date,sid,px in data["quotes"]:
            qk=(date,sid)
            if qk in quotes:
                raise ValueError("Duplicate adjusted open with same date and SID")
            quotes[qk]=px
    benchmark,spy=_benchmark(qb,m["first_formation"],m["terminal_exit"])
    rows=[]
    for row in scored:
        date,ex=row["date"],row["exit"]
        ids=np.array(row["symbols"])
        a=np.array([quotes.get((date,s),np.nan) for s in ids])
        b=np.array([quotes.get((ex,s),np.nan) for s in ids])
        y=b/a-1
        valid=np.isfinite(y)
        def known_mean(v):
            return float(v[np.isfinite(v)].mean()) if np.isfinite(v).any() else None
        d=dict(date=date,exit=ex,eligible=len(y),missing_entry=int((~np.isfinite(a)).sum()),missing_exit=int((~np.isfinite(b)).sum()),
               missing_label=int((~valid).sum()),mean_pool_when_known=known_mean(y),spy_open_return=float(spy.loc[ex,"open"]/spy.loc[date,"open"]-1))
        for mode in MODES:
            s=np.array(row[mode]); idset=set(schedules[mode][date]); sel=np.array([i in idset for i in ids]); picks=y[sel]
            ic=None
            if valid.sum()>2 and np.ptp(s[valid]) and np.ptp(y[valid]):
                ic=float(pd.Series(s[valid]).rank().corr(pd.Series(y[valid]).rank()))
            d[mode]=dict(selected=len(picks),unknown=int((~np.isfinite(picks)).sum()),rank_ic=ic,
                         gross_top10_when_known=known_mean(picks),gross_top98_missing_zero=float(np.where(np.isfinite(picks),picks,0.).mean()*.98))
        rows.append(d)
    out=dict(source="Adjusted daily opens, independent evaluation after selection; reported research returns exclude costs",
             portfolio_digest={v:m["schedules"][v]["sha256"] for v in MODES},terminal_exit=m["terminal_exit"],
             pool_sha256=m["pool_sha256"],columns_are_decimal_fractions=True,benchmark=benchmark,months=rows)
    _put(store,pid,"labels.json",out)
    return out
