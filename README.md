# New Quant Factor Testing

The complete display report is included below directly in this README. [Download the interactive, self-contained HTML version](results/strategy_showcase.html) for image zoom and result filtering.

Colombia-Factors · QuantConnect · browser evidence 2026-12-05

## Complete strategy results report / 完整策略结果报告

完整结果截图 + 策略 short summary。主图展示三种旧版冻结组合；下方保留全部 11 个项目的执行审计。

9 张完整面板截图 · 3 个代表运行 其余运行完整面板截图仍待补拍

### 之前的 return 确实更高，但不是同一项测试

旧版 Decision Tree 在 2025 年的 QC 平台 CAGR 为 **48.584%**、净累计收益为 **48.370%**；新版 2023–2025 XGBoost 执行回测 CAGR 为 **2.226%**。前者是固定 39 项资产持有，后者按模型保存仓位交易并承担换仓与退出成本，不能把差异单独归因于模型优劣。

旧版 2025 区间已经被查看和比较，不是未触碰的 holdout；股票名单的历史生成时点尚未认证。QC 显示 44 个潜在参数并提示 Likely Overfitting。高收益回放是待复核的研究证据。

01 · 2025-01-02 → 2025-12-31 · project 39741543

### Decision Tree · 固定股票 + ETF

Completed · Public

**QC CAGR: 48.584%** · **QC Sharpe: 1.777** · **Max drawdown: 17.0%** · **Orders: 78**

20只固定股票与19只共同 ETF，初始等权配置；年初收盘入场，年末收盘退出。此回放期间不重训、不调仓；没有动态止盈止损规则。交易成本及公司行动计入平台执行。净累计收益 48.370%。

