# Archived reference snippet; not a standalone algorithm.
import gc
import time
from System import GC

def compute():
    # OrgCap, Eisfeldt and Papanikolaou (2013), OpenAP #105: organizational capital over total assets, as OpenAP's
    # ZZ1_OrgCap_OrgCapNoAdj.py: December fiscal-year ends only; xsga (0 if missing) deflated; OrgCap = 4 x xsga over a stock's first 12
    # monthly rows, then 0.85 x its value 12 rows earlier + xsga; over at; winsorized at 1/99 each month; standardized within Fama-French
    # 17 industries each month; SIC 6xxx and 9999 dropped. xsga = Morningstar SG&A + R&D (Compustat's xsga includes R&D). The deflator is
    # BLS CPI-U all items, the latest release by each month's last close (OpenAP: the GNP deflator, not in QC); CPI data start in 2000-02,
    # so the recursion starts at a stock's first December-year-end record seen from 2000-03 (OpenAP: from its first Compustat year).
    # Winsorizing and industry standardizing over that month's SPY constituents (OpenAP: all CRSP-Compustat stocks); SIC and FF17 from
    # Morningstar's snapshot SIC (OpenAP: CRSP SIC).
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
    first = pd.Timestamp(2000, 3, 1)
    spy = qb.history(research.spy, first - timedelta(days=40), research.end, Resolution.DAILY, fill_forward=False)
    sessions = pd.DatetimeIndex(sorted(set((pd.DatetimeIndex(spy.index.get_level_values("time")) - pd.Timedelta(nanoseconds=1)).normalize())))
    months = np.asarray(sessions.year * 12 + sessions.month)
    is_month_end = np.r_[months[1:] != months[:-1], False] & (sessions >= first)
    panel_months, stamps = months[is_month_end], sessions[is_month_end] + pd.Timedelta(days=1)
    fields = {
        "fy_end": "financial_statements.period_ending_date.twelve_months",
        "is_end": "financial_statements.income_statement.period_ending_date.twelve_months",
        "bs_end": "financial_statements.balance_sheet.period_ending_date.twelve_months",
        "sga": "financial_statements.income_statement.selling_general_and_administration.twelve_months",
        "xrd": "financial_statements.income_statement.research_and_development.twelve_months",
        "at": "financial_statements.balance_sheet.total_assets.twelve_months",
        "ni": "financial_statements.income_statement.net_income.twelve_months",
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
    # Annual accounts (m_aCompustat)
    years = records[records["fy_end"].notna()].sort_values("month").drop_duplicates(["symbol", "fy_end"], keep="first").copy()
    for item, end_column in {'sga': 'is_end', 'xrd': 'is_end', 'at': 'bs_end', 'ni': 'is_end'}.items():
        years[item] = years[item].where(years[end_column] == years["fy_end"])
    for item in ['sga', 'xrd']:  # Morningstar stores these outflows and expenses negative
        years[item] = years[item].abs()
    years["xsga"] = years["sga"] + years["xrd"].fillna(0)
    years = years[years["at"].notna() & years["ni"].notna()]
    available = np.asarray(years["fy_end"].dt.year * 12 + years["fy_end"].dt.month + 6)
    in_use = years.loc[years.index.repeat(12)].copy()
    in_use["use_month"] = np.repeat(available, 12) + np.tile(np.arange(12), len(years))
    in_use = in_use[in_use["use_month"] >= in_use["month"]]
    in_use = in_use.sort_values("fy_end").drop_duplicates(["symbol", "use_month"], keep="last").set_index(["use_month", "symbol"])
    A = {item: panel(in_use, item) for item in ['xsga', 'at', 'fy_end']}
    print(f"{len(years)} fiscal years")
    latest = records.drop_duplicates(["month", "symbol"], keep="last").set_index(["month", "symbol"])
    S = {item: panel(latest, item) for item in ['sic']}
    # The signal on the monthly panel (OpenAP's code)
    FF17 = [(100,299,1),(700,799,1),(800,899,8),(900,999,1),(1000,1049,2),(1060,1069,2),(1080,1099,2),(1200,1299,2),(1300,1300,3),(1310,1329,3),(1380,1382,3),(1389,1389,3),(1400,1499,2),(1500,1511,8),(1520,1549,8),(1600,1799,8),(2000,2048,1),(2050,2068,1),(2070,2080,1),(2082,2087,1),(2090,2092,1),(2095,2099,1),(2100,2199,7),(2200,2284,4),(2290,2399,4),(2400,2459,8),(2490,2499,8),(2510,2519,5),(2520,2549,17),(2590,2599,5),(2600,2659,17),(2661,2661,17),(2670,2761,17),(2770,2771,17),(2780,2799,17),(2800,2829,6),(2830,2831,7),(2833,2834,7),(2835,2836,17),(2840,2844,7),(2850,2859,8),(2860,2879,6),(2890,2899,6),(2900,2912,3),(2950,2952,8),(2990,3000,17),(3010,3011,17),(3020,3021,4),(3041,3041,17),(3050,3053,17),(3060,3099,5),(3100,3111,4),(3130,3131,4),(3140,3151,4),(3160,3161,17),(3170,3172,17),(3190,3199,17),(3200,3200,8),(3210,3211,8),(3220,3221,17),(3229,3231,17),(3240,3241,8),(3250,3259,8),(3260,3260,17),(3261,3261,8),(3262,3263,17),(3264,3264,8),(3269,3269,17),(3270,3275,8),(3280,3281,8),(3290,3293,8),(3295,3299,17),(3300,3300,9),(3310,3317,9),(3320,3325,9),(3330,3341,9),(3350,3357,9),(3360,3369,9),(3390,3399,9),(3410,3412,10),(3420,3433,8),(3440,3442,8),(3443,3444,10),(3446,3446,8),(3448,3452,8),(3460,3499,10),(3510,3536,11),(3537,3537,17),(3540,3582,11),(3585,3586,11),(3589,3600,11),(3610,3613,11),(3620,3629,11),(3630,3639,5),(3640,3649,17),(3650,3652,5),(3660,3666,17),(3669,3669,17),(3670,3695,11),(3699,3699,11),(3710,3711,12),(3713,3713,13),(3714,3714,12),(3715,3715,13),(3716,3716,12),(3720,3721,13),(3724,3725,13),(3728,3728,13),(3730,3732,13),(3740,3743,13),(3750,3751,12),(3760,3769,13),(3790,3790,13),(3792,3792,12),(3795,3795,13),(3799,3799,13),(3810,3812,11),(3820,3827,11),(3829,3839,11),(3840,3851,17),(3860,3861,5),(3870,3873,5),(3910,3911,5),(3914,3915,5),(3930,3931,5),(3940,3949,5),(3950,3955,11),(3960,3962,5),(3963,3965,4),(3991,3991,17),(3993,3993,17),(3995,3996,17),(4000,4013,13),(4100,4100,13),(4110,4121,13),(4130,4131,13),(4140,4142,13),(4150,4151,13),(4170,4173,13),(4190,4200,13),(4210,4231,13),(4400,4700,13),(4710,4712,13),(4720,4742,13),(4780,4780,13),(4783,4783,13),(4785,4785,13),(4789,4789,13),(4810,4813,17),(4820,4822,17),(4830,4841,17),(4890,4892,17),(4899,4899,17),(4900,4900,14),(4910,4911,14),(4920,4925,14),(4930,4932,14),(4939,4942,14),(4950,4961,17),(4970,4971,17),(4991,4991,17),(5010,5015,12),(5020,5023,5),(5030,5039,8),(5040,5049,17),(5050,5052,2),(5060,5060,11),(5063,5063,11),(5064,5064,5),(5065,5065,11),(5070,5078,8),(5080,5081,11),(5082,5088,17),(5090,5093,17),(5094,5094,5),(5099,5099,5),(5100,5100,17),(5110,5113,17),(5120,5122,7),(5130,5139,4),(5140,5159,1),(5160,5169,6),(5170,5172,3),(5180,5182,1),(5191,5191,1),(5194,5194,7),(5198,5198,8),(5199,5199,17),(5210,5211,8),(5230,5231,8),(5250,5251,8),(5260,5261,15),(5270,5271,15),(5300,5300,15),(5310,5311,15),(5320,5320,15),(5330,5331,15),(5334,5334,15),(5390,5400,15),(5410,5412,15),(5420,5421,15),(5430,5431,15),(5440,5441,15),(5450,5451,15),(5460,5461,15),(5490,5499,15),(5510,5521,12),(5530,5531,12),(5540,5541,15),(5550,5551,15),(5560,5561,12),(5570,5571,12),(5590,5599,12),(5600,5700,15),(5710,5722,15),(5730,5736,15),(5750,5750,15),(5800,5813,15),(5890,5890,15),(5900,5900,15),(5910,5912,15),(5920,5921,15),(5930,5932,15),(5940,5949,15),(5960,5963,15),(5980,5990,15),(5992,5995,15),(5999,5999,15),(6010,6023,16),(6025,6026,16),(6028,6036,16),(6040,6062,16),(6080,6082,16),(6090,6100,16),(6110,6112,16),(6120,6129,16),(6140,6163,16),(6172,6172,16),(6199,6300,16),(6310,6312,16),(6320,6324,16),(6330,6331,16),(6350,6351,16),(6360,6361,16),(6370,6371,16),(6390,6411,16),(6500,6500,16),(6510,6510,16),(6512,6515,16),(6517,6519,16),(6530,6532,16),(6540,6541,16),(6550,6553,16),(6611,6611,16),(6700,6700,16),(6710,6726,16),(6730,6733,16),(6790,6790,16),(6792,6792,16),(6794,6795,16),(6798,6799,16),(7000,7000,17),(7010,7011,17),(7020,7021,17),(7030,7033,17),(7040,7041,17),(7200,7200,17),(7210,7213,17),(7215,7221,17),(7230,7231,17),(7240,7241,17),(7250,7251,17),(7260,7269,17),(7290,7291,17),(7299,7300,17),(7310,7323,17),(7330,7338,17),(7340,7342,17),(7349,7353,17),(7359,7385,17),(7389,7395,17),(7397,7397,17),(7399,7399,17),(7500,7500,17),(7510,7523,17),(7530,7549,17),(7600,7600,17),(7620,7620,17),(7622,7623,17),(7629,7631,17),(7640,7641,17),(7690,7699,17),(7800,7833,17),(7840,7841,17),(7900,7900,17),(7910,7911,17),(7920,7933,17),(7940,7949,17),(7980,7980,17),(7990,8499,17),(8600,8700,17),(8710,8713,17),(8720,8721,17),(8730,8734,17),(8740,8748,17),(8800,8911,17),(8920,8999,17)]  # (first SIC, last SIC, industry): Fama-French 17 industries from OpenAP's utils/sicff.py
    def ff_industry(sic, table):
        codes = np.full(sic.shape, np.nan)
        values = sic.to_numpy(dtype=float)
        for low, high, code in table:
            codes[(values >= low) & (values <= high)] = code
        return pd.DataFrame(codes, index=sic.index, columns=sic.columns)
    current = pd.DataFrame(membership.reindex(stamps, method="ffill").reindex(columns=symbols).astype(float).fillna(0).to_numpy() > 0, index=panel_months, columns=symbols)  # that month's constituents
    cpi = qb.history(qb.add_data(BLSEconomicSurveysCpi, "CPI").symbol, first - timedelta(days=60), research.end)["allitems"]
    cpi.index = pd.DatetimeIndex(cpi.index.get_level_values("time"))
    cpi = cpi[~cpi.index.duplicated(keep="last")].sort_index()
    deflator = pd.Series(cpi.reindex(stamps, method="ffill").to_numpy(), index=panel_months)  # each row stamped 08:30 on its release date
    fy_month = A["fy_end"].apply(lambda column: pd.to_datetime(column).dt.month)
    row = (fy_month == 12).to_numpy()  # a December fiscal-year-end record in use
    x = (A["xsga"].fillna(0).div(deflator, axis=0)).to_numpy()
    x = np.where(row, x, np.nan)
    first_row = np.where(row.any(axis=0), row.argmax(axis=0), -1)
    capital = np.full(x.shape, np.nan)
    for i in range(len(panel_months)):
        young = (first_row >= 0) & (i >= first_row) & (i < first_row + 12)
        old = (first_row >= 0) & (i >= first_row + 12)
        previous = capital[i - 12] if i >= 12 else np.full(x.shape[1], np.nan)
        capital[i] = np.where(young, 4 * x[i], np.where(old, 0.85 * previous + x[i], np.nan))
    orgcap = pd.DataFrame(capital, index=panel_months, columns=symbols) / A["at"].where(A["at"] != 0)
    orgcap = orgcap.mask(orgcap == 0).where(current)
    def bounds(r, q, method):
        r = r.dropna()
        return np.percentile(r, q, method=method) if len(r) > 1 else np.nan
    low = orgcap.apply(lambda r: bounds(r, 1, "lower"), axis=1)
    high = orgcap.apply(lambda r: bounds(r, 99, "higher"), axis=1)
    winsorized = orgcap.clip(lower=low, upper=high, axis=0)
    industry = ff_industry(S["sic"], FF17).where(S["sic"] != 9999)
    stacked = pd.DataFrame({"w": winsorized.stack()})
    stacked["industry"] = industry.stack().reindex(stacked.index)
    stacked = stacked.dropna(subset=["industry"])
    by_group = stacked.groupby([stacked.index.get_level_values(0), "industry"])["w"]
    stacked["z"] = (stacked["w"] - by_group.transform("mean")) / by_group.transform("std")
    signal = stacked["z"].unstack().reindex(index=panel_months, columns=symbols)
    signal = signal.where((S["sic"] < 6000) | (S["sic"] >= 7000))
    print(f"CPI from {cpi.index[0]:%Y-%m-%d}; OrgCap values for {int(signal.notna().sum().sum())} stock-months")
    signal = signal.replace([np.inf, -np.inf], np.nan)
    # Formation: SignalDoc portfolio period 12 months, start month 6; sign +1
    month_of_year = (panel_months - 1) % 12 + 1
    formed = (1 * signal)[np.isin(month_of_year, sorted({(6 - 1 + k * 12) % 12 + 1 for k in range(13)}))]
    formed.index = stamps[np.isin(month_of_year, sorted({(6 - 1 + k * 12) % 12 + 1 for k in range(13)}))]
    members = membership.reindex(formed.index, method="ffill").reindex(columns=formed.columns).astype(float).fillna(0) > 0
    formed = formed.where(members)
    counts = formed.notna().sum(axis=1)
    ranked = formed.rank(axis=1, pct=True) - 0.5
    values = ranked.reindex(membership.index, method="ffill").reindex(columns=membership.columns).where(membership)
    print(f"{int((counts > 0).sum())} formations with values, from {counts[counts > 0].index[0]:%Y-%m-%d}; constituents with a value per formation: median {counts[counts > 0].median():.0f}, min {counts[counts > 0].min()}; total time {time.time() - started:.0f} s")
    return values
