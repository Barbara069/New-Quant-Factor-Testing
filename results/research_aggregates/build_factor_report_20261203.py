import json,html,zipfile
from pathlib import Path
from xml.sax.saxutils import escape
base=Path('/Users/bai/Documents/ChatGPT/4511/outputs')
z=json.loads((base/'factor_report_data_20261203.json').read_text())
d=z['data']; sen=z['sensitivity']
blocks=[]
def title(t): blocks.append(('h1',t))
def h(t): blocks.append(('h2',t))
def p(t): blocks.append(('p',t))
def table(head,rows): blocks.append(('table',[head]+rows))
pct=lambda x:f'{100*x:.2f}%'
title('Factor Selection, Machine Learning and Trading Strategy')
p('Research report draft | Barbara Bai | December 3, 2026 | QuantConnect V3')
p('Executive conclusion. Ridge remains the validation-selected reference, with eight stock signals and six lagged Fama–French/momentum state controls. Its 2023–2025 research CAGR is 2.89%, versus substantially higher returns in the earlier fixed 2025 stock/ETF portfolio. These are different strategies and samples. Current evidence does not establish reliable alpha; predictive feature importance is small and parameter robustness is weak.')
h('1. Research question and connection to earlier projects')
p('Can a broad factor inventory improve next-month stock rankings and produce a tradable portfolio after costs? Following the crypto momentum project, separate signal formation, portfolio weighting, holding/exit rules and robustness. Following the S&P 500 Milestone 5 report, separate stock selection from allocation, compare transparent controls, disclose decision variables and constraints, and report parameter sensitivity rather than only the winner.')
p('The earlier Milestone5_Report.pdf compares seven selectors under equal weighting and Gurobi, with fifteen sensitivity families. Its Decision Tree equal-weight portfolio returned 48.57% in 2025. The recorded QuantConnect CAGR is 48.584%; total return and CAGR differ slightly. The present experiment uses a different universe, forecast horizon, rolling training and portfolio rules. The earlier optimization and crypto findings are structural references, not new performance evidence for this model.')
h('2. Data, inventory and time design')
table(['Item','Implemented scope'],[
['Predictor inventory','151 candidate inventory signals; 41 available QC adaptations in this ML dataset.'],
['Controls','Six lagged states: FF market, SMB, HML, RMW, CMA and momentum; FF5 plus momentum, not six accounting characteristics.'],
['Universe','Historical GP/coverage-eligible targets, not a certified full point-in-time S&P 500 constituent history.'],
['Model selection','Four chronological validation years: 2019–2022; up to 48 prior months; completed labels strictly before each signal.'],
['Evaluation','2023–2025, 36 monthly forecast groups and 752 daily research sessions. Already inspected; not a pristine future holdout.'],
['Preprocessing','Training-only median imputation and scaling. Available added inventory signals ranked within eligible monthly cross-sections.'],
['Fitting','Quarterly model refits with monthly forecasts. Hyperparameters and stable subsets selected before 2023.']])
p('Coverage must not be confused with performance. The separate December 1 OpenAP audit matched 140 of 212 Predictor entries to historical Excel test/adaptation evidence; five additional price signals were screened, leaving 67 unmatched/unimplemented. The 110 inventory items absent from this particular ML input panel are not necessarily historically untested. Missing inputs are not zero-valued signals.')
p('Disclosure/availability dates, numeric revisions, historical membership, delisting handling and exact OpenAP definitions require independent provenance checks. A temporal truncation check validates code dependence on future rows; it does not certify vendor point-in-time vintages.')
h('3. Models and selection protocol')
p('The registered grid includes OLS, Ridge, LASSO, Elastic Net, PCR, PLS, Random Forest, Extra Trees, histogram gradient boosting, XGBoost, LightGBM and MLP, plus a constant-prediction Dummy control. There are 83 hyperparameter configurations and 332 annual-fold fits at the initial grid stage. This is a broad representative comparison, not every possible ML method or a global search.')
p('Hyperparameters maximize mean validation monthly Spearman IC. Each model is then evaluated with all inputs and its stable subset, giving 26 variants. Trading parameters are chosen separately using pre-2023 performance under 5 bps per-side cost stress, prioritizing positive years and median-year Sharpe minus half its inter-year standard deviation. This two-stage selection is transparent but not fully nested: feature screening and trading calibration reuse validation years.')
h('4. Feature importance: what it means and what is retained')
p('Permutation importance = baseline validation monthly rank IC minus IC after shuffling one feature across stocks within each signal month. Positive values mean the model relied on that feature for ranking in validation. The same calculation is applied across model families. It is not a regression coefficient, portfolio allocation, percentage of P&L, causal effect or standalone factor alpha.')
p('A stock feature is retained only when mean importance is positive and the contribution is positive in at least three of four annual validation folds; at most twenty qualify. The current implementation uses one permutation per feature per fold. Positive-fold counts are stability diagnostics, not statistical significance; repeated shuffles and block-bootstrap uncertainty remain future work.')
sel=set(d['ridge_features'])
rows=[]
for r in d['ridge_top']:
 rows.append([r['factor'],f"{r['mean_IC_drop']:.6f}",str(r['positive_folds'])+'/4','Retained' if r['factor'] in sel else 'Excluded: stability'])
