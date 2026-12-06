"""Build a compact, self-contained report from verified browser evidence."""
from pathlib import Path
import json, shutil, base64, html, hashlib, re
R=Path(__file__).resolve().parents[1]
SRC=Path('/tmp/quantconnect_screenshots_20261205')
COMP=Path('/tmp/quantconnect_complete_20261205')
OUT=R/'results/screenshots'
# Replace superseded viewport/IDE captures; previous versions remain in git history.
if OUT.exists(): shutil.rmtree(OUT)
OUT.mkdir()
shots={x['path']:x for x in json.loads((COMP/'manifest.json').read_text())}
for src,x in shots.items():
 shutil.copy2(src,OUT/Path(src).name)
 x['path']='screenshots/'+Path(src).name
(OUT/'manifest.json').write_text(json.dumps(list(shots.values()),indent=2))
projects=json.loads((R/'quantconnect_archive/project_manifest.json').read_text())
notes={
39741543:('Frozen ML portfolios · 2025','20只固定股票 + 19只共同 ETF，初始等权；2025-01-02 收盘买入、2025-12-31 收盘退出，期间不重新训练或调仓。DT / XGBoost / LightGBM 的差异主要在固定股票名单。','6 completed；三类组合及重复运行已公开。完整图片：3个代表运行 × 3个面板。'),
39731655:('Frozen Top 3 + SPY control','旧版三种 ML 股票名单的等权回放，并与相同持有期 SPY 控制比较。该项目的 v2 运行与主项目有轻微执行差异。','5 completed；3个 ML 运行已公开，2个 SPY 控制保留作比较。'),
38981678:('V3 clone / saved-position diagnostics','包含保存仓位的 V3 执行、冻结名单诊断及一个高收益 Tree 运行。不能仅根据 Monthly Walk Forward 的名称认定它实际完成逐月训练。','4 completed；1个高收益运行公开，但训练过程及日期仍待与历史代码核对；2个执行运行 Sharpe 为负，1个零订单。'),
40268808:('Corrected ML grid · 2023–2025','研究端保存模型目标仓位，Cloud 按目标交易；每日收盘检查止损、止盈、移动止损和持有期，触发后下一开盘退出。参数由运行设置/manifest 提供，不能用当前默认值代替历史设置。','13 runs：4 completed、9 runtime errors。4个完成运行的平台 Sharpe 均为负；研究模拟结果不等同平台执行结果。'),
40272767:('OpenAP price factors · batch 1','新增测试 Mom12m、IntMom、Mom12mOffSeason、MomSeasonShort、VolumeTrend 的可用价格数据改编；按 V3 研究输出仓位执行。','5 completed；平台 Sharpe 均为负。不是五个因子在所有市场/样本都无效的证明。'),
40256072:('Inventory151 / FF6 / LASSO','股票特征与 FF6 滞后控制参与研究模型，V3 从保存仓位读取交易。FF6 控制不是六个可直接排序所有股票的横截面特征。','1 completed，但0订单、0收益；不能作为可交易策略通过验证。'),
40256430:('LASSO entry / exit risk','分钟级执行控制及 SL10 / TP20 / Trail10 版本：10%止损、20%止盈、10个百分点移动回撤退出。','2 completed，但均0订单；尚无实际触发/成交层面的风控验证。'),
40268485:('Reference V3 / initial ML audit','保留模板与初始 ML 审计研究代码，作为后续修正版的参照。','浏览器结果列表为空；研究 notebook 不代表已有原生回测完成。'),
40255932:('All Factor LASSO · initial project','初始全因子 LASSO 工作区；保留源代码与研究过程，不能从项目名称推断覆盖全部清单。','浏览器结果列表为空。'),
38585145:('Official Factor Research Template v3','团队 V3 参考模板：因子计算、研究检验、保存仓位、平台扣费执行。用作方法与接口参照。','浏览器结果列表为空；模板本身不是一项收益结果。'),
37643139:('Crypto Factor Research · diagnostics','历史加密因子研究与执行诊断。当前截图/结果不能代替另一 crypto momentum 聊天中的策略记录。','8 runs：7 completed、1 runtime error；5个完成运行零订单，另有2387订单运行指标不完整；Sleepy 的运行ID未可靠核对，因此不填收益。')}
rows={}
for x in json.loads((SRC/'native_metrics.json').read_text()):
 if x.get('name')=='Sleepy Red Guanaco':continue
 m={k:v for k,v in x.get('metrics',{}).items() if v and 'Loading' not in str(v) and v!='All'}
 key=(str(x['project_id']),x['backtest_id'])
 if key not in rows:rows[key]={'project_id':key[0],'backtest_id':key[1],'name':x['name'],'status':x['status'],'metrics':{}}
 rows[key]['metrics'].update(m)
