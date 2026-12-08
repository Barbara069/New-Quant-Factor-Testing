"""Build five schedules from the same as-of full 28-factor, annually fitted Ridge scores."""
from datetime import datetime
import hashlib
import json

import numpy as np
from AlgorithmImports import Resolution
import ml_research as base


DAILY=40313914
MONTHLY=40312832
HOLDOUT=40479191
FIRST="2020-01-02"
EXIT="2026-09-01"
PREV_FIRST="2019-12-31"
DAILY_SHA="f402dc56aa7cda11a36892bfbc7dba129274095439863fe6abd00ef64a82da64"
ORIGINAL_MONTH_SHA="2b46e92f8befbee304f4e92876d2cc42382baa2e4c99b3f85e598dd3cb0a19ed"
EXT_MONTH_SHA="2ffeacd648c7ae748d4e7442833a0ac5d953eaa0254cd948bad4698a540f2313"
LAST56={"monthly_top5":"28cd1a09764e093ad1a6efb39911730b848ab2ee22fac793da690e00bef50e72",
        "monthly_top10":"22ddf15846111db7512988cf931615d15ef737a918c62c8ac041c6f0f8c24afb"}
VARIANTS=("monthly_top5","monthly_top10","semimonthly_top5","ten_sessions_top5","bimonthly_top5")


def key(pid,name):
    return f"columbia-factors/{int(pid)}/sp500-cadence-20261206/{name}"


def dkey(name):
    return f"columbia-factors/{DAILY}/sp500-daily-ridge-v1/{name}"


def hkey(name):
    return f"columbia-factors/{HOLDOUT}/intangible-holdout-20261204/{name}"


def check(test,msg):
    if not test:raise ValueError(msg)


def packed(obj):
    return json.dumps(obj,separators=(",",":"),allow_nan=False)


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def digest(obj):
    return sha(packed(obj))


def put(st,path,obj):
    raw=packed(obj)
    if not st.save(path,raw) or st.read(path)!=raw:raise IOError("Object Store save/readback failure "+path)
    return sha(raw)


def read(st,path):
    return json.loads(st.read(path))


def _verified(st,path,expected):
    raw=st.read(path)
    check(sha(raw)==expected,"Published source checksum mismatch: "+path)
    return json.loads(raw)


def _cadences(days):
    check(days==sorted(set(days)) and days[0]==FIRST and days[-1]=="2026-08-31","Unexpected calendar endpoints/order")
    groups={}
    for d in days:groups.setdefault(d[:7],[]).append(d)
    check(list(groups)==[f"{2020+i//12}-{i%12+1:02d}" for i in range(80)],"Incomplete 80-month calendar")
    monthly=[values[0] for values in groups.values()]
    half=[d for values in groups.values() for d in (values[0],next(v for v in values if int(v[8:])>=15))]
    bimonth=[d for d in monthly if int(d[5:7])%2==1]
    return {"monthly_top5":monthly,"monthly_top10":list(monthly),"semimonthly_top5":half,
            "ten_sessions_top5":days[::10],"bimonthly_top5":bimonth}


def calendar(qb,pid):
    """Encountered 2020–25 sessions from the frozen daily source, checked against the market calendar;
    2026 sessions from dated SPY daily bars, independently checked against the same exchange."""
    st=qb.object_store
    path=key(pid,"calendar.json")
    if st.contains_key(path):
        result=read(st,path)
        check(result["dates_by_variant"]==_cadences(result["sessions"]) and result["source_daily_sha256"]==DAILY_SHA,
              "Invalid cached calendar")
        return result
    historic=_verified(st,dkey("schedule.json"),DAILY_SHA)
    old=[r["date"] for r in historic]
    check(len(old)==1508 and old[0]==FIRST and old[-1]=="2025-12-31","Wrong frozen daily evaluation scope")
    spy=qb.add_equity("SPY",Resolution.DAILY).symbol
    bars=qb.history(spy,datetime(2025,12,15),datetime(2026,9,4),Resolution.DAILY,fill_forward=False)
    check(not bars.empty,"No SPY dates for the extension")
    dates=base._session_dates(bars.index.get_level_values("time")).unique().sort_values().strftime("%Y-%m-%d").tolist()
    check(EXIT in dates and old[-1] in dates,"Missing SPY exit or transition calendar")
    days=old+[d for d in dates if "2026-01-01"<=d<EXIT]
    hrs=qb.securities[spy].exchange.hours
    import pandas as pd
    official=[d.strftime("%Y-%m-%d") for d in pd.date_range(PREV_FIRST,EXIT) if hrs.is_date_open(d.to_pydatetime())]
    check(official==[PREV_FIRST]+days+[EXIT],"Historical observed sessions and current QC exchange calendar disagree")
    byvar=_cadences(days)
    needed=sorted({d for v in byvar.values() for d in v if d>="2026-01-01"})
    result=dict(first=FIRST,last=days[-1],terminal_exit=EXIT,previous_first_session=PREV_FIRST,sessions=days,
                dates_by_variant=byvar,needed_2026=needed,source_daily_sha256=DAILY_SHA,
                session_hash=digest(days),source="Frozen daily order dates for 2020–25, observed SPY history 2026, QC exchange schedule check")
    put(st,path,result)
    return result


