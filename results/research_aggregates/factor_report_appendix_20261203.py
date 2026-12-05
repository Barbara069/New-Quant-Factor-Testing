import csv,json,re,math
from collections import defaultdict

def add_factor_appendix(blocks,base,d):
    z=json.loads((base/'factor_test_ledger_snapshot_20261203.json').read_text())
    features=json.loads((base/'factor_ml_all_features_20261203.json').read_text())
    header=z['ledger'][0]
    records=[]
    for index,row in enumerate(z['ledger'][1:],2):
        if len(row)<4 or not row[3]:continue
        row=(row+[None]*23)[:23]
        records.append({'row':index,'values':row,'key':str(row[3]).split('|')[0].strip()})
    grouped=defaultdict(list)
    for r in records:grouped[r['key']].append(r)
    current=[v[-1] for v in grouped.values()]
    cov=z['coverage'][1:]
    byrow=defaultdict(list)
    for c in cov:
        for n in re.findall(r'\d+',str(c[3] or '')):
            byrow[int(n)].append(c)
    strategy_names={'faber_10_month_sma_sector_etfs','lo_mackinlay_weekly_contrarian','halloween_indicator_spy','turn_of_month_spy','january_small_cap_pair_iwm_spy','industry_momentum_sector_etfs','volatility_managed_spy','country_momentum_country_etfs','variance_risk_premium_spy','vix_futures_roll_vixy','speculative_pressure_commodity_etfs','stat_arb_sector_etf_residuals','treasury_forward_spread_etfs','commodity_skewness_etfs','lunar_phase_country_etfs','commodity_momentum_etfs','treasury_auction_cycle_etfs','pre_holiday_spy','macro_announcement_premium_etfs','currency_momentum_etfs','commodity_value_etfs'}
    model_names={'Decision Tree','XGBoost','LightGBM','Random Forest','Weighted fundamental score'}
    def num(v):
        if v is None or v=='':return None
        try:
            x=float(v)
            return x if math.isfinite(x) else None
        except (ValueError,TypeError):return None
    def group(r):
        return 'Composite and ML strategies' if r['key'] in model_names else 'ETF, calendar and cross-asset strategies' if r['key'] in strategy_names else 'Stock factors and stock-selection implementations'
    def tier(r):
        rt,at=num(r['values'][11]),num(r['values'][12])
        if rt is None or at is None:return 'U'
        if rt>=2 and at>=2:return 'A'
        if rt>0 and at>0:return 'B'
        if rt>0:return 'C'
        return 'D'
    def sortkey(r):
        rt,at=num(r['values'][11]),num(r['values'][12])
        return ({'A':0,'B':1,'C':2,'D':3,'U':4}[tier(r)],
                -min(rt,at) if rt is not None and at is not None else 0,
                -(at or 0),-(rt or 0),r['key'])
    ranked=[]
    for cat in ['Stock factors and stock-selection implementations','ETF, calendar and cross-asset strategies','Composite and ML strategies']:
        seq=sorted([r for r in current if group(r)==cat],key=sortkey)
        n=0
        for r in seq:
            if tier(r)!='U':n+=1;r['rank']=n
            else:r['rank']='Unranked'
            r['group']=cat;r['tier']=tier(r);ranked.append(r)
    h=lambda t:blocks.append(('h2',t))
    p=lambda t:blocks.append(('p',t))
    table=lambda heads,rows:blocks.append(('table',[heads]+rows))
    fmt=lambda x:'Not recorded' if num(x) is None else f'{num(x):.3f}'
    h('11. Complete tested-factor inventory and ranking method')
    p(f'Added December 3, 2026 from a fresh read of Factor Test History Sheet1 A1:W250 and the OpenAP coverage sheet. The source contains {len(records)} named ledger records and {len(current)} distinct implementation names, including reruns and five composite/ML implementations. These are named implementations, not necessarily {len(current)} independent economic hypotheses. Every source record is preserved in Appendix C; each distinct implementation is explained in Appendix B. The main ranking uses the physically last recorded row for each exact name, ignoring text after a vertical-bar name delimiter; it never chooses the best historical t-stat. Related but differently named constructions remain separate.')
    p('Goodness is defined here as priority for further evidence review, not expected investment return or trading approval. Primary ordering: tier A = signed full-period return t >= 2 AND alpha t >= 2; B = both signed t-statistics positive but not both >= 2; C = positive return t but nonpositive alpha t; D = nonpositive return t; U = missing either full-period return or alpha t. Within tiers, order by the smaller of return/alpha t, then alpha t, then return t, then name. The threshold 2 is a transparent descriptive heuristic, not a reimplementation of the V3 gates, a multiple-testing adjustment, or a certified significance test.')
    p('Do not reverse a factor after observing a negative t-statistic. A negative alpha is not positive alpha even when the absolute statistic is large. Best-window t-statistics are not used in the ranking because searching windows selects favorable observations. Native cost/benchmark outcomes, sample length, construction fidelity, stale revisions and data issues remain decision constraints shown in the detail entries. A high rank cannot override them. In particular, RD has a recorded after-cost comparison below target buy-and-hold; the commodity-pressure record discloses concentration/data concerns.')
    p('Three ranking groups prevent ETF timing strategies and ML composites from being presented as comparable stock characteristics. Even within each group, different dates, stock universes, regression benchmark factor sets and V3 dataset vintages make ranks provisional. No new model or factor tests were run for this appendix; it summarizes existing recorded evidence. The U category does not imply failure: it means insufficient recorded evidence for this ordering.')
    table(['Group','Distinct implementations','Rankable','Missing full return/alpha'],[[cat,str(sum(r['group']==cat for r in ranked)),str(sum(r['group']==cat and r['tier']!='U' for r in ranked)),str(sum(r['group']==cat and r['tier']=='U' for r in ranked))] for cat in dict.fromkeys(r['group'] for r in ranked)])
    for cat in dict.fromkeys(r['group'] for r in ranked):
        h('11.1 Ranked: '+cat)
        table(['Rank','Implementation','Tier','Full return t','Full alpha t','Full IC t','Latest sheet row'],[[str(r['rank']),r['key'],r['tier'],fmt(r['values'][11]),fmt(r['values'][12]),fmt(r['values'][10]),str(r['row'])] for r in ranked if r['group']==cat])
    h('12. ML input-factor ranking: all 41 stock signals and six FF controls')
    p('The historical standalone ranking above answers whether an implementation performed on its recorded test. The following ranking answers whether an input helped the all-input Ridge model predict within-month stock ranks in 2019–2022. These questions differ. Stocks are ordered by their saved mean permutation IC drop; show every available input, including negative/unstable contributions. Retention still requires positive mean contribution in >=3/4 validation years. Importance was measured on the all-input model, not re-estimated marginal contribution in the final eight-factor model.')
    stock=sorted([r for r in features if not r['factor'].startswith('state_')],key=lambda r:-r['mean_IC_drop'])
    retained=set(d['ridge_features'])
    table(['Importance rank','Input / explanation','Mean IC drop','Positive years','Ridge retention'],[[str(i),r['factor']+' — '+r['description'],f"{r['mean_IC_drop']:.6f}",str(r['positive_folds'])+'/4','Retained' if r['factor'] in retained else 'Not retained'] for i,r in enumerate(stock,1)])
    p('The six FF controls are retained as month-level state variables, not ranked as cross-sectional stock characteristics. Explanation: state_FF_MKT = lagged market excess return; state_FF_SMB = lagged size factor (small minus big); state_FF_HML = lagged value factor (high minus low book-to-market); state_FF_RMW = lagged profitability factor (robust minus weak); state_FF_CMA = lagged investment factor (conservative minus aggressive); state_FF_MOM = lagged momentum factor. Within-month permutation leaves them unchanged and therefore cannot establish their usefulness. Their inclusion does not certify tradable factor exposure or a successful FF alpha test.')
    h('Appendix A. Scope, source fidelity and reading the test columns')
    p('For each implementation below: meaning uses a linked OpenAP definition when the audit explicitly associates its ledger row; otherwise it is described by its recorded name and input/compute metadata. A coverage match is not proof of exact replication. Test details identify target universe, source inputs, requested dates/constructor arguments, mapping from signal to positions, sessions, the six recorded t-statistics, the recorded four-screen pass count, correlation and Sharpe. Lengthy definitions/specifications are abridged for readability; the data/control-flow and native-result caveats remain source-attributed. Full compute and rule text are preserved in the companion ledger CSV for reproducibility.')
    p('IC t is predictive rank-association evidence; return t is evidence for the constructed return stream; alpha t is incremental evidence conditional on that run\'s benchmark set. The three best-six-month t-statistics are selection-sensitive diagnostics. Sharpe and buy-and-hold comparisons may use different conventions or sessions across records and must not be compared without alignment. The recorded pass count is copied, not recomputed; a count outside 0–4 is flagged, since Excel sometimes converts fractions to dates. Blank fields stay missing, never zero.')
    def pass_text(v):
        if v is None or v=='':return 'Not recorded'
        s=str(v).strip()
        if re.fullmatch(r'[0-4](?:/4)?',s):return s
        return s+' [unparsed source value; verify cell formatting]'
    def references(r):
        candidates=list(byrow.get(r['row'],[]))
        candidates.extend(c for c in cov if c[0]==r['key'])
        if not candidates:
            for prev in grouped[r['key']]:
                candidates.extend(byrow.get(prev['row'],[]))
        unique={}
        for c in candidates:unique[c[0]]=c
        return list(unique.values())
    # Source-specific explanations for non-OpenAP calendar and cross-asset implementations.
    meanings={
    'shorting_flows_spy':'Short-sale flow intensity, built from the recorded shorting-flow feed and normalized/formed as specified below; flow is distinct from outstanding short interest.',
    'tsmom_12m_sp1500':"Time-series momentum across S&P 1500 stocks: use each stock's own trailing 12-month performance to determine directional exposure rather than rank only relative winners.",
    'within_industry_reversal_spy':'Short-horizon reversal within industry peer groups, separating stock-specific recent relative returns from common industry moves.',
    'earnings_announcement_premium_spy':'Exposure around corporate earnings announcement dates, testing an event-timing premium rather than the earnings-surprise magnitude.',
    'faber_10_month_sma_sector_etfs':'Monthly trend following: sector ETFs are invested when their month-end price is above the ten-month moving average.',
    'lo_mackinlay_weekly_contrarian':'Weekly cross-sectional contrarian strategy: allocate against recent relative winners and toward recent relative losers under the recorded weighting rule.',
    'halloween_indicator_spy':'Seasonal SPY timing based on the November–April versus May–October calendar split; exact exposure is defined by the saved rule.',
    'turn_of_month_spy':'SPY timing around the turn of each month; exact selected trading days are specified in the saved implementation.',
    'january_small_cap_pair_iwm_spy':'Calendar small-cap effect implemented with IWM versus SPY, testing January exposure rather than a stock-level characteristic.',
    'industry_momentum_sector_etfs':'Rank sector ETFs by past performance and take momentum exposure across sectors.',
    'volatility_managed_spy':'Scale SPY exposure inversely with an estimated past variance/volatility measure; this is risk scaling rather than a cross-sectional stock signal.',
    'country_momentum_country_etfs':'Cross-sectional country equity momentum implemented with country ETFs.',
    'variance_risk_premium_spy':'SPY timing using an implied-versus-realized variance premium proxy; exact scaling is implementation-specific.',
    'vix_futures_roll_vixy':'VIX futures term-structure/roll signal represented through VIXY; futures versus ETF tracking and roll differ.',
    'speculative_pressure_commodity_etfs':'Commodity positioning signal: annual-average noncommercial net long share from released CFTC reports, standardized across commodities and traded through ETFs.',
    'stat_arb_sector_etf_residuals':'Cross-sector statistical arbitrage using residual relative performance after a common-factor adjustment.',
    'treasury_forward_spread_etfs':'Treasury relative-value/timing strategy using forward-rate or term-spread information and Treasury ETF exposures.',
    'commodity_skewness_etfs':'Cross-sectional commodity strategy based on skewness of historical return distributions.',
    'lunar_phase_country_etfs':'Calendar timing in country ETFs around moon phases; an exploratory calendar hypothesis with substantial multiple-testing concerns.',
    'commodity_momentum_etfs':'Cross-sectional momentum across commodity ETFs.',
    'treasury_auction_cycle_etfs':'Treasury ETF timing around scheduled Treasury auction events.',
    'pre_holiday_spy':'SPY calendar exposure on trading sessions preceding holidays.',
    'macro_announcement_premium_etfs':'ETF exposure around scheduled macroeconomic announcement events; timestamp and release-calendar validity matter.',
    'currency_momentum_etfs':'Cross-sectional currency momentum represented with currency ETFs.',
    'commodity_value_etfs':'Relative value across commodity ETFs using the recorded value proxy rather than accounting book-to-market.',
    'Decision Tree':'A nonlinear supervised tree maps ten fundamental/technical inputs to a monthly cross-sectional return rank; this is a composite predictor.',
    'XGBoost':'Boosted decision trees combine ten fundamental/technical inputs into monthly cross-sectional forecasts; this is not a single economic factor.',
    'LightGBM':'Leaf-wise gradient-boosted trees combine ten fundamental/technical inputs into monthly cross-sectional forecasts.',
    'Random Forest':'Averaged randomized trees use five fundamentals to forecast next-month excess return in a monthly walk-forward test.',
    'Weighted fundamental score':'A fixed composite of earnings/FCF yields, ROIC, revenue growth and low debt/assets, combined through industry-relative ranks.'}
    def brief(value,limit):
        text=str(value or 'Not recorded')
        if len(text)<=limit:return text
        return text[:limit].rsplit(' ',1)[0]+' [Abridged; full specification in companion CSV.]'
    for r in ranked:
        v=r['values']; refs=references(r)
        h('Appendix B — '+r['group']+' #'+str(r['rank'])+': '+r['key'])
        explanation=meanings.get(r['key'])
        if explanation:p('Meaning. '+explanation)
        elif refs:p('Meaning / matched source labels. '+'; '.join(str(c[0])+' — '+str(c[1]) for c in refs)+'. The recorded QC computation below is the actual test, which may differ from the source definition.')
        else:p('Meaning. '+r['key'].replace('_',' ')+'. This is the named implementation; its meaning and construction are bounded by the recorded inputs and rule below. No unsupported exact formula is inferred from the name.')
        for c in refs:
            if c[15]:p('Original source definition ['+str(c[0])+']. '+brief(c[15],800))
        p('Ranking evidence. Tier '+r['tier']+'; latest ledger row '+str(r['row'])+'; all recorded rows for this name: '+', '.join(str(x['row']) for x in grouped[r['key']])+'. Run date: '+str(v[1] or 'not recorded')+'. Author: '+str(v[2] or 'not recorded')+'. This is a review priority, not a recommendation.')
        table(['Test detail','Recorded specification'],[
        ['Target universe',brief(v[4],600)],
        ['Reference / project',brief(v[5],400)],
        ['Data and construction inputs',brief(v[6],800)],
        ['Requested period / constructor arguments',brief(v[7],400)],
        ['Signal-to-position rule',brief(v[9],700)],
        ['Recorded sessions',str(v[19] or 'Not recorded')],
        ['Full IC / return / alpha t',' / '.join(fmt(x) for x in v[10:13])],
        ['Best-six-month IC / return / alpha t',' / '.join(fmt(x) for x in v[13:16])],
        ['Largest correlation',str(v[16] or 'Not recorded')],
        ['Sharpe / target buy-and-hold Sharpe',fmt(v[17])+' / '+fmt(v[18])],
        ['Recorded V3 screens passed',pass_text(v[20])],
        ['Backtest link',str(v[22] or 'No completed backtest link recorded')]])
        code=str(v[8] or '')
        comments=[s.strip().lstrip('#').strip() for s in code.splitlines() if s.strip().startswith('#')]
        if comments:p('Recorded compute annotations. '+brief('; '.join(comments[:10]),500))
        if not comments:
            returns=[s.strip() for s in code.splitlines() if s.strip().startswith('return ')]
            if returns:p('Recorded compute return expression. '+'; '.join(returns[:3]))
        notes=str(v[21] or '')
        # Keep narrative methods and caveats; omit long raw per-asset contribution examples.
        cleaned=re.sub(r'Largest single-day contributions:.*?(?=Pass-gate diagnostics|Sharpe ratios|$)','[Per-asset contribution examples omitted; retained in source ledger.] ',notes,flags=re.I|re.S)
        if len(cleaned)>1800:
            cleaned=cleaned[:800].rsplit(' ',1)[0]+' [Middle narrative abridged; full source notes in CSV.] '+cleaned[-900:]
        p('Source test notes and limitations. '+(cleaned or 'No additional source notes recorded.'))
        rt,at=num(v[11]),num(v[12])
        if r['tier']=='A':verdict='Positive full-period return and alpha evidence reaches the descriptive threshold. Review costs, dependence, sample provenance and reruns before retention.'
        elif r['tier']=='B':verdict='Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.'
        elif r['tier']=='C':verdict='Positive raw-return evidence does not translate into positive incremental alpha. Do not describe this as demonstrated alpha.'
        elif r['tier']=='D':verdict='The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.'
        else:verdict='Missing full-period return or alpha evidence prevents a comparable rank. Obtain the omitted statistics rather than inserting zeros.'
        p('Interpretation. '+verdict)
    h('Appendix C. Every ledger record, including reruns and incomplete placeholders')
    p('This table preserves every named row; no unsuccessful run is dropped. Latest means the last recorded occurrence for the same name. Earlier records can differ because of longer samples, corrected datasets, position rules, or template versions. The row links are retained in the companion CSV, with full compute/rule text and source notes. A blank placeholder is not counted as a completed test.')
    table(['Sheet row','Implementation','Latest?','Full IC t','Full return t','Full alpha t','Recorded pass count'],[[str(r['row']),r['key'],'Yes' if grouped[r['key']][-1]['row']==r['row'] else 'Earlier run',fmt(r['values'][10]),fmt(r['values'][11]),fmt(r['values'][12]),pass_text(r['values'][20])] for r in records])
    h('Appendix D. OpenAP coverage crosswalk and untested exclusions')
    tested=[c for c in cov if c[4]!='NEEDS_INPUTS_OR_IMPLEMENTATION']
    table(['Acronym / explanation','Coverage status','Historical sheet rows','New test link'],[[str(c[0])+' — '+str(c[1]),str(c[4]),str(c[3] or ''),str(c[14] or '')] for c in tested])
    untested=[c for c in cov if c[4]=='NEEDS_INPUTS_OR_IMPLEMENTATION']
    p(str(len(untested))+' OpenAP entries remain without matched completed test evidence in the coverage snapshot. They receive no goodness rank: '+', '.join(str(c[0]) for c in untested)+'. This appendix does not turn proposed candidates into tested factors.')
    p('Sources: live Factor Test History ledger and OpenAP coverage tab, read December 3, 2026; own QuantConnect project 40268808 saved pre-2023 Ridge importance, read December 3. Recorded native outcomes in historical notes are attributed to that ledger and were not independently rerun for this update. The historical recorded gates and best-window results are not selection-adjusted; dozens of economic hypotheses and many variants were examined.')
    with (base/'Factor_All_Test_Records_20261203.csv').open('w',newline='') as f:
        writer=csv.writer(f);writer.writerow(['sheet_row','implementation_group','latest_for_name']+header)
        for r in records:writer.writerow([r['row'],group(r),grouped[r['key']][-1]['row']==r['row']]+r['values'])
    with (base/'Factor_Ranked_Implementations_20261203.csv').open('w',newline='') as f:
        writer=csv.writer(f);writer.writerow(['group','rank','tier','implementation','latest_sheet_row','all_sheet_rows','full_IC_t','full_return_t','full_alpha_t','IC_best6_t','return_best6_t','alpha_best6_t','sessions','recorded_passes','backtest_link'])
        for r in ranked:
            v=r['values'];writer.writerow([r['group'],r['rank'],r['tier'],r['key'],r['row'],','.join(str(x['row']) for x in grouped[r['key']]),*v[10:16],v[19],v[20],v[22]])
    with (base/'Factor_OpenAP_Definitions_20261203.csv').open('w',newline='') as f:
        writer=csv.writer(f);writer.writerow(z['coverage'][0]);writer.writerows(cov)
    stats={'ledger_records':len(records),'distinct_implementations':len(current),'completed_with_any_full_stat':sum(any(num(v) is not None for v in r['values'][10:13]) for r in records),'groups':{cat:sum(r['group']==cat for r in ranked) for cat in dict.fromkeys(r['group'] for r in ranked)},'stock_features':len(stock),'controls':len(features)-len(stock),'tiers':{t:sum(r['tier']==t for r in ranked) for t in 'ABCDU'},'top_stock':[r['key'] for r in ranked if r['group'].startswith('Stock')][:5]}
    (base/'factor_appendix_validation_20261203.json').write_text(json.dumps(stats,indent=2))
    assert len(records)==204 and len(current)==175
    assert len(stock)==41 and len(features)==47
    assert sum(len(v) for v in grouped.values())==len(records)
    assert len({r['row'] for r in ranked})==len(current)
    return stats

