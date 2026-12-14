# New Quant Factor Testing

The complete display report is included below directly in this README. [Download the interactive, self-contained HTML version](results/strategy_showcase.html) for image zoom and result filtering.

Colombia-Factors · QuantConnect · browser evidence 2026-12-05

## Complete strategy results report / Complete strategy results report

Complete result screenshots and short strategy summaries. The main charts show three earlier frozen portfolios; the audit below covers all 11 projects.

9 complete panel screenshots · 3 representative runs Complete panels for other runs remain pending

### Earlier returns were higher, but the tests are different

The earlier Decision Tree replay had a 2025 QC platform CAGR of  **48.584%** and a net cumulative return of  **48.370%**; the newer 2023–2025 XGBoost execution backtest had a CAGR of  **2.226%**. The former holds a fixed set of 39 assets; the latter trades saved model positions and incurs rebalancing and exit costs. The difference cannot be attributed to model quality alone.

The earlier 2025 period has already been inspected and compared, so it is not an untouched holdout. Historical stock-list formation dates have not been certified. QC detects 44 potential parameters and flags Likely Overfitting. The high-return replay remains research evidence requiring review.

01 · 2025-01-02 → 2025-12-31 · project 39741543

### Decision Tree · Frozen stocks + ETFs

Completed · Public

**QC CAGR: 48.584%** · **QC Sharpe: 1.777** · **Max drawdown: 17.0%** · **Orders: 78**

Each portfolio starts with 20 fixed stocks and 19 shared ETFs at equal weights, enters at the beginning-of-year close, and exits at the year-end close. The replay does not retrain or rebalance during the holding period and has no dynamic take-profit or stop-loss rules. Platform execution includes trading costs and corporate actions. Net cumulative return: 48.370%.