def prepare_features(qb,pid,start=0,stop=28):
    """Resumable 2026 input preparation. All variants share one union of dates."""
    import cadence_2026
    return cadence_2026.prepare_features(qb,pid,calendar(qb,pid)["needed_2026"],start,stop)


def legacy_counts(qb,pid):
    """Recover every date's exact N from frozen ranks and point-in-time membership."""
    st=qb.object_store
    path=key(pid,"legacy-eligible.json")
    if st.contains_key(path):
        c=read(st,path)
        check(c["source_daily_sha256"]==DAILY_SHA and len(c["by_date"])==1508 and sum(c["by_date"].values())==647683,
              "Invalid cached eligible counts")
        return c
    pool=base._arrays(st,dkey("cache/membership.npz"))
    days=pool["day"].tolist()
    member=pool["member"].astype(bool,copy=False)
    core=member.copy();n=np.zeros(member.shape,np.uint8)
    reference=read(st,base._key(MONTHLY,"panel_summary.json"))["feature_source_sha256"]
    for i,f in enumerate(base.FEATURES):
        a=base._arrays(st,dkey(f"cache/ranks/{f}.npz"))
        check(str(a["sha256"].item())==reference[f] and a["rank"].shape==member.shape,"Changed daily rank source "+f)
        valid=np.isfinite(a["rank"])
        n+=valid
        if i<len(base.CORE):core&=valid
    N=(core&(n>=20)).sum(axis=1).tolist()
    actual=_verified(st,dkey("schedule.json"),DAILY_SHA)
    check(len(days)==len(actual)==1508 and sum(N)==647683 and
          all(d==r["date"] and len(r["symbols"])==(e+9)//10 for d,e,r in zip(days,N,actual)),
          "Daily top-decile count differs from the original eligibility rules")
    summary=read(st,dkey("summary.json"))
    bydate=dict(zip(days,N))
    for fold in summary["folds"]:
        v=[k for d,k in bydate.items() if d[:4]==str(fold["year"])]
        check(len(v)==fold["formations"] and sum(v)==fold["eligible_stock_days"] and
              min(v)==fold["eligibles_min"] and max(v)==fold["eligibles_max"],"Published year-level eligible counts differ")
    result=dict(source_daily_sha256=DAILY_SHA,by_date=bydate,eligible_stock_days=sum(N),dates=len(days),
                rule="Known SPY membership, all 13 core finite plus at least 20 finite of 28")
    put(st,path,result)
    return result


def _assemble(c,old,counts,oldmonth,new,newmonth,check_reference_suffix=True):
    """Pure schedule assembly, with every monthly anchor verified against frozen source order."""
    sessions=c["sessions"]
    byvar=c["dates_by_variant"]
    check(byvar==_cadences(sessions),"Variant calendar has been modified")
    olddates=[d for d in sessions if d<"2026"]
    check([r["date"] for r in old]==olddates and set(counts)==set(olddates),"Old daily dates differ")
    ranks={v["date"]:v["symbols"] for v in old}
    anchors={r["date"]:r["symbols"] for r in oldmonth+newmonth}
    check(len(anchors)==80 and sorted(anchors)==byvar["monthly_top10"],"Missing monthly anchor")
    check(set(new)==set(c["needed_2026"]),"Missing 2026 union forecasts")
    ranks.update({d:r["symbols"] for d,r in new.items()})
    N=dict(counts);N.update({d:q["eligible"] for d,q in new.items()})
    prev=dict(zip(sessions,[c["previous_first_session"]]+sessions[:-1]))
    for d in new:
        check(new[d]["lag"]==prev[d],"Incorrect feature session for "+d)
    source={}
    for d in sorted({day for v in byvar.values() for day in v}):
        ids=ranks[d];n=N[d];k=(n+9)//10
        check(type(n) is int and n>0 and k==len(ids)==len(set(ids)) and all(isinstance(x,str) and x for x in ids),
              "Invalid ordered top-decile on "+d)
        check((n+19)//20==(k+1)//2,"Nested ceiling identity failed")
        if d in anchors:
            check(ids==anchors[d],"Monthly and daily ranked lists differ on "+d)
        source[d]=dict(date=d,lag=prev[d],eligible=n,top_10_count=k,top_5_count=(n+19)//20,
                       top_10_ordered_sha256=digest(ids),top_5_ordered_sha256=digest(ids[:(n+19)//20]),
                       monthly_anchor=d in anchors,input="published_daily" if d<"2026" else "rescored_2026")
        if d in new:
            source[d]["eligible_sha256"]=new[d]["eligible_sha256"]
            source[d]["membership_stamp"]=new[d]["membership_stamp"]
    schedules={v:[] for v in VARIANTS}
    for v,dates in byvar.items():
        for d in dates:
            k=source[d]["top_10_count"] if v=="monthly_top10" else source[d]["top_5_count"]
            schedules[v].append({"date":d,"symbols":ranks[d][:k]})
    if check_reference_suffix:
        for v,expected in LAST56.items():
            suffix=[r for r in schedules[v] if r["date"]>="2022"]
            check(len(suffix)==56 and digest(suffix)==expected,"Prior 2022–Aug26 reference is not identical: "+v)
    return schedules,source


def run(qb,pid):
    """Publish the four 5%-breadth schedules and the monthly 10% control. No portfolio is run here."""
    import cadence_2026
    check(int(pid) not in (DAILY,MONTHLY,HOLDOUT),"Use a separate project")
    st=qb.object_store
    c=calendar(qb,pid)
    N=legacy_counts(qb,pid)["by_date"]
    hist=_verified(st,dkey("schedule.json"),DAILY_SHA)
    om=_verified(st,base._key(MONTHLY,"all28_ridge.json"),ORIGINAL_MONTH_SHA)
    nm=_verified(st,hkey("full.json"),EXT_MONTH_SHA)
    forecast=cadence_2026.score(qb,pid,c["needed_2026"])
    schedules,source=_assemble(c,hist,N,om,forecast,nm)
    source_path=key(pid,"source_dates.json")
    manifest=dict(
        schema=1,output_project=int(pid),daily_source_project=DAILY,monthly_source_project=MONTHLY,holdout_source_project=HOLDOUT,
        source_daily_sha256=DAILY_SHA,original_monthly_sha256=ORIGINAL_MONTH_SHA,extension_monthly_sha256=EXT_MONTH_SHA,
        period={"first_formation":FIRST,"last_scorable_session":c["last"],"terminal_exit":EXIT,"calendar_months":80},
        calendar_key=key(pid,"calendar.json"),calendar_sha256=digest(c),session_count=len(c["sessions"]),
        legacy_eligible_key=key(pid,"legacy-eligible.json"),source_dates_key=source_path,source_dates_sha256=put(st,source_path,source),
        old_daily_sessions=1508,old_eligible_stock_days=sum(N.values()),original_monthly_anchors_exact=72,
        extension_monthly_anchors_exact=8,extension_scored_sessions=len(forecast),
        unique_decision_dates=len(source),source_2026_input_dates=c["needed_2026"],
        settings=dict(model="Original annually expanding full Ridge",alpha=10,features=28,missing_indicators=15,
                      target_horizon="one month",stock_pool="dated SPY membership, all 13 core and >=20/28 finite",
                      execution="09:15 NY decision, opening auction, 98% equal long target",
                      ranking="Descending prior-session prediction; ascending stable security ID on ties",
                      semimonthly="First monthly session and first session with calendar day >=15",
                      ten_sessions="Zero-based US trading day index 0,10,20,... from 2020-01-02 without resetting",
                      bimonthly="First trading session in January, March, May, July, September, November",
                      holding="Hold until next scheduled rebalance or final open; no standalone price stops"),
        schedules={})
    for variant,rows in schedules.items():
        ds=[r["date"] for r in rows]
        n=[len(r["symbols"]) for r in rows]
        path=key(pid,variant+".json")
        manifest["schedules"][variant]=dict(key=path,sha256=put(st,path,rows),variant=variant,
            formations=len(rows),months=80,months_with_formation=len(set(d[:7] for d in ds)),
            first_formation=ds[0],last_formation=ds[-1],terminal_exit=EXIT,date_sha256=digest(ds),
            selected_stock_sessions=sum(n),min_picks=min(n),max_picks=max(n),
            verified_2022_to_2026_monthly_schedule_sha256=LAST56.get(variant))
    put(st,key(pid,"manifest.json"),manifest)
    return manifest