pubs={}
for x in json.loads((SRC/'publications.json').read_text()):
 if x.get('make_public')=='CONFIRMED_PUBLIC':pubs[(str(x['project_id']),x['backtest_id'])]=x
for x in json.loads((SRC/'observed_runs.json').read_text()):
 if not x['backtest_id']:continue
 key=(str(x['project_id']),x['backtest_id'])
 row=rows.setdefault(key,dict(project_id=key[0],backtest_id=key[1],name=x['name'],status=x['status'],metrics={}))
 match=re.search(r'Completed\s+\S+\s+(-?[\d.]+)\s+(\d+)\s+2026',x['list_row'])
 if match:row['metrics'].update({'Sharpe Ratio':match[1],'Total Orders':match[2]})
rows[('40268808','195b239d04e54d8ab7dd25e9ab4ebdae')]=dict(project_id='40268808',backtest_id='195b239d04e54d8ab7dd25e9ab4ebdae',name='ML XGBoost Validation Selected 2023 2025',status='Completed',metrics={'Compounding Annual Return':'2.226%','Sharpe Ratio':'-0.464','Drawdown':'11.300%','Total Orders':'1822','Net Profit':'6.838%'})
rows[('40268808','a9c58bfed0d875a7a5d29471f35956cd')]=dict(project_id='40268808',backtest_id='a9c58bfed0d875a7a5d29471f35956cd',name='ML RandomForest Validation Selected 2023 2025',status='Completed',metrics={'Sharpe Ratio':'-1.168','Total Orders':'2816'})
for key,row in rows.items():
 row['public']=key in pubs
 row['url']=f'https://www.quantconnect.com/project/{key[0]}/{key[1]}'
 row['full_panel_screenshots']=sum(str(x['project_id'])==key[0] and x['backtest_id']==key[1] for x in shots.values())
(R/'results/native_browser_audit.json').write_text(json.dumps({'captured_date':'2026-12-05','runs':list(rows.values()),'excluded_record':'Sleepy Red Guanaco: stale previous-result ID; excluded rather than assign incorrect metrics.','screenshot_scope':'Only complete-panel captures retained in current screenshot directory. Other runs have table/link evidence; full-panel capture remains pending.'},ensure_ascii=False,indent=2))
def esc(x):return html.escape(str(x))
def image(bid,kind,label):
 p=OUT/f'39741543_{bid}_{kind}.jpg'
 uri='data:image/jpeg;base64,'+base64.b64encode(p.read_bytes()).decode()
 return f'<figure><img src="{uri}" alt="{esc(label)}" loading="lazy" tabindex="0" data-zoom><figcaption>{esc(label)} · 点击放大 / click to zoom</figcaption></figure>'