table(['Ridge feature','Mean IC drop','Positive years','Decision'],rows)
p('The eight retained stock signals are MomSeason06YrPlus (return seasonality years 6–10), MomOffSeason (off-season returns), ShareIss1Y (one-year share issuance), OperProfRD (R&D-adjusted operating profitability), CBOperProf (cash-based operating profitability), IntanSP (intangible-return signal using sales-to-price), EquityDuration and VolSD (volume variance). These names describe QC adaptations; they do not certify exact source-paper replication.')
p('NetDebtPrice is a useful counterexample: its average IC drop is about 0.000731, larger than several retained features, but only one validation year is positive. Importance alone is insufficient. Ridge shrinks coefficients but generally does not make them exactly zero; this explicit stability rule performs the screening.')
p('FF states are constant across stocks in a given month, so within-month permutation cannot measure their value. A zero score here must not be read as proof that the FF controls are useless. For a linear additive Ridge model, a common monthly state shifts every stock prediction equally and cannot directly change same-month rankings at fixed fitted stock coefficients; interactions or regime-dependent coefficients are needed for direct conditional ranking effects. Proper assessment requires re-estimated FF ablations using time blocks.')
table(['Cross-model candidate','Retained models / 12','Interpretation'],[[r['factor'],str(r['stable_model_count'])+'/12','Validation consensus; correlated models, not independent votes'] for r in d['consensus']])
p('Correlated signals can substitute for one another and dilute individual permutation scores. Follow-up grouped ablations should examine momentum/seasonality, issuance/investment, profitability/intangibles and liquidity together. Post-LASSO attribution of portfolio returns is a separate evaluation task from predictive feature selection.')
h('5. Executable strategy and risk rules')
table(['Stage','Validation-selected Ridge rule'],[
['Forecast','Quarterly refit; predict monthly cross-sectional next-month return ranks.'],
['Entry','09:00 ET rank eligible stocks; 09:05 submit targets for the market open on scheduled rebalance dates.'],
['Selection','Long-only top 20% of forecast ranks.'],
['Weights','Inverse trailing 63-session volatility, normalized to gross target 1.0; native algorithm retains 2% cash sizing buffer. No new optimizer or per-name cap is claimed.'],
['Rebalance / maximum holding','Every three months; maximum 63 trading sessions.'],
['Take profit','20% gain from risk reference; close-based trigger, exit next open.'],
['Trailing exit','10 percentage-point decline from peak favorable return, not 10% of the peak price.'],
['Fixed stop loss','Disabled in selected Ridge setting; zero disables a rule.'],
['Execution limitations','No guaranteed threshold fill. Risk reference resets at rebalance. No reentry until next rebalance. Cash and exposure can change after exits.']])
p('Portfolio weights are decision variables implied by the ranking and inverse-volatility rule, not by Gurobi. For selected stocks, w_i is proportional to 1/sigma_i. Long-short alternatives split a fixed gross budget across top and bottom groups. Position concentration, sector limits, borrow availability and short feasibility need separate confirmation before adopting such alternatives.')
h('6. Model results under the current research convention')
p('The table reports the saved family-specific validation-selected policy/rules, evaluated during 2023–2025 with 5 bps per-side traded-notional stress. Sharpe uses a zero risk-free reference. These are research-simulator results, not verified native LEAN costed backtest statistics. Model-specific allocation/risk settings differ, so the comparison combines stock selection and trading design.')
table(['Model','Stock signals','Test IC','CAGR','Volatility','Sharpe','Max DD'],[[r['family'],str(r['stock_features']) if r['family']!='Dummy' else 'Constant', '-' if r['test_IC'] is None else f"{r['test_IC']:.4f}",pct(r['test_research']['CAGR']),pct(r['test_research']['annual_volatility']),f"{r['test_research']['Sharpe']:.3f}",pct(r['test_research']['max_drawdown'])] for r in d['models']])
p('Ridge had the highest saved full-input validation IC (0.01573), while OLS has the highest observed test CAGR among the displayed family selections (4.23%). This does not authorize switching to OLS after inspecting the test. Dummy remains cash because constant forecasts do not produce a meaningful rank signal. A standardized common-allocation table and aligned benchmark remain needed to isolate selection quality.')
h('7. Sensitivity: the distribution, not only the maximum')
p('Each variant has 7,776 registered configurations: quantile 10/20/30%; equal/inverse-vol weights; 1/3-month rebalance; 21/63-session maximum holding; long-only/long-short; stop loss 0/5/10%; take profit 0/10/20%; trailing 0/5/10 percentage points; gross 0.5/1.0. Across 26 variants and validation/test periods this gives 404,352 evaluated records, not 404,352 independent experiments. Cost stress comparisons use 0/5/10 bps; they do not replace native brokerage fees.')
table(['Ridge stable subset','Validation','2023–2025 test'],[
['Configurations',str(sen['distribution']['validation']['rows']),str(sen['distribution']['test']['rows'])],
['Median CAGR',pct(sen['distribution']['validation']['CAGR_median']),pct(sen['distribution']['test']['CAGR_median'])],
['CAGR 10th percentile',pct(sen['distribution']['validation']['CAGR_q10']),pct(sen['distribution']['test']['CAGR_q10'])],
['CAGR 90th percentile',pct(sen['distribution']['validation']['CAGR_q90']),pct(sen['distribution']['test']['CAGR_q90'])],
['Positive CAGR share',pct(sen['distribution']['validation']['positive_fraction']),pct(sen['distribution']['test']['positive_fraction'])],
['Worst observed drawdown',pct(sen['distribution']['validation']['worst_drawdown']),pct(sen['distribution']['test']['worst_drawdown'])]])
p('One-parameter slices below hold every other selected setting fixed, including 5 bps stress. They describe already-viewed test sensitivity and must not be used to claim new out-of-sample parameter choices.')
table(['Parameter','Value','CAGR','Sharpe','Max DD'],[[k,str(r[k]),pct(r['CAGR']),f"{r['Sharpe']:.3f}",pct(r['max_drawdown'])] for k,values in sen['slices'].items() for r in values])
p('Trading-rule diagnosis: disabling trailing exits raises CAGR from 2.89% to 10.44% but increases drawdown from 12.08% to 16.25%. Monthly rather than quarterly rebalance produces 8.46% CAGR and 14.16% drawdown in this conditional slice. A 5% fixed stop produces -0.37% CAGR. These results support further causal execution/P&L analysis; they do not establish a universally superior stop or rebalance rule.')
p('Low returns are therefore partly sensitive to cash after exits and holding/rebalance choices, while the near-zero median grid return and weak IC indicate that portfolio rules alone are not the entire issue. Exposure-time, exit-reason counts and turnover/cost attribution have not yet been added, so no numerical percentage of the performance gap is assigned to each mechanism.')
h('8. Why earlier returns were higher')
table(['Comparison dimension','Earlier frozen stock/ETF project','Current ML experiment'],[
['Recorded results','2025 DT CAGR 48.584%; XGBoost 30.271%; LightGBM 30.806%','2023–2025 Ridge research CAGR 2.889% under 5 bps stress'],
['Portfolio','20 fixed selected stocks plus 19 ETFs','Dynamic eligible stock ranks; no same ETF allocation overlay'],
['Training / horizon','Formation stock list, buy-and-hold during 2025; source M5 describes annual labels','Rolling 48 months, quarterly refits, monthly labels'],
['Trading','Buy at start and hold to year end','Quarterly rebalance, profit/holding/trailing exits; cash after exits'],
['Costs and measurement','Native platform summaries; separate report conventions','Research simulator cost stress and zero-RF Sharpe'],
['Inference','Higher historical result under its own design','Not a matched attribution experiment']])
p('A fair reconciliation must first replay the old stock list and ETF allocation during the same dates with the same benchmark/cost convention, then change one element at a time: annual versus monthly targets, dynamic versus frozen selection, ETF overlay, weighting, exits and exposure. The original report documents dated selection; execution code alone cannot prove or disprove upstream look-ahead bias.')
h('9. V3 factor evaluation and unfinished work')
p('The V3 screen separates rank IC, long-short factor returns, alpha relative to existing factors/buy-and-hold, and Spearman redundancy. Official factor_research.py was retained in the additional price batch; its main algorithm only adds a positions-key selector. Source signs were fixed before results, and negative best-window alpha must not be advertised as positive economic alpha.')
p('The five new price tests—Mom12m, IntMom, Mom12mOffSeason, MomSeasonShort and VolumeTrend—did not pass all four screens. They use a historical coverage universe and disclosed adaptations, including IntMom equal weighting instead of the original value weighting and modified availability/exchange/trimming assumptions. Six t-stat columns were written to Excel rows 201–205. Native backtests were submitted on December 1; this report has not received or verified their completion results.')
p('Remaining work: original-input verification for the 67 unmatched OpenAP factors; fully nested feature-selection validation; repeated/grouped permutation and time-block FF ablation; matched old-versus-new attribution; benchmark/active-return and FF regression tables under common conventions; native execution confirmation; untouched forward evaluation. Do not carry a reported winning parameter combination into production as if selected independently.')
h('10. Reproducibility, sources and acceptance checks')
p('QuantConnect project: https://www.quantconnect.com/project/40268808/code . Added feature_importance_viewer.py; research.ipynb zero-based cell 8 displays rankings, consensus and heatmap. Cell 10 calculates sensitivity diagnostics. Ranking assertions verified that retained stock factors have positive mean importance and at least three positive validation folds. Existing strategies and selected parameters were not changed.')
p('Own project sources: ml_grid.py (model grids, validation, permutation selection); trading_sensitivity.py (execution and grids); strategy_exports.py (payloads and V3 screen); results_viewer.py; run_experiment.py. Saved research aggregates were read in QuantConnect on December 3. No raw market observations are included in this report.')
p('Reference report read: Milestone5_Report.pdf, November 18, 2026, pages 1–3; https://chatgpt.com/library?file_id=libfile_ab31e8f53a6c81919daab5820f2c69f5&account_id=personal . Crypto momentum report structure was retrieved from the named prior conversation; paper statistics are not independently reproduced here. Latest recorded audit: https://docs.google.com/spreadsheets/d/14d5DtGH_zGNoRmdJDzRYuLM-0WTnOoAJ91GGHK0H4kU/edit#gid=20261201 .')
p('Draft status: completed feature-importance display and saved aggregate comparison/sensitivity analysis; exact source replication, benchmark reconciliation, attribution and native-run verification remain outstanding. This report makes no live-trading or validated-alpha claim.')
from factor_report_appendix_20261203 import add_factor_appendix
appendix_stats=add_factor_appendix(blocks,base,d)
def svg_bars(labels,values,title):
 w=900;row=29;hh=70+row*len(labels);origin=300;scale=500/max(max(abs(v) for v in values),1e-12)
 s=[f'<svg viewBox="0 0 {w} {hh}" role="img" aria-label="{html.escape(title)}"><text x="12" y="25" font-size="18">{html.escape(title)}</text>']
 for i,(lab,v) in enumerate(zip(labels,values)):
  y=50+row*i;x=origin if v>=0 else origin+v*scale
  s.append(f'<text x="8" y="{y+15}" font-size="13">{html.escape(lab)}</text><rect x="{x}" y="{y}" width="{abs(v)*scale}" height="18" fill="#187e82"/><text x="{origin+max(0,v)*scale+8}" y="{y+15}" font-size="12">{v:.5f}</text>')
 return ''.join(s)+'</svg>'