[Open original public QuantConnect results ↗](https://www.quantconnect.com/project/39741543/c291153495e9a1ce641e6ec70bc68d08)

![Decision Tree · Frozen stocks + ETFs · Complete equity and daily-return chart](results/screenshots/39741543_c291153495e9a1ce641e6ec70bc68d08_equity.jpg)

![Decision Tree · Frozen stocks + ETFs · Complete drawdown chart](results/screenshots/39741543_c291153495e9a1ce641e6ec70bc68d08_drawdown.jpg)

#### Trading summary

Entry: 2025-01-02 market-on-close.<br>Exit: 2025-12-31 market-on-close.<br>Allocation: 39 assets at equal initial weights; share rounding and cash reserves affect actual weights.<br>Benchmark: SPY.<br>Execution: minute subscriptions, raw prices, and an IB cash brokerage model.

Descriptions are based on the current archived source and displayed execution statistics. Current source is not a certification of historical code versions.

#### Holdings

Stocks: AMD, F, INTC, LUV, WBA, WDC, CRWD, WBD, SWKS, AMAT, DG, FMC, KLAC, LRCX, CVS, MU, NEM, TER, TPL, UAL

Shared ETFs: XLK, XLF, XLE, XLV, XLI, XLU, XLP, XLY, XLB, VOX, IYR, BIL, SHY, IEF, TLT, GLD, SLV, USO, PDBC.

#### Complete QC statistics

![Decision Tree · Frozen stocks + ETFs · Complete statistics panel](results/screenshots/39741543_c291153495e9a1ce641e6ec70bc68d08_statistics.jpg)

02 · 2025-01-02 → 2025-12-31 · project 39741543

### XGBoost · Frozen stocks + ETFs

Completed · Public

**QC CAGR: 30.271%** · **QC Sharpe: 1.059** · **Max drawdown: 21.4%** · **Orders: 78**

Each portfolio starts with 20 fixed stocks and 19 shared ETFs at equal weights, enters at the beginning-of-year close, and exits at the year-end close. The replay does not retrain or rebalance during the holding period and has no dynamic take-profit or stop-loss rules. Platform execution includes trading costs and corporate actions. Net cumulative return: 30.145%.

[Open original public QuantConnect results ↗](https://www.quantconnect.com/project/39741543/c6918e06f1d74d6ada75d594fb8c6eba)

![XGBoost · Frozen stocks + ETFs · Complete equity and daily-return chart](results/screenshots/39741543_c6918e06f1d74d6ada75d594fb8c6eba_equity.jpg)

![XGBoost · Frozen stocks + ETFs · Complete drawdown chart](results/screenshots/39741543_c6918e06f1d74d6ada75d594fb8c6eba_drawdown.jpg)

#### Trading summary

Entry: 2025-01-02 market-on-close.<br>Exit: 2025-12-31 market-on-close.<br>Allocation: 39 assets at equal initial weights; share rounding and cash reserves affect actual weights.<br>Benchmark: SPY.<br>Execution: minute subscriptions, raw prices, and an IB cash brokerage model.

Descriptions are based on the current archived source and displayed execution statistics. Current source is not a certification of historical code versions.

#### Holdings

Stocks: WBD, SMCI, UAL, TSLA, ENPH, INTC, CRWD, WDC, WBA, CZR, LW, ALB, AVGO, AXON, MU, DXCM, PARA, FSLR, CVS, LULU

Shared ETFs: XLK, XLF, XLE, XLV, XLI, XLU, XLP, XLY, XLB, VOX, IYR, BIL, SHY, IEF, TLT, GLD, SLV, USO, PDBC.

#### Complete QC statistics

![XGBoost · Frozen stocks + ETFs · Complete statistics panel](results/screenshots/39741543_c6918e06f1d74d6ada75d594fb8c6eba_statistics.jpg)

03 · 2025-01-02 → 2025-12-31 · project 39741543

### LightGBM · Frozen stocks + ETFs

Completed · Public

**QC CAGR: 30.806%** · **QC Sharpe: 1.025** · **Max drawdown: 22.4%** · **Orders: 78**

Each portfolio starts with 20 fixed stocks and 19 shared ETFs at equal weights, enters at the beginning-of-year close, and exits at the year-end close. The replay does not retrain or rebalance during the holding period and has no dynamic take-profit or stop-loss rules. Platform execution includes trading costs and corporate actions. Net cumulative return: 30.678%.

[Open original public QuantConnect results ↗](https://www.quantconnect.com/project/39741543/ba7b5bed19f6494cf1f3dac6b2f7e2dd)

![LightGBM · Frozen stocks + ETFs · Complete equity and daily-return chart](results/screenshots/39741543_ba7b5bed19f6494cf1f3dac6b2f7e2dd_equity.jpg)

![LightGBM · Frozen stocks + ETFs · Complete drawdown chart](results/screenshots/39741543_ba7b5bed19f6494cf1f3dac6b2f7e2dd_drawdown.jpg)

#### Trading summary

Entry: 2025-01-02 market-on-close.<br>Exit: 2025-12-31 market-on-close.<br>Allocation: 39 assets at equal initial weights; share rounding and cash reserves affect actual weights.<br>Benchmark: SPY.<br>Execution: minute subscriptions, raw prices, and an IB cash brokerage model.

Descriptions are based on the current archived source and displayed execution statistics. Current source is not a certification of historical code versions.

#### Holdings

Stocks: WBD, INTC, TSLA, ENPH, SMCI, CRWD, WDC, UAL, ALB, VST, PANW, WBA, NVDA, LW, NRG, LRCX, ON, FSLR, ADBE, CZR

Shared ETFs: XLK, XLF, XLE, XLV, XLI, XLU, XLP, XLY, XLB, VOX, IYR, BIL, SHY, IEF, TLT, GLD, SLV, USO, PDBC.

#### Complete QC statistics

![LightGBM · Frozen stocks + ETFs · Complete statistics panel](results/screenshots/39741543_ba7b5bed19f6494cf1f3dac6b2f7e2dd_statistics.jpg)

### Native run audit · Native execution results

Platform metrics are transcribed as displayed; an em dash means the value has not been reliably retrieved. Zero orders do not validate execution. Duplicate runs remain in the record but are not independent evidence of success. All Sharpe values use QC statistics or result-list conventions.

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

Crypto Sleepy Red Guanaco is excluded: it appears in the list, but its detail view previously returned the preceding run, making the ID-to-metric mapping unreliable. Crawling Magenta Alligator has 2,387 confirmed orders; unavailable return metrics are left blank rather than filled with zero.

### 11 projects: strategies and test status

#### Corrected ML grid · 2023–2025 40268808

Research saves model target positions and Cloud trades those targets. Stop-loss, take-profit, trailing-stop, and holding-period conditions are checked at each daily close, with exits at the next open. Parameters come from run settings or the manifest; current defaults cannot substitute for historical settings.

**Observed:** 13 runs: 4 completed and 9 runtime errors. All four completed runs have negative platform Sharpe ratios. Research simulations are distinct from platform execution results.

[QuantConnect project ↗](https://www.quantconnect.com/project/40268808/code)

#### OpenAP price factors · batch 1 40272767

Tests available-price-data adaptations of Mom12m, IntMom, Mom12mOffSeason, MomSeasonShort, and VolumeTrend, executing positions generated by V3 research.

**Observed:** 5 completed; all platform Sharpe ratios are negative. This does not establish that the five factors are ineffective in every market or sample.

[QuantConnect project ↗](https://www.quantconnect.com/project/40272767/code)

#### Reference V3 / initial ML audit 40268485

Preserves the template and initial ML audit research code as a reference for subsequent corrections.

**Observed:** The browser result list is empty. A research notebook does not establish that a native backtest completed.

[QuantConnect project ↗](https://www.quantconnect.com/project/40268485/code)

#### Inventory151 / FF6 / LASSO 40256072

Stock features and lagged FF6 controls enter the research model; V3 reads saved positions for execution. FF6 controls are not six cross-sectional features that directly rank all stocks.

**Observed:** 1 completed, but with zero orders and zero returns; this does not validate a tradable strategy.

[QuantConnect project ↗](https://www.quantconnect.com/project/40256072/code)

#### LASSO entry / exit risk 40256430

Minute-level execution control and an SL10 / TP20 / Trail10 variant: a 10% stop-loss, 20% take-profit, and trailing exit after a 10-percentage-point decline in position return from its peak.

**Observed:** 2 completed, both with zero orders; risk controls have not been validated through actual triggers and fills.

[QuantConnect project ↗](https://www.quantconnect.com/project/40256430/code)

#### All Factor LASSO · initial project 40255932

The initial all-factor LASSO workspace preserves source and research history. Its name does not establish coverage of the entire inventory.

**Observed:** The browser result list is empty.

[QuantConnect project ↗](https://www.quantconnect.com/project/40255932/code)

#### V3 clone / saved-position diagnostics 38981678

Contains saved-position V3 execution, frozen-list diagnostics, and a high-return Tree run. The name Monthly Walk Forward alone does not establish that monthly training actually occurred.

**Observed:** 4 completed: one high-return run is public, but its training process and dates require reconciliation with historical code; two execution runs have negative Sharpe ratios and one has zero orders.

[QuantConnect project ↗](https://www.quantconnect.com/project/38981678/code)

#### Frozen ML portfolios · 2025 39741543

20 fixed stocks plus 19 shared ETFs, initially equal-weighted; enter at the close on 2025-01-02 and exit at the close on 2025-12-31, without retraining or rebalancing in between. DT, XGBoost, and LightGBM primarily differ in their fixed stock lists.

**Observed:** 6 completed; the three portfolio types and duplicate runs are public. Complete screenshots cover three representative runs with three panels each.

[QuantConnect project ↗](https://www.quantconnect.com/project/39741543/code)

#### Frozen Top 3 + SPY control 39731655

Equal-weight replays of the three earlier ML stock lists, compared with SPY over the same holding period. This project's v2 runs have minor execution differences from the main project.

**Observed:** 5 completed; three ML runs are public and two SPY controls are retained for comparison.

[QuantConnect project ↗](https://www.quantconnect.com/project/39731655/code)

#### Official Factor Research Template v3 38585145

The team's V3 reference template covers factor calculation, research checks, saved positions, and platform execution after costs. It serves as a methodology and interface reference.

**Observed:** The browser result list is empty; the template itself is not a return result.

[QuantConnect project ↗](https://www.quantconnect.com/project/38585145/code)

#### Crypto Factor Research · diagnostics 37643139

Historical crypto-factor research and execution diagnostics. These screenshots and results do not replace the strategy records from the separate crypto momentum conversation.

**Observed:** 8 runs: 7 completed and 1 runtime error. Five completed runs have zero orders; a 2,387-order run has incomplete metrics. Sleepy's run ID has not been reliably reconciled, so its returns are not reported.

[QuantConnect project ↗](https://www.quantconnect.com/project/37643139/code)

### Factor coverage and next steps

**Inventory of 151: 137 historical test/adaptation matches and 14 not yet tested.** These are not 137 passes, and not all 151 inputs enter the model. The ML panel contains 41 stock-feature adaptations plus six lagged FF controls: market, size, value, profitability, investment, and momentum.

Not yet tested: EarningsStreak, AnnouncementReturn, MS, retConglomerate, Mom6mJunk, GrAdExp, BetaLiquidityPS, ProbInformedTrading, OrderBacklog, BrandInvest, OrderBacklogChg, AdExp, FR, PredictedFE.

#### Definitions of the five added price factors

Mom12m: prior 12-month momentum. IntMom: intermediate-term momentum. Mom12mOffSeason: 12-month momentum excluding the seasonal component. MomSeasonShort: short-window seasonal momentum. VolumeTrend: trading-volume trend. Exact windows, signs, and construction follow the archived implementations; they are not automatically exact paper replications.

First restore missing Object Store position files and rerun the nine failed model runs, then investigate the zero-order LASSO execution pipeline. Next freeze parameters and evaluate on a new period not used for selection, comparing SPY and frozen portfolios over the same dates and with consistent costs. Additional trades should come from economically motivated rebalancing rules.

The observed HistGB error was a missing positions payload at initialization. An execution failure is not evidence of poor model returns. Current risk-control code supports configurable stop-loss, take-profit, trailing-stop, and maximum holding periods; this report does not claim that every parameter grid completed platform backtesting.

### Public visibility and Strategy Library

**10 historical runs are confirmed public**, including duplicate replays. The platform blocked the Strategy Library publication attempt because it requires at least 100 trades. Each main portfolio has 78 orders; orders and trades are different measures. No Strategy Library publication is claimed.

The HTML report embeds nine JPEGs for offline viewing without external image dependencies. Images preserve their aspect ratios and are not cropped to fixed heights. Complete panels cover only three representative runs; other projects have audit-table entries and platform links and are not marked as screenshot-complete.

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