css='''*{box-sizing:border-box}body{margin:0;background:#f2f5f9;color:#16253b;font:16px/1.65 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}main{max-width:1160px;margin:auto;padding:34px 24px}h1{font-size:clamp(30px,5vw,54px);line-height:1.13;margin:14px 0}h2{font-size:27px}h3{font-size:22px;margin:0}p{margin:10px 0}.eyebrow{font-size:12px;letter-spacing:.16em;text-transform:uppercase;color:#576a82}.sub{color:#52657c}.panel,article{background:white;border:1px solid #dce4ee;border-radius:18px;padding:26px;margin:24px 0;box-shadow:0 8px 24px #142b4510}.badge{display:inline-block;border-radius:20px;padding:4px 11px;font-size:12px;background:#e4f4ec;color:#176447}.warn{background:#fff1d9;color:#895619}.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:20px 0}.kpi{padding:14px;background:#f4f7fb;border-radius:12px}.kpi b{display:block;font-size:25px}.kpi span{font-size:12px;color:#60748d}figure{margin:22px 0}img{display:block;width:100%;height:auto;object-fit:contain;background:white;border:1px solid #dce4ee;cursor:zoom-in}figcaption{font-size:12px;color:#60748d;margin-top:5px}.pair{display:grid;grid-template-columns:1fr 1fr;gap:20px;align-items:start}.pair figure{margin:12px 0}a{color:#1267a5}nav{display:flex;gap:16px;flex-wrap:wrap;margin:20px 0}table{width:100%;border-collapse:collapse;font-size:13px}th,td{text-align:left;padding:12px 9px;border-bottom:1px solid #e1e7ef;vertical-align:top}th{background:#f3f6fa;position:sticky;top:0}td.number{white-space:nowrap;font-variant-numeric:tabular-nums}.tablewrap{overflow-x:auto}input,select,button{font:inherit;border:1px solid #cbd6e3;border-radius:9px;padding:9px 13px;background:white;color:#16253b}input{min-width:270px}.controls{display:flex;gap:12px;flex-wrap:wrap;margin:18px 0}details{border-top:1px solid #e1e7ef;padding:16px 0}summary{cursor:pointer;font-weight:600}dialog{border:0;padding:16px;max-width:96vw;max-height:96vh;background:#f4f7fb}dialog::backdrop{background:#06172bd9}dialog img{width:auto;max-width:90vw;max-height:85vh;height:auto;object-fit:contain}dialog button{float:right;margin-bottom:8px}.small{font-size:13px}.note{border-left:4px solid #dfad4d;padding-left:16px}.projectid{font:12px monospace;color:#6d7b90}@media(max-width:700px){main{padding:20px 14px}.panel,article{padding:18px}.kpis{grid-template-columns:repeat(2,1fr)}.pair{grid-template-columns:1fr}}@media print{body{background:white}main{max-width:none;padding:0}.controls,nav,dialog{display:none}article,.panel{box-shadow:none}img{break-inside:avoid}details{display:block}th{position:static}}'''
parts=['<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Quant Factor Strategy Results</title><style>'+css+'</style><main>', '<header><div class="eyebrow">Colombia-Factors · QuantConnect · browser evidence 2026-12-05</div><h1>Strategy Results<br>策略结果展示</h1><p class="sub">完整结果截图 + 策略 short summary。主图展示三种旧版冻结组合；下方保留全部 11 个项目的执行审计。</p><nav><a href="#showcase">策略截图</a><a href="#comparison">运行结果</a><a href="#projects">项目说明</a><a href="#coverage">因子覆盖</a></nav></header>', '<section class="panel"><span class="badge">9 张完整面板截图 · 3 个代表运行</span> <span class="badge warn">其余运行完整面板截图仍待补拍</span><h2>之前的 return 确实更高，但不是同一项测试</h2><p>旧版 Decision Tree 在 2025 年的 QC 平台 CAGR 为 <b>48.584%</b>、净累计收益为 <b>48.370%</b>；新版 2023–2025 XGBoost 执行回测 CAGR 为 <b>2.226%</b>。前者是固定 39 项资产持有，后者按模型保存仓位交易并承担换仓与退出成本，不能把差异单独归因于模型优劣。</p><p class="note small">旧版 2025 区间已经被查看和比较，不是未触碰的 holdout；股票名单的历史生成时点尚未认证。QC 显示 44 个潜在参数并提示 Likely Overfitting。高收益回放是待复核的研究证据。</p></section><section id="showcase">']
configs=[('c291153495e9a1ce641e6ec70bc68d08','Decision Tree · 固定股票 + ETF','48.584%','1.777','17.0%','48.370%','AMD, F, INTC, LUV, WBA, WDC, CRWD, WBD, SWKS, AMAT, DG, FMC, KLAC, LRCX, CVS, MU, NEM, TER, TPL, UAL'),('c6918e06f1d74d6ada75d594fb8c6eba','XGBoost · 固定股票 + ETF','30.271%','1.059','21.4%','30.145%','WBD, SMCI, UAL, TSLA, ENPH, INTC, CRWD, WDC, WBA, CZR, LW, ALB, AVGO, AXON, MU, DXCM, PARA, FSLR, CVS, LULU'),('ba7b5bed19f6494cf1f3dac6b2f7e2dd','LightGBM · 固定股票 + ETF','30.806%','1.025','22.4%','30.678%','WBD, INTC, TSLA, ENPH, SMCI, CRWD, WDC, UAL, ALB, VST, PANW, WBA, NVDA, LW, NRG, LRCX, ON, FSLR, ADBE, CZR')]
for i,(bid,title,cagr,sh,dd,net,stocks) in enumerate(configs,1):
 parts.append(f'<article><div class="eyebrow">0{i} · 2025-01-02 → 2025-12-31 · project 39741543</div><h2>{title}</h2><span class="badge">Completed · Public</span><div class="kpis">'+''.join(f'<div class="kpi"><span>{k}</span><b>{v}</b></div>' for k,v in [('QC CAGR',cagr),('QC Sharpe',sh),('Max drawdown',dd),('Orders','78')])+'</div><p>20只固定股票与19只共同 ETF，初始等权配置；年初收盘入场，年末收盘退出。此回放期间不重训、不调仓；没有动态止盈止损规则。交易成本及公司行动计入平台执行。净累计收益 '+net+'。</p>'+f'<p class="small"><a href="https://www.quantconnect.com/project/39741543/{bid}" target="_blank" rel="noopener">打开公开 QuantConnect 原始结果 ↗</a></p>'+image(bid,'equity',title+' · 完整净值和日收益图')+ '<div class="pair">'+image(bid,'drawdown',title+' · 完整回撤图')+'<div><h3>Trading summary</h3><p>Entry：2025-01-02 market-on-close。<br>Exit：2025-12-31 market-on-close。<br>Allocation：39项资产初始等权，股数取整与现金预留影响实际权重。<br>Benchmark：SPY。<br>Execution：分钟订阅、raw prices、IB cash brokerage。</p><p class="small">描述依据归档当前代码与界面成交统计；当前源码不等于历史版本认证。</p></div></div><details><summary>持仓名单 / holdings</summary><p class="small">Stocks: '+stocks+'</p><p class="small">Shared ETFs: XLK, XLF, XLE, XLV, XLI, XLU, XLP, XLY, XLB, VOX, IYR, BIL, SHY, IEF, TLT, GLD, SLV, USO, PDBC.</p></details><details><summary>完整 QC statistics / 统计面板</summary>'+image(bid,'statistics',title+' · 完整统计面板')+'</details></article>')