[打开公开 QuantConnect 原始结果 ↗](https://www.quantconnect.com/project/39741543/c291153495e9a1ce641e6ec70bc68d08)

![Decision Tree · 固定股票 + ETF · 完整净值和日收益图](results/screenshots/39741543_c291153495e9a1ce641e6ec70bc68d08_equity.jpg)

![Decision Tree · 固定股票 + ETF · 完整回撤图](results/screenshots/39741543_c291153495e9a1ce641e6ec70bc68d08_drawdown.jpg)

#### Trading summary

Entry：2025-01-02 market-on-close。<br>Exit：2025-12-31 market-on-close。<br>Allocation：39项资产初始等权，股数取整与现金预留影响实际权重。<br>Benchmark：SPY。<br>Execution：分钟订阅、raw prices、IB cash brokerage。

描述依据归档当前代码与界面成交统计；当前源码不等于历史版本认证。

#### 持仓名单 / holdings

Stocks: AMD, F, INTC, LUV, WBA, WDC, CRWD, WBD, SWKS, AMAT, DG, FMC, KLAC, LRCX, CVS, MU, NEM, TER, TPL, UAL

Shared ETFs: XLK, XLF, XLE, XLV, XLI, XLU, XLP, XLY, XLB, VOX, IYR, BIL, SHY, IEF, TLT, GLD, SLV, USO, PDBC.

#### 完整 QC statistics / 统计面板

![Decision Tree · 固定股票 + ETF · 完整统计面板](results/screenshots/39741543_c291153495e9a1ce641e6ec70bc68d08_statistics.jpg)

02 · 2025-01-02 → 2025-12-31 · project 39741543

### XGBoost · 固定股票 + ETF

Completed · Public

**QC CAGR: 30.271%** · **QC Sharpe: 1.059** · **Max drawdown: 21.4%** · **Orders: 78**

20只固定股票与19只共同 ETF，初始等权配置；年初收盘入场，年末收盘退出。此回放期间不重训、不调仓；没有动态止盈止损规则。交易成本及公司行动计入平台执行。净累计收益 30.145%。

[打开公开 QuantConnect 原始结果 ↗](https://www.quantconnect.com/project/39741543/c6918e06f1d74d6ada75d594fb8c6eba)

![XGBoost · 固定股票 + ETF · 完整净值和日收益图](results/screenshots/39741543_c6918e06f1d74d6ada75d594fb8c6eba_equity.jpg)

![XGBoost · 固定股票 + ETF · 完整回撤图](results/screenshots/39741543_c6918e06f1d74d6ada75d594fb8c6eba_drawdown.jpg)

#### Trading summary

Entry：2025-01-02 market-on-close。<br>Exit：2025-12-31 market-on-close。<br>Allocation：39项资产初始等权，股数取整与现金预留影响实际权重。<br>Benchmark：SPY。<br>Execution：分钟订阅、raw prices、IB cash brokerage。

描述依据归档当前代码与界面成交统计；当前源码不等于历史版本认证。

#### 持仓名单 / holdings

Stocks: WBD, SMCI, UAL, TSLA, ENPH, INTC, CRWD, WDC, WBA, CZR, LW, ALB, AVGO, AXON, MU, DXCM, PARA, FSLR, CVS, LULU

Shared ETFs: XLK, XLF, XLE, XLV, XLI, XLU, XLP, XLY, XLB, VOX, IYR, BIL, SHY, IEF, TLT, GLD, SLV, USO, PDBC.

#### 完整 QC statistics / 统计面板

![XGBoost · 固定股票 + ETF · 完整统计面板](results/screenshots/39741543_c6918e06f1d74d6ada75d594fb8c6eba_statistics.jpg)

03 · 2025-01-02 → 2025-12-31 · project 39741543

### LightGBM · 固定股票 + ETF

Completed · Public

**QC CAGR: 30.806%** · **QC Sharpe: 1.025** · **Max drawdown: 22.4%** · **Orders: 78**

20只固定股票与19只共同 ETF，初始等权配置；年初收盘入场，年末收盘退出。此回放期间不重训、不调仓；没有动态止盈止损规则。交易成本及公司行动计入平台执行。净累计收益 30.678%。

[打开公开 QuantConnect 原始结果 ↗](https://www.quantconnect.com/project/39741543/ba7b5bed19f6494cf1f3dac6b2f7e2dd)

![LightGBM · 固定股票 + ETF · 完整净值和日收益图](results/screenshots/39741543_ba7b5bed19f6494cf1f3dac6b2f7e2dd_equity.jpg)

![LightGBM · 固定股票 + ETF · 完整回撤图](results/screenshots/39741543_ba7b5bed19f6494cf1f3dac6b2f7e2dd_drawdown.jpg)

#### Trading summary

Entry：2025-01-02 market-on-close。<br>Exit：2025-12-31 market-on-close。<br>Allocation：39项资产初始等权，股数取整与现金预留影响实际权重。<br>Benchmark：SPY。<br>Execution：分钟订阅、raw prices、IB cash brokerage。

描述依据归档当前代码与界面成交统计；当前源码不等于历史版本认证。

#### 持仓名单 / holdings

Stocks: WBD, INTC, TSLA, ENPH, SMCI, CRWD, WDC, UAL, ALB, VST, PANW, WBA, NVDA, LW, NRG, LRCX, ON, FSLR, ADBE, CZR

Shared ETFs: XLK, XLF, XLE, XLV, XLI, XLU, XLP, XLY, XLB, VOX, IYR, BIL, SHY, IEF, TLT, GLD, SLV, USO, PDBC.

#### 完整 QC statistics / 统计面板

![LightGBM · 固定股票 + ETF · 完整统计面板](results/screenshots/39741543_ba7b5bed19f6494cf1f3dac6b2f7e2dd_statistics.jpg)

### Native run audit · 原生运行结果

平台指标照录；— 代表尚未可靠读取。0订单不构成有效执行验证。表中重复运行保留记录，不当作独立成功证据。所有 Sharpe 均为 QC statistics/list 口径。

| Project / run | Status | CAGR | Net return | Sharpe | DD | Orders | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 39741543<br>Barbara Original Decision Tree 2025 | Completed · Public | 48.584% | 48.370% | 1.777 | 17.000% | 78 | [QC ↗](https://www.quantconnect.com/project/39741543/c291153495e9a1ce641e6ec70bc68d08)<br>3 complete panels |
| 39741543<br>Original lightgbm EW 2025 Both Return Definitions | Completed · Public | 30.806% | 30.678% | 1.025 | 22.400% | 78 | [QC ↗](https://www.quantconnect.com/project/39741543/ba7b5bed19f6494cf1f3dac6b2f7e2dd)<br>3 complete panels |
| 39741543<br>Original xgboost EW 2025 Both Return Definitions | Completed · Public | 30.271% | 30.145% | 1.059 | 21.400% | 78 | [QC ↗](https://www.quantconnect.com/project/39741543/c6918e06f1d74d6ada75d594fb8c6eba)<br>3 complete panels |
| 39741543<br>Retrospective Black Rabbit | Completed · Public | 48.584% | 48.370% | 1.777 | 17.000% | 78 | [QC ↗](https://www.quantconnect.com/project/39741543/983d4abf75b4b8f0d354dff4eda58386)<br>table / link; panels pending |
| 39741543<br>Fat Fluorescent Orange Dog | Completed · Public | 48.584% | 48.370% | 1.777 | 17.000% | 78 | [QC ↗](https://www.quantconnect.com/project/39741543/4c7b0e8fdefd34a5be371174d082e8f3)<br>table / link; panels pending |
| 39741543<br>Original Decision Tree EW 2025 Both Return Definitions | Completed · Public | 48.584% | 48.370% | 1.777 | 17.000% | 78 | [QC ↗](https://www.quantconnect.com/project/39741543/fe78ab90ffb560c5123a8f487a0d2b29)<br>table / link; panels pending |
| 39731655<br>Decision Tree EW 2025 v2 | Completed · Public | 48.460% | 48.246% | 1.776 | 16.900% | 78 | [QC ↗](https://www.quantconnect.com/project/39731655/5916f3bce0b53cc47852c3ac8fe344c1)<br>table / link; panels pending |
| 39731655<br>XGBoost EW 2025 v2 | Completed · Public | 30.196% | 30.071% | 1.058 | 21.300% | 78 | [QC ↗](https://www.quantconnect.com/project/39731655/2a2d26477c56fe1bd4e61653cf647eea)<br>table / link; panels pending |
| 39731655<br>LightGBM EW 2025 v2 | Completed · Public | 30.730% | 30.602% | 1.024 | 22.300% | 78 | [QC ↗](https://www.quantconnect.com/project/39731655/b5f79fbb47142d47d345f8ddbb2d955a)<br>table / link; panels pending |
| 39731655<br>SPY matched holding 2025 v3 | Completed | 17.887% | 17.816% | 0.568 | 20.000% | 2 | [QC ↗](https://www.quantconnect.com/project/39731655/fb568eb885e028b58825af9da5fae12d)<br>table / link; panels pending |
| 39731655<br>SPY matched holding 2025 v2 | Completed | 17.887% | 17.816% | 0.568 | 20.000% | 2 | [QC ↗](https://www.quantconnect.com/project/39731655/706c2f82ce8becbb66944a03bdbb44bf)<br>table / link; panels pending |
| 40256072<br>V3 LASSO Original Direction 2023 2025 | Completed | 0% | 0% | 0 | 0% | 0 | [QC ↗](https://www.quantconnect.com/project/40256072/f68a6f57e7111365bd4965cd03c0d5bd)<br>table / link; panels pending |
| 40256430<br>Minute Control LASSO 2023 2025 | Completed | 0% | 0% | 0 | 0% | 0 | [QC ↗](https://www.quantconnect.com/project/40256430/a230789ed4e8df6418a728028149aa25)<br>table / link; panels pending |
| 40256430<br>Minute SL10 TP20 Trail10 2023 2025 | Completed | 0% | 0% | 0 | 0% | 0 | [QC ↗](https://www.quantconnect.com/project/40256430/cd34a8e8238a90ad2980f63197ea67c0)<br>table / link; panels pending |
| 38981678<br>Exact V3 Monthly Walk Forward Tree v1 2023 2025 | Completed · Public | 37.056% | 37.017% | 1.672 | 12.500% | 78 | [QC ↗](https://www.quantconnect.com/project/38981678/bcc4cf34f8895ccb4a7f7d3eda9a7454)<br>table / link; panels pending |
| 38981678<br>Barbara Exact V3 Saved Strategy 2025 | Completed | 1.494% | 4.547% | -0.671 | 7.600% | 3478 | [QC ↗](https://www.quantconnect.com/project/38981678/989b52e515e3673581c30d731e58fdd1)<br>table / link; panels pending |
| 38981678<br>Smooth Sky Blue Jaguar | Completed | 1.494% | 4.547% | -0.671 | 7.600% | 3478 | [QC ↗](https://www.quantconnect.com/project/38981678/834f7d39a67b0fdf9a7e605513325a35)<br>table / link; panels pending |
| 38981678<br>Exact V3 Decision Tree Frozen 2024 Diagnostic | Completed | 0% | 0% | 0 | 0% | 0 | [QC ↗](https://www.quantconnect.com/project/38981678/5cbaff0bf47c584bd70110e06d1e7b36)<br>table / link; panels pending |
| 37643139<br>Geeky Asparagus Guanaco | Completed | 0% | 0% | 0 | 0% | 0 | [QC ↗](https://www.quantconnect.com/project/37643139/95d7bec4c9263641392a843833d71647)<br>table / link; panels pending |
| 37643139<br>Crying Orange Hornet | Completed | 0% | 0% | 0 | 0% | 0 | [QC ↗](https://www.quantconnect.com/project/37643139/ec377217aaf761cd026bb975dd8fe01b)<br>table / link; panels pending |
| 37643139<br>Well Dressed Red Orange Buffalo | Completed | 0% | 0% | 0 | 0% | 0 | [QC ↗](https://www.quantconnect.com/project/37643139/c65df773f354c0012581114cb7d9fec2)<br>table / link; panels pending |
| 37643139<br>Logical Tan Penguin | Completed | 0% | 0% | 0 | 0% | 0 | [QC ↗](https://www.quantconnect.com/project/37643139/f9f1ab718eeb82393bc71607f48772cd)<br>table / link; panels pending |
| 37643139<br>Casual Violet Jellyfish | Completed | 0% | 0% | 0 | 0% | 0 | [QC ↗](https://www.quantconnect.com/project/37643139/22ef023aa25b87b54c4ff26e21178764)<br>table / link; panels pending |
| 37643139<br>Crawling Magenta Alligator | Completed | — | — | 0 | — | 2387 | [QC ↗](https://www.quantconnect.com/project/37643139/31e2d91c2eba7dc00e5bfe3b0de055f3)<br>table / link; panels pending |
| 40268808<br>ML LightGBM Validation Selected 2023 2025 | Completed | — | — | -0.616 | — | 952 | [QC ↗](https://www.quantconnect.com/project/40268808/ce8d107fda5ee980a9c38c3ebe5f83bb)<br>table / link; panels pending |
| 40268808<br>ML MLP Validation Selected 2023 2025 | Completed | — | — | -0.586 | — | 2774 | [QC ↗](https://www.quantconnect.com/project/40268808/c30321f3094d384425cbdf240ca05125)<br>table / link; panels pending |
| 40268808<br>ML HistGB Validation Selected 2023 2025 | Runtime Error | — | — | — | — | — | [QC ↗](https://www.quantconnect.com/project/40268808/ec3092621252df75a1add744b68b7214)<br>table / link; panels pending |
| 40268808<br>ML PLS Validation Selected 2023 2025 | Runtime Error | — | — | — | — | — | [QC ↗](https://www.quantconnect.com/project/40268808/8d38cd48d391927dd029a2e9a18ff090)<br>table / link; panels pending |
| 40268808<br>ML PCR Validation Selected 2023 2025 | Runtime Error | — | — | — | — | — | [QC ↗](https://www.quantconnect.com/project/40268808/6b7055daca08ff9755999b520575a3f5)<br>table / link; panels pending |
| 40268808<br>ML ExtraTrees Validation Selected 2023 2025 | Runtime Error | — | — | — | — | — | [QC ↗](https://www.quantconnect.com/project/40268808/f0521ffc798054ff22514401dfea4fea)<br>table / link; panels pending |
| 40268808<br>ML Lasso Validation Selected 2023 2025 | Runtime Error | — | — | — | — | — | [QC ↗](https://www.quantconnect.com/project/40268808/71bbf294e1983c3d560d9ee6ee2b1a65)<br>table / link; panels pending |
| 40268808<br>ML ElasticNet Validation Selected 2023 2025 | Runtime Error | — | — | — | — | — | [QC ↗](https://www.quantconnect.com/project/40268808/a0f27f1e37493922a426a5490367f28d)<br>table / link; panels pending |
| 40268808<br>ML Ridge No Early Exit Control 2023 2025 | Runtime Error | — | — | — | — | — | [QC ↗](https://www.quantconnect.com/project/40268808/bc75b2d9216adc9a29c29f277f579480)<br>table / link; panels pending |
| 40268808<br>ML Ridge Validation Selected 2023 2025 | Runtime Error | — | — | — | — | — | [QC ↗](https://www.quantconnect.com/project/40268808/771377954089913c124b64265bd02853)<br>table / link; panels pending |
| 40268808<br>ML OLS Validation Selected 2023 2025 | Runtime Error | — | — | — | — | — | [QC ↗](https://www.quantconnect.com/project/40268808/57244da3d06eef0a08a8134384feae3e)<br>table / link; panels pending |
| 40272767<br>OpenAP V3 VolumeTrend 2023 2025 | Completed | — | — | -1.676 | — | 945 | [QC ↗](https://www.quantconnect.com/project/40272767/a39de804700b4195c9c495671e429f8b)<br>table / link; panels pending |
| 40272767<br>OpenAP V3 MomSeasonShort 2023 2025 | Completed | — | — | -0.996 | — | 4919 | [QC ↗](https://www.quantconnect.com/project/40272767/d30c01fc8a154c67414dce3547848fdb)<br>table / link; panels pending |
| 40272767<br>OpenAP V3 Mom12mOffSeason 2023 2025 | Completed | — | — | -0.529 | — | 3724 | [QC ↗](https://www.quantconnect.com/project/40272767/e5c6b4cc5f259681d32099e784a597d2)<br>table / link; panels pending |
| 40272767<br>OpenAP V3 IntMom 2023 2025 | Completed | — | — | -0.891 | — | 3902 | [QC ↗](https://www.quantconnect.com/project/40272767/6d677df15f01eaad60cc901dba05ba6d)<br>table / link; panels pending |
| 40272767<br>OpenAP V3 Mom12m 2023 2025 | Completed | — | — | -0.609 | — | 1567 | [QC ↗](https://www.quantconnect.com/project/40272767/10dd4544157b62ca0f1e5615a7bb36db)<br>table / link; panels pending |
| 37643139<br>Muscular Violet Horse | Runtime Error | — | — | — | — | — | [QC ↗](https://www.quantconnect.com/project/37643139/91c27b8a0c19f98617a4a1112f09f573)<br>table / link; panels pending |
| 40268808<br>ML XGBoost Validation Selected 2023 2025 | Completed | 2.226% | 6.838% | -0.464 | 11.300% | 1822 | [QC ↗](https://www.quantconnect.com/project/40268808/195b239d04e54d8ab7dd25e9ab4ebdae)<br>table / link; panels pending |
| 40268808<br>ML RandomForest Validation Selected 2023 2025 | Completed | — | — | -1.168 | — | 2816 | [QC ↗](https://www.quantconnect.com/project/40268808/a9c58bfed0d875a7a5d29471f35956cd)<br>table / link; panels pending |

Crypto Sleepy Red Guanaco 未纳入：列表有运行，但详情曾返回上一个运行，ID与指标映射不可靠。Crawling Magenta Alligator 已确认2387订单，未读全收益指标，因此不补0。

### 11 项目 · 策略与测试状态

#### Corrected ML grid · 2023–2025 40268808

研究端保存模型目标仓位，Cloud 按目标交易；每日收盘检查止损、止盈、移动止损和持有期，触发后下一开盘退出。参数由运行设置/manifest 提供，不能用当前默认值代替历史设置。

**Observed:** 13 runs：4 completed、9 runtime errors。4个完成运行的平台 Sharpe 均为负；研究模拟结果不等同平台执行结果。

[QuantConnect project ↗](https://www.quantconnect.com/project/40268808/code)

#### OpenAP price factors · batch 1 40272767

新增测试 Mom12m、IntMom、Mom12mOffSeason、MomSeasonShort、VolumeTrend 的可用价格数据改编；按 V3 研究输出仓位执行。

**Observed:** 5 completed；平台 Sharpe 均为负。不是五个因子在所有市场/样本都无效的证明。

[QuantConnect project ↗](https://www.quantconnect.com/project/40272767/code)

#### Reference V3 / initial ML audit 40268485

保留模板与初始 ML 审计研究代码，作为后续修正版的参照。

**Observed:** 浏览器结果列表为空；研究 notebook 不代表已有原生回测完成。

[QuantConnect project ↗](https://www.quantconnect.com/project/40268485/code)

#### Inventory151 / FF6 / LASSO 40256072

股票特征与 FF6 滞后控制参与研究模型，V3 从保存仓位读取交易。FF6 控制不是六个可直接排序所有股票的横截面特征。

**Observed:** 1 completed，但0订单、0收益；不能作为可交易策略通过验证。

[QuantConnect project ↗](https://www.quantconnect.com/project/40256072/code)

#### LASSO entry / exit risk 40256430

分钟级执行控制及 SL10 / TP20 / Trail10 版本：10%止损、20%止盈、10个百分点移动回撤退出。

**Observed:** 2 completed，但均0订单；尚无实际触发/成交层面的风控验证。

[QuantConnect project ↗](https://www.quantconnect.com/project/40256430/code)

#### All Factor LASSO · initial project 40255932

初始全因子 LASSO 工作区；保留源代码与研究过程，不能从项目名称推断覆盖全部清单。

**Observed:** 浏览器结果列表为空。

[QuantConnect project ↗](https://www.quantconnect.com/project/40255932/code)

#### V3 clone / saved-position diagnostics 38981678

包含保存仓位的 V3 执行、冻结名单诊断及一个高收益 Tree 运行。不能仅根据 Monthly Walk Forward 的名称认定它实际完成逐月训练。

**Observed:** 4 completed；1个高收益运行公开，但训练过程及日期仍待与历史代码核对；2个执行运行 Sharpe 为负，1个零订单。

[QuantConnect project ↗](https://www.quantconnect.com/project/38981678/code)

#### Frozen ML portfolios · 2025 39741543

20只固定股票 + 19只共同 ETF，初始等权；2025-01-02 收盘买入、2025-12-31 收盘退出，期间不重新训练或调仓。DT / XGBoost / LightGBM 的差异主要在固定股票名单。

**Observed:** 6 completed；三类组合及重复运行已公开。完整图片：3个代表运行 × 3个面板。

[QuantConnect project ↗](https://www.quantconnect.com/project/39741543/code)

#### Frozen Top 3 + SPY control 39731655

旧版三种 ML 股票名单的等权回放，并与相同持有期 SPY 控制比较。该项目的 v2 运行与主项目有轻微执行差异。

**Observed:** 5 completed；3个 ML 运行已公开，2个 SPY 控制保留作比较。

[QuantConnect project ↗](https://www.quantconnect.com/project/39731655/code)

#### Official Factor Research Template v3 38585145

团队 V3 参考模板：因子计算、研究检验、保存仓位、平台扣费执行。用作方法与接口参照。

**Observed:** 浏览器结果列表为空；模板本身不是一项收益结果。

[QuantConnect project ↗](https://www.quantconnect.com/project/38585145/code)

#### Crypto Factor Research · diagnostics 37643139

历史加密因子研究与执行诊断。当前截图/结果不能代替另一 crypto momentum 聊天中的策略记录。

**Observed:** 8 runs：7 completed、1 runtime error；5个完成运行零订单，另有2387订单运行指标不完整；Sleepy 的运行ID未可靠核对，因此不填收益。

[QuantConnect project ↗](https://www.quantconnect.com/project/37643139/code)

### 因子覆盖与下一步

**151 清单：137项历史测试/改编匹配，14项尚未测试。** 这不是137项通过，也不是151项全部进入模型。ML 面板为41个股票特征改编 + 6个滞后 FF 控制：市场、规模、价值、盈利、投资、动量。

未测：EarningsStreak, AnnouncementReturn, MS, retConglomerate, Mom6mJunk, GrAdExp, BetaLiquidityPS, ProbInformedTrading, OrderBacklog, BrandInvest, OrderBacklogChg, AdExp, FR, PredictedFE。

#### 新增5个价格因子：含义

Mom12m：过去12个月动量。IntMom：中期动量。Mom12mOffSeason：剔除季节性部分的12个月动量。MomSeasonShort：短窗口季节性动量。VolumeTrend：成交量趋势。具体窗口、符号与构造以归档实现为准，不能自动视为论文精确复现。

优先修复缺失的 Object Store 仓位文件，再重跑9个错误模型；排查 LASSO 的0订单执行链。之后冻结参数，在未用于选择的新区间评估，并比较相同区间、相同成本下的 SPY 和冻结组合。增加交易应来自有经济含义的调仓规则。

HistGB 实际报错为初始化时缺少 positions payload；运行失败不等于模型收益失败。当前风控代码可配置止损/止盈/移动止损/最大持有期，但未在这里宣称所有参数网格都完成了平台回测。

### Public 与 Strategy Library

**10个历史运行已确认公开**，其中含重复回放。Strategy Library 的发布尝试被平台阻止：至少需要100笔 trades。三种主组合均78个 orders；orders 与 trades 不应混为一谈。未宣称已进入 Library。

本报告内嵌9张 JPEG，不依赖外部图片即可离线打开；图像按原始比例显示，未用固定高度裁切。完整面板仅覆盖3个代表运行，其余项目以审计表和平台链接呈现，未标为截图完成。

Source: QuantConnect browser results observed 2026-12-05; current source archive 2026-12-04. Screenshot identity: project + backtest + panel. Report: Barbara / Colombia-Factors.

---

## Layout

| Folder | Contents |
|---|---|
| quantconnect_archive | 11 cloud projects by ID/name, earlier optimization source and every ledger compute/rule snippet |
| factor_inventories | Both Excel tracker snapshots, CSV/JSON, OpenAssetPricing SignalDoc and coverage/blocker tables |
| results | Reports, all results/rankings, model/importance/sensitivity aggregates and historical run references |
| skills | All 35 current QC MCP skills and the preserved official Python skill tree |

Snapshot: 2026-12-04. Start with folder READMEs and quantconnect_archive/project_manifest.json.

## Runtime and evidence

Run cloud project code in QuantConnect Cloud, restoring projects separately. Licensed data and Object Store contents stay on-platform; notebook outputs were cleared. No raw market-data downloads or original_inputs datasets are included. Current source snapshots may differ from the code behind older tests. No blanket new license is asserted over third-party material; original upstream licenses are retained.

The result report contains 204 ledger rows and 175 implementation names. Rankings are evidence-review heuristics, not investment recommendations. Native completion statuses remain as recorded. The 2023–2025 interval has already been inspected.

## Sources

- https://docs.google.com/spreadsheets/d/1OVcfTiOtD9Ph7xYbWk1Gdw-u3wMj0IFZHsoxb_5lPrI/edit#gid=869903913
- https://docs.google.com/spreadsheets/d/14d5DtGH_zGNoRmdJDzRYuLM-0WTnOoAJ91GGHK0H4kU/edit
- https://openassetpricing.com/SignalDoc-Browser.html
- https://github.com/OpenSourceAP/CrossSection
- https://github.com/QuantConnect/Documentation/tree/master/skills/python