parts=[]
for kind,v in blocks:
 if kind=='table': parts.append('<table><thead><tr>'+''.join('<th>'+html.escape(str(c))+'</th>' for c in v[0])+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+html.escape(str(c))+'</td>' for c in row)+'</tr>' for row in v[1:])+'</tbody></table>')
 else: parts.append(f'<{kind}>{html.escape(v)}</{kind}>')
 if kind=='h2' and v.startswith('4.'):
  parts.append(svg_bars([r['factor'] for r in d['ridge_top'][:10]],[r['mean_IC_drop'] for r in d['ridge_top'][:10]],'Ridge validation importance: IC drop'))
 if kind=='h2' and v.startswith('7.'):
  parts.append(svg_bars(['Trailing disabled','Trailing 5 pp','Trailing 10 pp'],[100*r['CAGR'] for r in sen['slices']['trailing']],'Conditional test CAGR (%): trailing-exit sensitivity'))
css='body{font:15px/1.6 Arial,sans-serif;color:#213042;max-width:1100px;margin:45px auto;padding:0 25px}h1{font-size:34px;color:#143b54}h2{border-bottom:2px solid #18858a;margin-top:38px;padding-bottom:8px;font-size:23px}table{border-collapse:collapse;width:100%;margin:20px 0;font-size:13px}th{background:#173c55;color:white;text-align:left}th,td{border:1px solid #d8e2e8;padding:9px;vertical-align:top}tr:nth-child(even){background:#f3f7f9}svg{width:100%;background:#f5f8fa;border-radius:8px}p{margin:13px 0}@media print{body{margin:0;max-width:none}h2{break-after:avoid}tr{break-inside:avoid}thead{display:table-header-group}}'
out=base/'Factor_ML_Strategy_Report_Draft_20261203.html'
out.write_text('<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>Factor ML Strategy Report</title><style>'+css+'</style><body>'+''.join(parts)+'</body></html>')
md=[]
for k,v in blocks:
 if k=='table':
  md.extend(['| '+' | '.join(str(c).replace('|','/') for c in row)+' |' for row in [v[0],['---']*len(v[0])]+v[1:]])
 else:md.append(('# ' if k=='h1' else '## ' if k=='h2' else '')+v)
 md.append('')