parts.append('</section><section class="panel" id="comparison"><h2>Native run audit · 原生运行结果</h2><p class="small">平台指标照录；— 代表尚未可靠读取。0订单不构成有效执行验证。表中重复运行保留记录，不当作独立成功证据。所有 Sharpe 均为 QC statistics/list 口径。</p><div class="controls"><input id="search" aria-label="Search results" placeholder="搜索模型、因子、项目 ID"><select id="status" aria-label="Filter status"><option value="">全部状态</option><option value="Completed">Completed</option><option value="Runtime Error">Runtime Error</option><option value="Public">Public</option></select><span id="count"></span></div><div class="tablewrap"><table><thead><tr><th>Project / run</th><th>Status</th><th>CAGR</th><th>Net return</th><th>Sharpe</th><th>DD</th><th>Orders</th><th>Evidence</th></tr></thead><tbody>')
for x in rows.values():
 m=x['metrics'];state=x['status']+(' · Public' if x['public'] else '')
 parts.append('<tr data-run><td><span class="projectid">'+x['project_id']+'</span><br>'+esc(x['name'])+'</td><td>'+esc(state)+'</td>'+''.join('<td class="number">'+esc(m.get(k,'—'))+'</td>' for k in ['Compounding Annual Return','Net Profit','Sharpe Ratio','Drawdown','Total Orders'])+'<td><a href="'+x['url']+'" target="_blank" rel="noopener">QC ↗</a><br>'+('3 complete panels' if x['full_panel_screenshots'] else 'table / link; panels pending')+'</td></tr>')
parts.append('</tbody></table></div><p class="small">Crypto Sleepy Red Guanaco 未纳入：列表有运行，但详情曾返回上一个运行，ID与指标映射不可靠。Crawling Magenta Alligator 已确认2387订单，未读全收益指标，因此不补0。</p></section><section class="panel" id="projects"><h2>11 项目 · 策略与测试状态</h2>')
for p in projects:
 pid=p['project_id']; title,desc,status=notes[pid]
 parts.append(f'<details><summary>{esc(title)} <span class="projectid">{pid}</span></summary><p>{desc}</p><p><b>Observed:</b> {status}</p><a class="small" href="https://www.quantconnect.com/project/{pid}/code" target="_blank" rel="noopener">QuantConnect project ↗</a></details>')
