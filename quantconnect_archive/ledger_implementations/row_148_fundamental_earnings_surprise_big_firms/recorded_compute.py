# Archived reference snippet; not a standalone algorithm.
import gc
import time
from System import GC

def compute():
    # EarnSupBig, Hou (2007), OpenAP #8: the mean earnings surprise of the big firms (top 30% by market value) in a stock's Fama-French
    # 48 industry, for the other firms of that industry, as OpenAP's EarnSupBig.py: surprise = (eps - eps 12 months back - its mean
    # over lags 3, 6, ..., 24) over the standard deviation of that surprise over lags 3, 6, ..., 24. Quarterly EPS from Morningstar's
    # earning_reports.basic_eps (OpenAP: Compustat epspxq); Morningstar restates EPS for later splits, the same within a stock, so the
    # scaled surprise is unchanged. Size ranks and industry means over that month's SPY constituents (OpenAP: all CRSP stocks); FF48 from
    # Morningstar's snapshot SIC (OpenAP: CRSP SIC). Quarterly snapshots from 2003-06 for the 60 months of lags.
    # Common construction (batches 9-10): SPY's constituents from the ETF-constituents listing (stamps kept; members from the listing, as
    # some rows lack weights); Morningstar month-end snapshots, each fiscal year or quarter used as first seen and only from then;
    # annual figures as OpenAP's m_aCompustat (from six months after the fiscal year's end month, for 12 months, the latest winning; an
    # item counts only when its statement's period end is the filing's; OpenAP's zero-fills; years without at or ni dropped), quarterly
    # as m_QCompustat (from the later of three months after the quarter's end month and first seen, for three months); market cap (0 as
    # missing), raw price, SIC. Formation per SignalDoc.csv's portfolio period and start month (Ringo, Nov 10): ranked at the close of
    # each formation month's last session among its constituents with a value, held until the next formation for stocks that stay.
    started = time.time()
    end = pd.Timestamp(research.end)
    listing = qb.universe_history(qb.add_universe(qb.universe.etf(research.spy)), research.start, research.end, flatten=True)
    membership = listing.assign(listed=True)["listed"].unstack("symbol", fill_value=False)
    membership = membership[~membership.index.duplicated(keep="last")].sort_index()
    del listing
    wanted = set(membership.columns)
    first = pd.Timestamp(2003, 6, 1)
    spy = qb.history(research.spy, first - timedelta(days=40), research.end, Resolution.DAILY, fill_forward=False)
    sessions = pd.DatetimeIndex(sorted(set((pd.DatetimeIndex(spy.index.get_level_values("time")) - pd.Timedelta(nanoseconds=1)).normalize())))
    months = np.asarray(sessions.year * 12 + sessions.month)
    is_month_end = np.r_[months[1:] != months[:-1], False] & (sessions >= first)
    panel_months, stamps = months[is_month_end], sessions[is_month_end] + pd.Timedelta(days=1)
    fields = {
        "q_end": "financial_statements.period_ending_date.three_months",
        "q_er_end": "earning_reports.period_ending_date.three_months",
        "q_epspx": "earning_reports.basic_eps.three_months",
        "mcap": "market_cap",
        "sic": "asset_classification.sic",
    }
    universe = qb.add_universe(lambda fundamentals: [f.symbol for f in fundamentals if f.symbol in wanted])
    def read(item, path):
        for part in path.split("."):
            item = getattr(item, part)
        return item
    rows = []
    for month, stamp in zip(panel_months, stamps):
        snapshot = qb.universe_history(universe, (stamp - timedelta(days=6)).to_pydatetime(), min(stamp + timedelta(days=1), end).to_pydatetime())
        latest_time, latest = None, None
        for (_, snapshot_time), fundamentals in snapshot.items():
            snapshot_time = pd.Timestamp(snapshot_time)
            if snapshot_time <= stamp and (latest_time is None or snapshot_time > latest_time):
                latest_time, latest = snapshot_time, fundamentals
        if latest is not None:
            rows += [[month, f.symbol] + [read(f, path) for path in fields.values()] for f in latest if f.symbol in wanted]
        del snapshot
    gc.collect()
    GC.Collect()
    records = pd.DataFrame(rows, columns=["month", "symbol"] + list(fields))
    for column in fields:
        if column.endswith("_end"):
            records[column] = pd.to_datetime(records[column].map(lambda d: d if getattr(d, "year", 0) >= 1900 else None), errors="coerce")
        elif column != "exchange":
            records[column] = pd.to_numeric(records[column], errors="coerce")
    symbols = pd.Index(records["symbol"].unique())
    def panel(frame, column):
        return frame[column].unstack("symbol").reindex(index=panel_months, columns=symbols)
    print(f"{len(panel_months)} month-end snapshots, {len(rows)} rows, in {time.time() - started:.0f} s")
    # Quarterly accounts (m_QCompustat)
    quarters = records[records["q_end"].notna()].sort_values("month").drop_duplicates(["symbol", "q_end"], keep="first").copy()
    for item, end_column in {'q_epspx': 'q_er_end'}.items():
        quarters[item] = quarters[item].where(quarters[end_column] == quarters["q_end"])
    end_month = np.asarray(quarters["q_end"].dt.year * 12 + quarters["q_end"].dt.month)
    quarters["available"] = np.maximum(end_month + 3, np.asarray(quarters["month"]))
    quarters = quarters[np.asarray(quarters["month"]) - end_month <= 6]
    quarters = quarters.sort_values("q_end").drop_duplicates(["symbol", "available"], keep="last")
    q_use = quarters.loc[quarters.index.repeat(3)].copy()
    q_use["use_month"] = np.repeat(np.asarray(quarters["available"]), 3) + np.tile(np.arange(3), len(quarters))
    q_use = q_use.sort_values("q_end").drop_duplicates(["symbol", "use_month"], keep="last").set_index(["use_month", "symbol"])
    Q = {item: panel(q_use, "q_" + item[:-1]) for item in ['epspxq']}
    print(f"{len(quarters)} quarters")
    latest = records.drop_duplicates(["month", "symbol"], keep="last").set_index(["month", "symbol"])
    S = {item: panel(latest, item) for item in ['mcap', 'sic']}
    S["mcap"] = S["mcap"].where(S["mcap"] > 0)
    # The signal on the monthly panel (OpenAP's code)
    FF48 = [(100,299,1),(700,799,1),(800,899,17),(910,919,1),(920,999,6),(1000,1039,28),(1040,1049,27),(1050,1119,28),(1200,1299,29),(1300,1300,30),(1310,1339,30),(1370,1382,30),(1389,1389,30),(1400,1499,28),(1500,1511,18),(1520,1549,18),(1600,1799,18),(2000,2046,2),(2047,2047,9),(2048,2048,1),(2050,2063,2),(2064,2068,3),(2070,2079,2),(2080,2080,4),(2082,2085,4),(2086,2087,3),(2090,2092,2),(2095,2095,2),(2096,2097,3),(2098,2099,2),(2100,2199,5),(2200,2284,16),(2290,2295,16),(2296,2296,23),(2297,2299,16),(2300,2390,10),(2391,2392,9),(2393,2395,16),(2396,2396,23),(2397,2399,16),(2400,2439,17),(2440,2449,39),(2450,2459,17),(2490,2499,17),(2510,2519,9),(2520,2549,38),(2590,2599,9),(2600,2639,38),(2640,2659,39),(2660,2661,17),(2670,2699,38),(2700,2749,8),(2750,2759,34),(2760,2761,38),(2770,2771,8),(2780,2799,8),(2800,2829,14),(2830,2831,13),(2833,2836,13),(2840,2844,9),(2850,2879,14),(2890,2899,14),(2900,2912,30),(2950,2952,17),(2990,2999,30),(3010,3011,23),(3020,3021,10),(3031,3031,15),(3041,3041,15),(3050,3053,15),(3060,3099,15),(3100,3111,10),(3130,3131,10),(3140,3151,10),(3160,3161,9),(3170,3172,9),(3190,3199,9),(3200,3200,17),(3210,3211,17),(3220,3221,39),(3229,3231,9),(3240,3241,17),(3250,3259,17),(3260,3260,9),(3261,3261,17),(3262,3263,9),(3264,3264,17),(3269,3269,9),(3270,3275,17),(3280,3281,17),(3290,3293,17),(3295,3299,17),(3300,3300,19),(3310,3317,19),(3320,3325,19),(3330,3341,19),(3350,3357,19),(3360,3379,19),(3390,3399,19),(3400,3400,20),(3410,3412,39),(3420,3433,17),(3440,3442,17),(3443,3444,20),(3446,3446,17),(3448,3452,17),(3460,3479,20),(3480,3489,26),(3490,3499,17),(3510,3536,21),(3537,3537,23),(3538,3538,21),(3540,3569,21),(3570,3579,35),(3580,3582,21),(3585,3586,21),(3589,3599,21),(3600,3600,22),(3610,3613,22),(3620,3621,22),(3622,3622,36),(3623,3629,22),(3630,3639,9),(3640,3646,22),(3647,3647,23),(3648,3649,22),(3650,3652,6),(3660,3660,22),(3661,3666,36),(3669,3679,36),(3680,3689,35),(3690,3692,22),(3693,3693,12),(3694,3694,23),(3695,3695,35),(3699,3699,22),(3700,3700,23),(3710,3711,23),(3713,3716,23),(3720,3721,24),(3723,3725,24),(3728,3729,24),(3730,3731,25),(3732,3732,6),(3740,3743,25),(3750,3751,9),(3760,3769,26),(3790,3792,23),(3795,3795,26),(3799,3799,23),(3800,3800,9),(3810,3810,36),(3811,3811,37),(3812,3812,36),(3820,3827,37),(3829,3839,37),(3840,3851,12),(3860,3861,9),(3870,3873,9),(3910,3911,9),(3914,3915,9),(3930,3931,6),(3940,3949,6),(3950,3955,38),(3960,3962,9),(3963,3965,10),(3991,3991,9),(3993,3993,34),(3995,3995,9),(3996,3996,17),(4000,4013,40),(4040,4049,40),(4100,4100,40),(4110,4121,40),(4130,4131,40),(4140,4142,40),(4150,4151,40),(4170,4173,40),(4190,4200,40),(4210,4219,40),(4220,4229,34),(4230,4231,40),(4240,4249,40),(4400,4700,40),(4710,4712,40),(4720,4749,40),(4780,4780,40),(4782,4785,40),(4789,4789,40),(4800,4800,32),(4810,4813,32),(4820,4822,32),(4830,4841,32),(4880,4892,32),(4899,4899,32),(4900,4900,31),(4910,4911,31),(4920,4925,31),(4930,4932,31),(4939,4942,31),(4950,4961,48),(4970,4971,48),(4990,4991,48),(5000,5000,41),(5010,5015,41),(5020,5023,41),(5030,5060,41),(5063,5065,41),(5070,5078,41),(5080,5088,41),(5090,5094,41),(5099,5100,41),(5110,5113,41),(5120,5122,41),(5130,5172,41),(5180,5182,41),(5190,5199,41),(5200,5200,42),(5210,5231,42),(5250,5251,42),(5260,5261,42),(5270,5271,42),(5300,5300,42),(5310,5311,42),(5320,5320,42),(5330,5331,42),(5334,5334,42),(5340,5349,42),(5390,5400,42),(5410,5412,42),(5420,5469,42),(5490,5500,42),(5510,5579,42),(5590,5700,42),(5710,5722,42),(5730,5736,42),(5750,5799,42),(5800,5829,43),(5890,5899,43),(5900,5900,42),(5910,5912,42),(5920,5932,42),(5940,5990,42),(5992,5995,42),(5999,5999,42),(6000,6000,44),(6010,6036,44),(6040,6062,44),(6080,6082,44),(6090,6100,44),(6110,6113,44),(6120,6179,44),(6190,6199,44),(6200,6299,47),(6300,6300,45),(6310,6331,45),(6350,6351,45),(6360,6361,45),(6370,6379,45),(6390,6411,45),(6500,6500,46),(6510,6510,46),(6512,6515,46),(6517,6532,46),(6540,6541,46),(6550,6553,46),(6590,6599,46),(6610,6611,46),(6700,6700,47),(6710,6726,47),(6730,6733,47),(6740,6779,47),(6790,6795,47),(6798,6799,47),(7000,7000,43),(7010,7019,43),(7020,7021,33),(7030,7033,33),(7040,7049,43),(7200,7200,33),(7210,7212,33),(7213,7213,43),(7214,7217,33),(7218,7218,34),(7219,7221,33),(7230,7231,33),(7240,7241,33),(7250,7251,33),(7260,7299,33),(7300,7300,34),(7310,7342,34),(7349,7353,34),(7359,7372,34),(7373,7373,35),(7374,7385,34),(7389,7394,34),(7395,7395,33),(7396,7397,34),(7399,7399,34),(7500,7500,33),(7510,7515,33),(7519,7519,34),(7520,7549,33),(7600,7600,33),(7620,7620,33),(7622,7623,33),(7629,7631,33),(7640,7641,33),(7690,7699,33),(7800,7833,7),(7840,7841,7),(7900,7900,7),(7910,7911,7),(7920,7933,7),(7940,7949,7),(7980,7980,7),(7990,7999,7),(8000,8099,11),(8100,8499,33),(8600,8699,33),(8700,8700,34),(8710,8713,34),(8720,8721,34),(8730,8734,34),(8740,8748,34),(8800,8899,33),(8900,8911,34),(8920,8999,34)]  # (first SIC, last SIC, industry): Fama-French 48 industries from OpenAP's utils/sicff.py
    def ff_industry(sic, table):
        codes = np.full(sic.shape, np.nan)
        values = sic.to_numpy(dtype=float)
        for low, high, code in table:
            codes[(values >= low) & (values <= high)] = code
        return pd.DataFrame(codes, index=sic.index, columns=sic.columns)
    current = pd.DataFrame(membership.reindex(stamps, method="ffill").reindex(columns=symbols).astype(float).fillna(0).to_numpy() > 0, index=panel_months, columns=symbols)  # that month's constituents
    eps = Q["epspxq"]
    growth = eps - eps.shift(12)
    lags = np.stack([growth.shift(n).to_numpy() for n in range(3, 25, 3)])
    with np.errstate(all="ignore"):
        drift = np.where(np.isfinite(lags).any(axis=0), np.nanmean(np.where(np.isfinite(lags), lags, np.nan), axis=0), np.nan)
    surprise = growth - drift
    lags = np.stack([surprise.shift(n).to_numpy() for n in range(3, 25, 3)])
    count = np.isfinite(lags).sum(axis=0)
    with np.errstate(all="ignore"):
        spread = np.where(count >= 2, np.nanstd(np.where(np.isfinite(lags), lags, np.nan), axis=0, ddof=1), np.nan)
    scaled = surprise / pd.DataFrame(np.where(np.abs(spread) < 1e-8, np.nan, spread), index=surprise.index, columns=surprise.columns)
    industry = ff_industry(S["sic"], FF48)
    stacked = pd.DataFrame({"mcap": S["mcap"].where(current).stack()})
    stacked["industry"] = industry.stack().reindex(stacked.index)
    stacked = stacked.dropna(subset=["industry"])
    stacked["surprise"] = scaled.stack().reindex(stacked.index)
    month_level = stacked.index.get_level_values(0)
    stacked["rank"] = stacked.groupby([month_level, "industry"])["mcap"].rank(pct=True)
    big = stacked[stacked["rank"] >= 0.7]
    industry_mean = big.groupby([big.index.get_level_values(0), "industry"])["surprise"].mean()
    stacked["value"] = industry_mean.reindex(pd.MultiIndex.from_arrays([month_level, stacked["industry"]])).to_numpy()
    stacked.loc[stacked["rank"] >= 0.7, "value"] = np.nan
    signal = stacked["value"].unstack().reindex(index=panel_months, columns=symbols)
    signal = signal.replace([np.inf, -np.inf], np.nan)
    # Formation: SignalDoc portfolio period 1 month, start month 12; sign +1
    month_of_year = (panel_months - 1) % 12 + 1
    formed = (1 * signal)[np.isin(month_of_year, sorted({(12 - 1 + k * 1) % 12 + 1 for k in range(13)}))]
    formed.index = stamps[np.isin(month_of_year, sorted({(12 - 1 + k * 1) % 12 + 1 for k in range(13)}))]
    members = membership.reindex(formed.index, method="ffill").reindex(columns=formed.columns).astype(float).fillna(0) > 0
    formed = formed.where(members)
    counts = formed.notna().sum(axis=1)
    ranked = formed.rank(axis=1, pct=True) - 0.5
    values = ranked.reindex(membership.index, method="ffill").reindex(columns=membership.columns).where(membership)
    print(f"{int((counts > 0).sum())} formations with values, from {counts[counts > 0].index[0]:%Y-%m-%d}; constituents with a value per formation: median {counts[counts > 0].median():.0f}, min {counts[counts > 0].min()}; total time {time.time() - started:.0f} s")
    return values