(base/'Factor_ML_Strategy_Report_Draft_20261203.md').write_text('\n'.join(md))
# Editable Word report using standard Office Open XML.
ns='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
def para(t,style=None):
 prop=f'<w:pPr><w:pStyle w:val="{style}"/></w:pPr>' if style else ''
 return '<w:p>'+prop+'<w:r><w:t xml:space="preserve">'+escape(str(t))+'</w:t></w:r></w:p>'
body=[]
for k,v in blocks:
 if k=='table':
  body.append('<w:tbl><w:tblPr><w:tblStyle w:val="TableGrid"/><w:tblW w:w="0" w:type="auto"/></w:tblPr>'+''.join('<w:tr>'+''.join('<w:tc><w:tcPr><w:tcW w:w="0" w:type="auto"/></w:tcPr>'+para(c)+'</w:tc>' for c in row)+'</w:tr>' for row in v)+'</w:tbl>')
 else:body.append(para(v,'Title' if k=='h1' else 'Heading1' if k=='h2' else None))
document=f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document xmlns:w="{ns}"><w:body>'+''.join(body)+'<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="900" w:right="720" w:bottom="900" w:left="720"/></w:sectPr></w:body></w:document>'
styles=f'<w:styles xmlns:w="{ns}"><w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:sz w:val="21"/></w:rPr></w:rPrDefault></w:docDefaults><w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:rPr><w:b/><w:color w:val="143B54"/><w:sz w:val="40"/></w:rPr></w:style><w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="Heading 1"/><w:pPr><w:keepNext/><w:spacing w:before="260" w:after="120"/></w:pPr><w:rPr><w:b/><w:color w:val="143B54"/><w:sz w:val="29"/></w:rPr></w:style><w:style w:type="table" w:styleId="TableGrid"><w:name w:val="Table Grid"/><w:tblPr><w:tblBorders>'+''.join(f'<w:{e} w:val="single" w:sz="4" w:color="D8E2E8"/>' for e in ['top','left','bottom','right','insideH','insideV'])+'</w:tblBorders></w:tblPr></w:style></w:styles>'
docx=base/'Factor_ML_Strategy_Report_Draft_20261203.docx'
with zipfile.ZipFile(docx,'w',zipfile.ZIP_DEFLATED) as f:
 f.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/><Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/></Types>')
 f.writestr('_rels/.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>')
 f.writestr('word/document.xml',document);f.writestr('word/styles.xml',styles)
 f.writestr('word/_rels/document.xml.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>')
with zipfile.ZipFile(docx) as f:
 import xml.etree.ElementTree as ET
 for n in f.namelist():ET.fromstring(f.read(n))
assert len(d['ridge_features'])==14
assert len([r for r in d['ridge_top'] if r['factor'] in sel])==8
assert len(sen['slices']['trailing'])==3
print(json.dumps({'files':[str(out),str(docx),str(base/'Factor_ML_Strategy_Report_Draft_20261203.md')],'validated':True,'sections':len([b for b in blocks if b[0]=='h2']),'appendix':appendix_stats}))