parts.append('</section><section class="panel" id="coverage"><h2>因子覆盖与下一步</h2><p><b>151 清单：137项历史测试/改编匹配，14项尚未测试。</b> 这不是137项通过，也不是151项全部进入模型。ML 面板为41个股票特征改编 + 6个滞后 FF 控制：市场、规模、价值、盈利、投资、动量。</p><p class="small">未测：EarningsStreak, AnnouncementReturn, MS, retConglomerate, Mom6mJunk, GrAdExp, BetaLiquidityPS, ProbInformedTrading, OrderBacklog, BrandInvest, OrderBacklogChg, AdExp, FR, PredictedFE。</p><details><summary>新增5个价格因子：含义</summary><p>Mom12m：过去12个月动量。IntMom：中期动量。Mom12mOffSeason：剔除季节性部分的12个月动量。MomSeasonShort：短窗口季节性动量。VolumeTrend：成交量趋势。具体窗口、符号与构造以归档实现为准，不能自动视为论文精确复现。</p></details><p>优先修复缺失的 Object Store 仓位文件，再重跑9个错误模型；排查 LASSO 的0订单执行链。之后冻结参数，在未用于选择的新区间评估，并比较相同区间、相同成本下的 SPY 和冻结组合。增加交易应来自有经济含义的调仓规则。</p><p class="small">HistGB 实际报错为初始化时缺少 positions payload；运行失败不等于模型收益失败。当前风控代码可配置止损/止盈/移动止损/最大持有期，但未在这里宣称所有参数网格都完成了平台回测。</p></section><section class="panel"><h2>Public 与 Strategy Library</h2><p><b>'+str(len(pubs))+'个历史运行已确认公开</b>，其中含重复回放。Strategy Library 的发布尝试被平台阻止：至少需要100笔 trades。三种主组合均78个 orders；orders 与 trades 不应混为一谈。未宣称已进入 Library。</p><p class="small">本报告内嵌9张 JPEG，不依赖外部图片即可离线打开；图像按原始比例显示，未用固定高度裁切。完整面板仅覆盖3个代表运行，其余项目以审计表和平台链接呈现，未标为截图完成。</p></section><footer class="small sub">Source: QuantConnect browser results observed 2026-12-05; current source archive 2026-12-04. Screenshot identity: project + backtest + panel. Report: Barbara / Colombia-Factors.</footer></main><dialog id="zoom"><button id="close">关闭 ×</button><img id="large" alt="Full-size result screenshot"></dialog><script>const rows=[...document.querySelectorAll("[data-run]")],q=document.querySelector("#search"),s=document.querySelector("#status");function filter(){let n=0;rows.forEach(r=>{let t=r.textContent.toLowerCase(),show=t.includes(q.value.toLowerCase())&&(!s.value||t.includes(s.value.toLowerCase()));r.hidden=!show;if(show)n++});document.querySelector("#count").textContent=n+" runs"}q.addEventListener("input",filter);s.addEventListener("change",filter);filter();const d=document.querySelector("#zoom"),big=document.querySelector("#large");document.querySelectorAll("[data-zoom]").forEach(im=>{function open(){big.src=im.src;big.alt=im.alt;d.showModal()}im.addEventListener("click",open);im.addEventListener("keydown",e=>{if(e.key==="Enter")open()})});document.querySelector("#close").onclick=()=>d.close();d.addEventListener("click",e=>{if(e.target===d)d.close()});</script></html>')
report=R/'results/strategy_showcase.html';report.write_text(''.join(parts))
print('Built',report,'bytes',report.stat().st_size,'runs',len(rows),'screenshots',len(shots),'public',len(pubs))
readme=R/'README.md';t=readme.read_text();a=t.index('## Screenshots');b=t.index('## Sources',a);t=t[:a]+'''## Results display report

Open [strategy_showcase.html](results/strategy_showcase.html) for short strategy summaries, 9 complete chart/statistics panels for 3 representative runs, and the native audit across all 11 projects. The HTML embeds its images for offline viewing. Other runs have table/link evidence; their complete-panel captures remain pending. Superseded partial viewport/IDE images were removed from the current tree; previous commits retain them.

All current screenshots are in one flat [screenshots](results/screenshots) directory. [native_browser_audit.json](results/native_browser_audit.json) preserves verified metrics, statuses and source links. See [PUBLIC_RESULTS.md](results/PUBLIC_RESULTS.md) for confirmed public runs and the Strategy Library blocker.

'''+t[b:];readme.write_text(t)
pubtext='# Confirmed public historical results\n\nObserved 2026-12-05: '+str(len(pubs))+' public runs, including duplicates. Public visibility is not independent validation.\n\n'
for x in pubs.values():pubtext+=f'- [{x["name"]}](https://www.quantconnect.com/project/{x["project_id"]}/{x["backtest_id"]})\n'
pubtext+='\nStrategy Library publication was attempted for the representative Decision Tree run and blocked by the minimum 100 trades requirement. It was not published to the Library. Other 78-order frozen runs were not separately submitted. The 38981678 run named Monthly Walk Forward requires historical-code reconciliation before attributing its result to monthly training.\n'
(R/'results/PUBLIC_RESULTS.md').write_text(pubtext)
manifest={'snapshot_date':'2026-12-04','updated_results_date':'2026-12-05','files':[]}
for p in sorted(R.rglob('*')):
 if not p.is_file() or '.git' in p.relative_to(R).parts or p.name=='archive_manifest.json':continue
 data=p.read_bytes();manifest['files'].append({'path':str(p.relative_to(R)),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'binary':b'\0' in data[:8192]})
(R/'archive_manifest.json').write_text(json.dumps(manifest,indent=2))
