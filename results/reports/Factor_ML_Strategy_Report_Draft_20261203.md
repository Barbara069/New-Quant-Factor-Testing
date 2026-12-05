# Factor Selection, Machine Learning and Trading Strategy

Research report draft | Barbara Bai | December 3, 2026 | QuantConnect V3

Executive conclusion. Ridge remains the validation-selected reference, with eight stock signals and six lagged Fama–French/momentum state controls. Its 2023–2025 research CAGR is 2.89%, versus substantially higher returns in the earlier fixed 2025 stock/ETF portfolio. These are different strategies and samples. Current evidence does not establish reliable alpha; predictive feature importance is small and parameter robustness is weak.

## 1. Research question and connection to earlier projects

Can a broad factor inventory improve next-month stock rankings and produce a tradable portfolio after costs? Following the crypto momentum project, separate signal formation, portfolio weighting, holding/exit rules and robustness. Following the S&P 500 Milestone 5 report, separate stock selection from allocation, compare transparent controls, disclose decision variables and constraints, and report parameter sensitivity rather than only the winner.

The earlier Milestone5_Report.pdf compares seven selectors under equal weighting and Gurobi, with fifteen sensitivity families. Its Decision Tree equal-weight portfolio returned 48.57% in 2025. The recorded QuantConnect CAGR is 48.584%; total return and CAGR differ slightly. The present experiment uses a different universe, forecast horizon, rolling training and portfolio rules. The earlier optimization and crypto findings are structural references, not new performance evidence for this model.

## 2. Data, inventory and time design

| Item | Implemented scope |
| --- | --- |
| Predictor inventory | 151 candidate inventory signals; 41 available QC adaptations in this ML dataset. |
| Controls | Six lagged states: FF market, SMB, HML, RMW, CMA and momentum; FF5 plus momentum, not six accounting characteristics. |
| Universe | Historical GP/coverage-eligible targets, not a certified full point-in-time S&P 500 constituent history. |
| Model selection | Four chronological validation years: 2019–2022; up to 48 prior months; completed labels strictly before each signal. |
| Evaluation | 2023–2025, 36 monthly forecast groups and 752 daily research sessions. Already inspected; not a pristine future holdout. |
| Preprocessing | Training-only median imputation and scaling. Available added inventory signals ranked within eligible monthly cross-sections. |
| Fitting | Quarterly model refits with monthly forecasts. Hyperparameters and stable subsets selected before 2023. |

Coverage must not be confused with performance. The separate December 1 OpenAP audit matched 140 of 212 Predictor entries to historical Excel test/adaptation evidence; five additional price signals were screened, leaving 67 unmatched/unimplemented. The 110 inventory items absent from this particular ML input panel are not necessarily historically untested. Missing inputs are not zero-valued signals.

Disclosure/availability dates, numeric revisions, historical membership, delisting handling and exact OpenAP definitions require independent provenance checks. A temporal truncation check validates code dependence on future rows; it does not certify vendor point-in-time vintages.

## 3. Models and selection protocol

The registered grid includes OLS, Ridge, LASSO, Elastic Net, PCR, PLS, Random Forest, Extra Trees, histogram gradient boosting, XGBoost, LightGBM and MLP, plus a constant-prediction Dummy control. There are 83 hyperparameter configurations and 332 annual-fold fits at the initial grid stage. This is a broad representative comparison, not every possible ML method or a global search.

Hyperparameters maximize mean validation monthly Spearman IC. Each model is then evaluated with all inputs and its stable subset, giving 26 variants. Trading parameters are chosen separately using pre-2023 performance under 5 bps per-side cost stress, prioritizing positive years and median-year Sharpe minus half its inter-year standard deviation. This two-stage selection is transparent but not fully nested: feature screening and trading calibration reuse validation years.

## 4. Feature importance: what it means and what is retained

Permutation importance = baseline validation monthly rank IC minus IC after shuffling one feature across stocks within each signal month. Positive values mean the model relied on that feature for ranking in validation. The same calculation is applied across model families. It is not a regression coefficient, portfolio allocation, percentage of P&L, causal effect or standalone factor alpha.

A stock feature is retained only when mean importance is positive and the contribution is positive in at least three of four annual validation folds; at most twenty qualify. The current implementation uses one permutation per feature per fold. Positive-fold counts are stability diagnostics, not statistical significance; repeated shuffles and block-bootstrap uncertainty remain future work.

| Ridge feature | Mean IC drop | Positive years | Decision |
| --- | --- | --- | --- |
| MomSeason06YrPlus | 0.004503 | 4/4 | Retained |
| MomOffSeason | 0.002765 | 3/4 | Retained |
| ShareIss1Y | 0.001748 | 3/4 | Retained |
| OperProfRD | 0.001380 | 3/4 | Retained |
| NetDebtPrice | 0.000731 | 1/4 | Excluded: stability |
| CBOperProf | 0.000659 | 3/4 | Retained |
| STreversal | 0.000630 | 2/4 | Excluded: stability |
| IntanSP | 0.000540 | 3/4 | Retained |
| EquityDuration | 0.000538 | 3/4 | Retained |
| VolSD | 0.000397 | 3/4 | Retained |
| IntanBM | 0.000305 | 2/4 | Excluded: stability |
| MomSeason11YrPlus | 0.000205 | 2/4 | Excluded: stability |
| ShortInterest | 0.000136 | 2/4 | Excluded: stability |
| MomOffSeason06YrPlus | 0.000125 | 2/4 | Excluded: stability |
| MomOffSeason11YrPlus | 0.000111 | 2/4 | Excluded: stability |

The eight retained stock signals are MomSeason06YrPlus (return seasonality years 6–10), MomOffSeason (off-season returns), ShareIss1Y (one-year share issuance), OperProfRD (R&D-adjusted operating profitability), CBOperProf (cash-based operating profitability), IntanSP (intangible-return signal using sales-to-price), EquityDuration and VolSD (volume variance). These names describe QC adaptations; they do not certify exact source-paper replication.

NetDebtPrice is a useful counterexample: its average IC drop is about 0.000731, larger than several retained features, but only one validation year is positive. Importance alone is insufficient. Ridge shrinks coefficients but generally does not make them exactly zero; this explicit stability rule performs the screening.

FF states are constant across stocks in a given month, so within-month permutation cannot measure their value. A zero score here must not be read as proof that the FF controls are useless. For a linear additive Ridge model, a common monthly state shifts every stock prediction equally and cannot directly change same-month rankings at fixed fitted stock coefficients; interactions or regime-dependent coefficients are needed for direct conditional ranking effects. Proper assessment requires re-estimated FF ablations using time blocks.

| Cross-model candidate | Retained models / 12 | Interpretation |
| --- | --- | --- |
| ShareIss1Y | 10/12 | Validation consensus; correlated models, not independent votes |
| MomSeason06YrPlus | 9/12 | Validation consensus; correlated models, not independent votes |
| VolSD | 9/12 | Validation consensus; correlated models, not independent votes |
| IntanBM | 8/12 | Validation consensus; correlated models, not independent votes |
| OperProfRD | 7/12 | Validation consensus; correlated models, not independent votes |
| STreversal | 7/12 | Validation consensus; correlated models, not independent votes |
| EquityDuration | 7/12 | Validation consensus; correlated models, not independent votes |
| ShortInterest | 6/12 | Validation consensus; correlated models, not independent votes |
| Investment | 6/12 | Validation consensus; correlated models, not independent votes |

Correlated signals can substitute for one another and dilute individual permutation scores. Follow-up grouped ablations should examine momentum/seasonality, issuance/investment, profitability/intangibles and liquidity together. Post-LASSO attribution of portfolio returns is a separate evaluation task from predictive feature selection.

## 5. Executable strategy and risk rules

| Stage | Validation-selected Ridge rule |
| --- | --- |
| Forecast | Quarterly refit; predict monthly cross-sectional next-month return ranks. |
| Entry | 09:00 ET rank eligible stocks; 09:05 submit targets for the market open on scheduled rebalance dates. |
| Selection | Long-only top 20% of forecast ranks. |
| Weights | Inverse trailing 63-session volatility, normalized to gross target 1.0; native algorithm retains 2% cash sizing buffer. No new optimizer or per-name cap is claimed. |
| Rebalance / maximum holding | Every three months; maximum 63 trading sessions. |
| Take profit | 20% gain from risk reference; close-based trigger, exit next open. |
| Trailing exit | 10 percentage-point decline from peak favorable return, not 10% of the peak price. |
| Fixed stop loss | Disabled in selected Ridge setting; zero disables a rule. |
| Execution limitations | No guaranteed threshold fill. Risk reference resets at rebalance. No reentry until next rebalance. Cash and exposure can change after exits. |

Portfolio weights are decision variables implied by the ranking and inverse-volatility rule, not by Gurobi. For selected stocks, w_i is proportional to 1/sigma_i. Long-short alternatives split a fixed gross budget across top and bottom groups. Position concentration, sector limits, borrow availability and short feasibility need separate confirmation before adopting such alternatives.

## 6. Model results under the current research convention

The table reports the saved family-specific validation-selected policy/rules, evaluated during 2023–2025 with 5 bps per-side traded-notional stress. Sharpe uses a zero risk-free reference. These are research-simulator results, not verified native LEAN costed backtest statistics. Model-specific allocation/risk settings differ, so the comparison combines stock selection and trading design.

| Model | Stock signals | Test IC | CAGR | Volatility | Sharpe | Max DD |
| --- | --- | --- | --- | --- | --- | --- |
| Dummy | Constant | - | 0.00% | 0.00% | 0.000 | 0.00% |
| ElasticNet | 12 | -0.0012 | -0.39% | 6.31% | -0.030 | -8.43% |
| ExtraTrees | 14 | -0.0004 | -0.22% | 3.30% | -0.051 | -6.65% |
| HistGB | 17 | 0.0197 | 0.93% | 11.84% | 0.137 | -20.22% |
| Lasso | 7 | -0.0125 | 0.60% | 9.13% | 0.112 | -11.50% |
| LightGBM | 16 | 0.0151 | 0.54% | 8.70% | 0.106 | -13.29% |
| MLP | 20 | -0.0097 | -0.72% | 9.32% | -0.031 | -18.17% |
| OLS | 13 | 0.0152 | 4.23% | 9.04% | 0.503 | -10.85% |
| PCR | 14 | 0.0082 | 0.41% | 3.33% | 0.139 | -4.53% |
| PLS | 9 | 0.0225 | 3.69% | 8.64% | 0.463 | -10.29% |
| RandomForest | 41 | 0.0079 | -0.51% | 3.10% | -0.150 | -5.33% |
| Ridge | 8 | 0.0108 | 2.89% | 9.38% | 0.351 | -12.08% |
| XGBoost | 41 | -0.0017 | 1.81% | 8.70% | 0.250 | -12.02% |

Ridge had the highest saved full-input validation IC (0.01573), while OLS has the highest observed test CAGR among the displayed family selections (4.23%). This does not authorize switching to OLS after inspecting the test. Dummy remains cash because constant forecasts do not produce a meaningful rank signal. A standardized common-allocation table and aligned benchmark remain needed to isolate selection quality.

## 7. Sensitivity: the distribution, not only the maximum

Each variant has 7,776 registered configurations: quantile 10/20/30%; equal/inverse-vol weights; 1/3-month rebalance; 21/63-session maximum holding; long-only/long-short; stop loss 0/5/10%; take profit 0/10/20%; trailing 0/5/10 percentage points; gross 0.5/1.0. Across 26 variants and validation/test periods this gives 404,352 evaluated records, not 404,352 independent experiments. Cost stress comparisons use 0/5/10 bps; they do not replace native brokerage fees.

| Ridge stable subset | Validation | 2023–2025 test |
| --- | --- | --- |
| Configurations | 7776 | 7776 |
| Median CAGR | 4.41% | -0.13% |
| CAGR 10th percentile | -0.23% | -1.61% |
| CAGR 90th percentile | 15.49% | 5.74% |
| Positive CAGR share | 86.60% | 47.13% |
| Worst observed drawdown | -38.44% | -20.84% |

One-parameter slices below hold every other selected setting fixed, including 5 bps stress. They describe already-viewed test sensitivity and must not be used to claim new out-of-sample parameter choices.

| Parameter | Value | CAGR | Sharpe | Max DD |
| --- | --- | --- | --- | --- |
| stop_loss | 0 | 2.89% | 0.351 | -12.08% |
| stop_loss | 0.05 | -0.37% | -0.011 | -12.72% |
| stop_loss | 0.1 | 2.89% | 0.351 | -12.08% |
| take_profit | 0 | 3.18% | 0.366 | -12.16% |
| take_profit | 0.1 | 0.92% | 0.151 | -12.52% |
| take_profit | 0.2 | 2.89% | 0.351 | -12.08% |
| trailing | 0 | 10.44% | 0.812 | -16.25% |
| trailing | 0.05 | -1.57% | -0.220 | -11.39% |
| trailing | 0.1 | 2.89% | 0.351 | -12.08% |
| quantile | 0.1 | 3.19% | 0.372 | -12.49% |
| quantile | 0.2 | 2.89% | 0.351 | -12.08% |
| quantile | 0.3 | 2.84% | 0.355 | -12.63% |
| rebalance_months | 1 | 8.46% | 0.727 | -14.16% |
| rebalance_months | 3 | 2.89% | 0.351 | -12.08% |
| max_hold_sessions | 21 | -0.55% | -0.028 | -16.07% |
| max_hold_sessions | 63 | 2.89% | 0.351 | -12.08% |
| gross | 0.5 | 1.51% | 0.342 | -6.13% |
| gross | 1 | 2.89% | 0.351 | -12.08% |

Trading-rule diagnosis: disabling trailing exits raises CAGR from 2.89% to 10.44% but increases drawdown from 12.08% to 16.25%. Monthly rather than quarterly rebalance produces 8.46% CAGR and 14.16% drawdown in this conditional slice. A 5% fixed stop produces -0.37% CAGR. These results support further causal execution/P&L analysis; they do not establish a universally superior stop or rebalance rule.

Low returns are therefore partly sensitive to cash after exits and holding/rebalance choices, while the near-zero median grid return and weak IC indicate that portfolio rules alone are not the entire issue. Exposure-time, exit-reason counts and turnover/cost attribution have not yet been added, so no numerical percentage of the performance gap is assigned to each mechanism.

## 8. Why earlier returns were higher

| Comparison dimension | Earlier frozen stock/ETF project | Current ML experiment |
| --- | --- | --- |
| Recorded results | 2025 DT CAGR 48.584%; XGBoost 30.271%; LightGBM 30.806% | 2023–2025 Ridge research CAGR 2.889% under 5 bps stress |
| Portfolio | 20 fixed selected stocks plus 19 ETFs | Dynamic eligible stock ranks; no same ETF allocation overlay |
| Training / horizon | Formation stock list, buy-and-hold during 2025; source M5 describes annual labels | Rolling 48 months, quarterly refits, monthly labels |
| Trading | Buy at start and hold to year end | Quarterly rebalance, profit/holding/trailing exits; cash after exits |
| Costs and measurement | Native platform summaries; separate report conventions | Research simulator cost stress and zero-RF Sharpe |
| Inference | Higher historical result under its own design | Not a matched attribution experiment |

A fair reconciliation must first replay the old stock list and ETF allocation during the same dates with the same benchmark/cost convention, then change one element at a time: annual versus monthly targets, dynamic versus frozen selection, ETF overlay, weighting, exits and exposure. The original report documents dated selection; execution code alone cannot prove or disprove upstream look-ahead bias.

## 9. V3 factor evaluation and unfinished work

The V3 screen separates rank IC, long-short factor returns, alpha relative to existing factors/buy-and-hold, and Spearman redundancy. Official factor_research.py was retained in the additional price batch; its main algorithm only adds a positions-key selector. Source signs were fixed before results, and negative best-window alpha must not be advertised as positive economic alpha.

The five new price tests—Mom12m, IntMom, Mom12mOffSeason, MomSeasonShort and VolumeTrend—did not pass all four screens. They use a historical coverage universe and disclosed adaptations, including IntMom equal weighting instead of the original value weighting and modified availability/exchange/trimming assumptions. Six t-stat columns were written to Excel rows 201–205. Native backtests were submitted on December 1; this report has not received or verified their completion results.

Remaining work: original-input verification for the 67 unmatched OpenAP factors; fully nested feature-selection validation; repeated/grouped permutation and time-block FF ablation; matched old-versus-new attribution; benchmark/active-return and FF regression tables under common conventions; native execution confirmation; untouched forward evaluation. Do not carry a reported winning parameter combination into production as if selected independently.

## 10. Reproducibility, sources and acceptance checks

QuantConnect project: https://www.quantconnect.com/project/40268808/code . Added feature_importance_viewer.py; research.ipynb zero-based cell 8 displays rankings, consensus and heatmap. Cell 10 calculates sensitivity diagnostics. Ranking assertions verified that retained stock factors have positive mean importance and at least three positive validation folds. Existing strategies and selected parameters were not changed.

Own project sources: ml_grid.py (model grids, validation, permutation selection); trading_sensitivity.py (execution and grids); strategy_exports.py (payloads and V3 screen); results_viewer.py; run_experiment.py. Saved research aggregates were read in QuantConnect on December 3. No raw market observations are included in this report.

Reference report read: Milestone5_Report.pdf, November 18, 2026, pages 1–3; https://chatgpt.com/library?file_id=libfile_ab31e8f53a6c81919daab5820f2c69f5&account_id=personal . Crypto momentum report structure was retrieved from the named prior conversation; paper statistics are not independently reproduced here. Latest recorded audit: https://docs.google.com/spreadsheets/d/14d5DtGH_zGNoRmdJDzRYuLM-0WTnOoAJ91GGHK0H4kU/edit#gid=20261201 .

Draft status: completed feature-importance display and saved aggregate comparison/sensitivity analysis; exact source replication, benchmark reconciliation, attribution and native-run verification remain outstanding. This report makes no live-trading or validated-alpha claim.

## 11. Complete tested-factor inventory and ranking method

Added December 3, 2026 from a fresh read of Factor Test History Sheet1 A1:W250 and the OpenAP coverage sheet. The source contains 204 named ledger records and 175 distinct implementation names, including reruns and five composite/ML implementations. These are named implementations, not necessarily 175 independent economic hypotheses. Every source record is preserved in Appendix C; each distinct implementation is explained in Appendix B. The main ranking uses the physically last recorded row for each exact name, ignoring text after a vertical-bar name delimiter; it never chooses the best historical t-stat. Related but differently named constructions remain separate.

Goodness is defined here as priority for further evidence review, not expected investment return or trading approval. Primary ordering: tier A = signed full-period return t >= 2 AND alpha t >= 2; B = both signed t-statistics positive but not both >= 2; C = positive return t but nonpositive alpha t; D = nonpositive return t; U = missing either full-period return or alpha t. Within tiers, order by the smaller of return/alpha t, then alpha t, then return t, then name. The threshold 2 is a transparent descriptive heuristic, not a reimplementation of the V3 gates, a multiple-testing adjustment, or a certified significance test.

Do not reverse a factor after observing a negative t-statistic. A negative alpha is not positive alpha even when the absolute statistic is large. Best-window t-statistics are not used in the ranking because searching windows selects favorable observations. Native cost/benchmark outcomes, sample length, construction fidelity, stale revisions and data issues remain decision constraints shown in the detail entries. A high rank cannot override them. In particular, RD has a recorded after-cost comparison below target buy-and-hold; the commodity-pressure record discloses concentration/data concerns.

Three ranking groups prevent ETF timing strategies and ML composites from being presented as comparable stock characteristics. Even within each group, different dates, stock universes, regression benchmark factor sets and V3 dataset vintages make ranks provisional. No new model or factor tests were run for this appendix; it summarizes existing recorded evidence. The U category does not imply failure: it means insufficient recorded evidence for this ordering.

| Group | Distinct implementations | Rankable | Missing full return/alpha |
| --- | --- | --- | --- |
| Stock factors and stock-selection implementations | 149 | 148 | 1 |
| ETF, calendar and cross-asset strategies | 21 | 21 | 0 |
| Composite and ML strategies | 5 | 5 | 0 |

## 11.1 Ranked: Stock factors and stock-selection implementations

| Rank | Implementation | Tier | Full return t | Full alpha t | Full IC t | Latest sheet row |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | price_momentum_off_season_6y_10y | A | 3.317 | 3.549 | 3.604 | 155 |
| 2 | fundamental_organizational_capital | A | 2.657 | 2.593 | -0.637 | 169 |
| 3 | fundamental_composite_equity_issuance_5y | A | 2.493 | 2.467 | 0.054 | 46 |
| 4 | fundamental_rd_to_market_value | A | 3.436 | 2.410 | 2.469 | 39 |
| 5 | fundamental_share_issuance_5y | A | 3.151 | 2.242 | 0.603 | 141 |
| 6 | fundamental_cash_based_operating_profitability | A | 2.177 | 3.055 | 0.302 | 33 |
| 7 | fundamental_book_equity_growth | A | 2.149 | 3.735 | 0.762 | 102 |
| 8 | fundamental_net_operating_assets | B | 3.228 | 1.863 | 1.000 | 91 |
| 9 | fundamental_deferred_revenue_change_to_assets | B | 2.524 | 1.702 | 0.975 | 45 |
| 10 | fundamental_share_repurchase | B | 2.602 | 1.682 | 0.209 | 130 |
| 11 | fundamental_change_net_noncurrent_operating_assets | B | 2.173 | 1.649 | 0.594 | 104 |
| 12 | fundamental_operating_profitability_rd_adjusted | B | 1.561 | 2.710 | -0.127 | 40 |
| 13 | fundamental_payout_yield | B | 1.907 | 1.479 | 1.831 | 114 |
| 14 | delequ_spy_annual_quintiles | B | 1.477 | 1.671 | 0.728 | 50 |
| 15 | fundamental_real_dirty_surplus | B | 1.591 | 1.441 | -0.188 | 153 |
| 16 | fundamental_net_equity_financing | B | 1.827 | 1.399 | -0.135 | 116 |
| 17 | fundamental_revenue_growth_rank | B | 1.600 | 1.356 | 0.754 | 127 |
| 18 | piotroski_fscore_spy | B | 1.266 | 1.457 | -0.154 | 76 |
| 19 | liquidity_volume_to_market_value | B | 1.241 | 2.943 | -2.532 | 133 |
| 20 | MomSeason11YrPlus | B | 2.348 | 1.204 | 1.707 | 195 |
| 21 | shorting_flows_spy | B | 2.062 | 1.199 | 0.207 | 72 |
| 22 | price_log_share_price | B | 1.169 | 1.195 | 4.867 | 166 |
| 23 | amihud_illiquidity_spy | B | 1.123 | 1.463 | 5.737 | 69 |
| 24 | DelCOA | B | 1.115 | 2.846 | 0.359 | 186 |
| 25 | fundamental_enterprise_book_to_market | B | 1.345 | 1.114 | -0.903 | 112 |
| 26 | fundamental_net_payout_yield | B | 2.142 | 1.097 | 2.363 | 121 |
| 27 | VolumeTrend | B | 1.085 | 1.094 | -0.936 | 205 |
| 28 | fundamental_total_accruals | B | 1.063 | 1.606 | 0.012 | 97 |
| 29 | fundamental_change_long_term_investment | B | 1.046 | 1.392 | -0.223 | 117 |
| 30 | fundamental_change_net_financial_assets | B | 1.620 | 0.979 | 0.224 | 98 |
| 31 | price_long_run_reversal_13m_36m | B | 0.965 | 1.602 | 1.205 | 163 |
| 32 | fundamental_taxable_income_to_income | B | 1.061 | 0.948 | 1.903 | 115 |
| 33 | fundamental_capex_growth_three_year | B | 0.929 | 2.109 | 1.018 | 107 |
| 34 | fundamental_cash_productivity | B | 0.996 | 0.927 | 1.287 | 44 |
| 35 | liquidity_zero_trade_days_1m | B | 0.895 | 1.890 | -1.537 | 134 |
| 36 | price_momentum_off_season_11y_15y | B | 1.199 | 0.859 | 1.027 | 176 |
| 37 | fundamental_net_external_financing | B | 1.730 | 0.849 | -0.299 | 100 |
| 38 | short_interest_finra_spy_quintiles | B | 0.848 | 2.263 | -1.577 | 5 |
| 39 | fundamental_net_debt_to_price | B | 1.228 | 0.847 | -2.338 | 125 |
| 40 | fundamental_percent_total_accruals | B | 0.839 | 1.351 | 0.159 | 120 |
| 41 | fundamental_intangible_return_earnings | B | 0.764 | 1.385 | 1.227 | 144 |
| 42 | liquidity_dollar_volume_lag2 | B | 0.759 | 2.240 | 3.866 | 167 |
| 43 | DelFINL | B | 0.881 | 0.746 | 0.551 | 189 |
| 44 | dividend_month_premium_spy | B | 0.734 | 1.035 | 1.671 | 90 |
| 45 | price_delay_r2 | B | 0.734 | 0.792 | -0.864 | 161 |
| 46 | price_momentum_season_16y_20y | B | 1.829 | 0.711 | 1.843 | 156 |
| 47 | sloan_accruals_spy | B | 0.703 | 0.924 | -0.245 | 70 |
| 48 | price_momentum_reversal | B | 0.684 | 0.742 | 0.302 | 137 |
| 49 | fundamental_book_to_market_stattman | B | 0.657 | 0.869 | 1.696 | 126 |
| 50 | fundamental_change_net_working_capital | B | 0.832 | 0.636 | 1.213 | 108 |
| 51 | technical_mr_reversal_13m_18m | B | 0.975 | 0.589 | 0.636 | 25 |
| 52 | fundamental_abnormal_accruals | B | 1.238 | 0.577 | 0.148 | 149 |
| 53 | AssetGrowth | B | 0.603 | 0.556 | 0.015 | 188 |
| 54 | fundamental_capex_growth_two_year | B | 0.463 | 0.938 | -0.080 | 106 |
| 55 | fundamental_revenue_surprise | B | 0.461 | 0.780 | 0.712 | 37 |
| 56 | liquidity_zero_trade_days_12m | B | 0.418 | 2.283 | -2.013 | 136 |
| 57 | fundamental_earnings_surprise_big_firms | B | 0.390 | 0.743 | 0.781 | 148 |
| 58 | fundamental_earnings_consistency | B | 1.519 | 0.367 | 0.371 | 123 |
| 59 | fundamental_cash_flow_to_market | B | 1.535 | 0.339 | 2.471 | 118 |
| 60 | fundamental_gross_profits_to_assets | B | 0.322 | 0.630 | 0.096 | 29 |
| 61 | price_coskewness_monthly_60m | B | 0.309 | 1.845 | -0.345 | 175 |
| 62 | fundamental_operating_cash_flow_to_price | B | 0.521 | 0.279 | 1.627 | 122 |
| 63 | fundamental_investment_to_revenue_vs_own_mean | B | 0.734 | 0.259 | -0.063 | 34 |
| 64 | momseason_06_10y_spy_monthly_deciles | B | 0.426 | 0.241 | -0.158 | 48 |
| 65 | price_log_market_value | B | 0.221 | 1.674 | 5.358 | 165 |
| 66 | fundamental_long_term_operating_asset_growth | B | 0.483 | 0.184 | 0.134 | 128 |
| 67 | fundamental_sales_to_price | B | 1.071 | 0.178 | 3.390 | 43 |
| 68 | fundamental_percent_operating_accruals | B | 0.136 | 0.548 | 1.761 | 119 |
| 69 | price_dividend_yield_expected_class | B | 0.127 | 1.353 | 2.077 | 152 |
| 70 | fundamental_market_leverage | B | 0.127 | 0.800 | 3.155 | 113 |
| 71 | fundamental_tangibility | B | 2.361 | 0.126 | -0.060 | 131 |
| 72 | fundamental_net_debt_financing | B | 0.129 | 0.103 | -0.169 | 95 |
| 73 | liquidity_zero_trade_days_6m | B | 0.082 | 1.522 | -1.531 | 135 |
| 74 | price_trend_factor | B | 0.273 | 0.077 | 0.709 | 147 |
| 75 | fundamental_earnings_surprise_sue | B | 0.051 | 0.594 | 2.228 | 36 |
| 76 | fundamental_intangible_return_sales | B | 0.531 | 0.031 | 2.094 | 145 |
| 77 | tsmom_12m_sp1500 | B | 0.024 | 0.351 | -2.560 | 3 |
| 78 | fundamental_book_leverage | B | 0.018 | 0.088 | -0.739 | 103 |
| 79 | fundamental_inventory_growth | B | 0.003 | 0.628 | 1.442 | 151 |
| 80 | streversal_spy_monthly_deciles | C | 1.099 | -0.002 | 0.372 | 47 |
| 81 | momoffseason_2_5y_spy_monthly_deciles | C | 0.234 | -0.063 | -0.064 | 51 |
| 82 | CompositeDebtIssuance | C | 0.859 | -0.069 | -0.205 | 187 |
| 83 | within_industry_reversal_spy | C | 0.184 | -0.116 | 0.485 | 84 |
| 84 | InvestPPEInv | C | 0.079 | -0.120 | -1.217 | 190 |
| 85 | ShareIss1Y | C | 1.873 | -0.177 | 0.258 | 191 |
| 86 | price_residual_momentum_ff3 | C | 0.752 | -0.209 | 0.452 | 150 |
| 87 | fundamental_enterprise_multiple | C | 0.381 | -0.280 | 1.774 | 96 |
| 88 | fundamental_leverage_component_book_to_market | C | 0.816 | -0.382 | -2.604 | 111 |
| 89 | price_beta_vix_change | C | 0.586 | -0.386 | -0.957 | 159 |
| 90 | fundamental_rd_ability | C | 1.189 | -0.402 | 0.775 | 172 |
| 91 | fundamental_cash_to_assets_quarterly | C | 0.294 | -0.463 | -0.339 | 57 |
| 92 | technical_bid_ask_spread_cs | C | 1.461 | -0.491 | 0.062 | 28 |
| 93 | fundamental_return_on_assets_quarterly | C | 0.027 | -0.494 | -0.449 | 92 |
| 94 | fundamental_intangible_return_cfp | C | 0.373 | -0.537 | 2.232 | 54 |
| 95 | fundamental_debt_issuance | C | 0.429 | -0.764 | 0.330 | 94 |
| 96 | price_firm_age_momentum | C | 0.189 | -0.952 | -1.160 | 140 |
| 97 | price_beta_tail_risk | C | 0.973 | -0.966 | 0.374 | 174 |
| 98 | price_industry_momentum | C | 0.569 | -1.181 | -0.022 | 139 |
| 99 | MomSeasonShort | C | 0.530 | -1.267 | -0.262 | 204 |
| 100 | price_beta_equal_weighted_market_60m | C | 0.905 | -1.403 | -0.178 | 173 |
| 101 | price_coskewness_daily_12m | C | 0.411 | -2.012 | -1.136 | 170 |
| 102 | Mom12mOffSeason | C | 0.467 | -2.319 | -2.440 | 203 |
| 103 | IntMom | C | 0.107 | -2.493 | -1.505 | 202 |
| 104 | Mom12m | C | 0.297 | -3.042 | -2.937 | 201 |
| 105 | fundamental_inventory_change_to_assets | D | -0.030 | 0.591 | 0.158 | 56 |
| 106 | fundamental_book_to_december_market | D | -0.076 | 0.234 | 1.266 | 99 |
| 107 | fundamental_assets_to_market | D | -0.103 | 0.429 | 2.814 | 101 |
| 108 | hiring_rate_spy | D | -0.111 | 1.742 | -0.452 | 74 |
| 109 | fundamental_earnings_increase_streak | D | -0.116 | -0.106 | 1.058 | 58 |
| 110 | dNoa | D | -0.194 | 0.432 | 0.458 | 185 |
| 111 | fundamental_change_current_operating_liabilities | D | -0.201 | 1.069 | -0.004 | 110 |
| 112 | technical_return_skew_1m | D | -0.361 | -0.008 | 1.046 | 26 |
| 113 | fundamental_real_estate_share_industry_adjusted | D | -0.230 | -0.375 | 0.320 | 143 |
| 114 | price_momentum_off_season_16y_20y | D | -0.384 | 0.540 | 1.086 | 162 |
| 115 | chtax_spy_quarterly_deciles | D | -0.211 | -0.391 | 0.043 | 49 |
| 116 | fundamental_efficient_frontier | D | -0.387 | -0.420 | 0.834 | 154 |
| 117 | fundamental_sales_growth_minus_overhead_growth | D | -0.343 | -0.428 | -0.287 | 41 |
| 118 | price_idiosyncratic_skewness_ff3_1m | D | -0.448 | -0.053 | 1.723 | 158 |
| 119 | fundamental_operating_profits_to_equity | D | -0.454 | 0.567 | -0.076 | 32 |
| 120 | technical_mom_6m | D | -0.474 | 0.239 | 0.615 | 20 |
| 121 | operating_leverage_spy | D | -0.547 | 0.788 | -0.063 | 73 |
| 122 | fundamental_cash_flow_to_price_variance | D | -0.586 | 0.956 | -1.277 | 124 |
| 123 | technical_volume_sd_36m | D | -0.600 | 0.759 | 0.426 | 27 |
| 124 | liquidity_turnover_volatility_36m | D | -0.722 | -0.208 | 0.243 | 160 |
| 125 | IndRetBig_SPY_FF48_monthly | D | -0.866 | -0.297 | -2.375 | 183 |
| 126 | fundamental_capex_change_industry_adjusted | D | -0.162 | -0.874 | -0.195 | 142 |
| 127 | price_momentum_seasonality | D | -0.590 | -0.896 | -1.189 | 132 |
| 128 | price_momentum_volume | D | -0.202 | -0.962 | 0.431 | 138 |
| 129 | fundamental_change_asset_turnover | D | -0.340 | -0.977 | -0.454 | 105 |
| 130 | fundamental_unexpected_rd_increase | D | -0.054 | -1.044 | 0.763 | 93 |
| 131 | price_idiosyncratic_volatility_capm_252d | D | -1.093 | 0.044 | -1.394 | 171 |
| 132 | rd_capital_to_assets_small_us | D | -1.134 | 0.362 | 0.977 | 177 |
| 133 | ShareVol | D | -1.200 | 0.549 | -0.560 | 184 |
| 134 | price_idiosyncratic_volatility_ff3_1m | D | -1.209 | 0.360 | 0.978 | 164 |
| 135 | PriceDelaySlope | D | -1.247 | -1.213 | -0.872 | 192 |
| 136 | PriceDelayTstat | D | -1.258 | -1.217 | -0.900 | 193 |
| 137 | MaxRet | D | -1.264 | -0.208 | -1.063 | 19 |
| 138 | fundamental_sales_growth_minus_inventory_growth | D | -1.301 | -1.071 | -0.476 | 42 |
| 139 | fundamental_equity_duration | D | -0.360 | -1.325 | 1.876 | 146 |
| 140 | price_realized_volatility_1m | D | -1.379 | 0.772 | 0.124 | 168 |
| 141 | technical_52_week_high_ratio | D | -1.388 | 0.384 | -0.447 | 30 |
| 142 | earnings_announcement_premium_spy | D | -1.403 | 0.846 | -1.955 | 78 |
| 143 | fundamental_convertible_debt | D | -1.519 | -1.203 | -1.204 | 157 |
| 144 | fundamental_return_on_equity | D | -0.052 | -1.542 | -0.508 | 109 |
| 145 | fundamental_accruals_book_to_market | D | -1.390 | -1.706 | -0.778 | 129 |
| 146 | basu_earnings_yield_spy | D | -0.209 | -2.001 | 0.400 | 71 |
| 147 | fundamental_intangible_return_bm | D | -1.016 | -2.147 | 1.965 | 52 |
| 148 | ohlson_oscore_spy | D | -0.969 | -2.576 | -1.618 | 75 |
| Unranked | BetaFP | U | 3.565 | Not recorded | -0.431 | 194 |

## 11.1 Ranked: ETF, calendar and cross-asset strategies

| Rank | Implementation | Tier | Full return t | Full alpha t | Full IC t | Latest sheet row |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | speculative_pressure_commodity_etfs | A | 3.665 | 3.387 | 1.857 | 67 |
| 2 | faber_10_month_sma_sector_etfs | A | 3.653 | 2.255 | 0.151 | 2 |
| 3 | commodity_skewness_etfs | B | 2.018 | 1.887 | 0.540 | 80 |
| 4 | vix_futures_roll_vixy | B | 1.654 | 1.834 | -1.476 | 66 |
| 5 | stat_arb_sector_etf_residuals | B | 1.708 | 1.561 | 2.029 | 68 |
| 6 | lo_mackinlay_weekly_contrarian | B | 2.003 | 1.428 | 1.030 | 55 |
| 7 | commodity_momentum_etfs | B | 1.472 | 1.421 | 0.568 | 82 |
| 8 | pre_holiday_spy | B | 1.541 | 0.958 | 0.969 | 85 |
| 9 | halloween_indicator_spy | B | 2.717 | 0.888 | 1.383 | 59 |
| 10 | treasury_forward_spread_etfs | B | 0.834 | 0.798 | 1.337 | 79 |
| 11 | turn_of_month_spy | B | 1.918 | 0.770 | 1.155 | 60 |
| 12 | treasury_auction_cycle_etfs | B | 0.884 | 0.610 | 1.910 | 83 |
| 13 | lunar_phase_country_etfs | B | 1.202 | 0.582 | 1.130 | 81 |
| 14 | volatility_managed_spy | B | 2.909 | 0.312 | -0.866 | 63 |
| 15 | industry_momentum_sector_etfs | B | 0.403 | 0.299 | 2.737 | 62 |
| 16 | variance_risk_premium_spy | B | 0.771 | 0.242 | 1.729 | 65 |
| 17 | commodity_value_etfs | B | 0.086 | 0.152 | -0.427 | 88 |
| 18 | currency_momentum_etfs | D | -0.344 | -0.262 | 0.447 | 87 |
| 19 | january_small_cap_pair_iwm_spy | D | -0.134 | -0.375 | -0.878 | 61 |
| 20 | macro_announcement_premium_etfs | D | -0.109 | -0.638 | -0.591 | 86 |
| 21 | country_momentum_country_etfs | D | -0.981 | 0.860 | 0.740 | 64 |

## 11.1 Ranked: Composite and ML strategies

| Rank | Implementation | Tier | Full return t | Full alpha t | Full IC t | Latest sheet row |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Random Forest | C | 1.481 | -0.730 | -0.267 | 200 |
| 2 | Weighted fundamental score | C | 1.547 | -0.852 | -0.073 | 199 |
| 3 | Decision Tree | D | -0.385 | 0.749 | -0.696 | 196 |
| 4 | XGBoost | D | -0.826 | -0.144 | -1.369 | 197 |
| 5 | LightGBM | D | -0.874 | -1.172 | -1.807 | 198 |

## 12. ML input-factor ranking: all 41 stock signals and six FF controls

The historical standalone ranking above answers whether an implementation performed on its recorded test. The following ranking answers whether an input helped the all-input Ridge model predict within-month stock ranks in 2019–2022. These questions differ. Stocks are ordered by their saved mean permutation IC drop; show every available input, including negative/unstable contributions. Retention still requires positive mean contribution in >=3/4 validation years. Importance was measured on the all-input model, not re-estimated marginal contribution in the final eight-factor model.

| Importance rank | Input / explanation | Mean IC drop | Positive years | Ridge retention |
| --- | --- | --- | --- | --- |
| 1 | MomSeason06YrPlus — Return seasonality years 6 to 10 | 0.004503 | 4/4 | Retained |
| 2 | MomOffSeason — Off season long-term reversal | 0.002765 | 3/4 | Retained |
| 3 | ShareIss1Y — Share issuance (1 year) | 0.001748 | 3/4 | Retained |
| 4 | OperProfRD — Operating profitability R&D adjusted | 0.001380 | 3/4 | Retained |
| 5 | NetDebtPrice — Net debt to price | 0.000731 | 1/4 | Not retained |
| 6 | CBOperProf — Cash-based operating profitability | 0.000659 | 3/4 | Retained |
| 7 | STreversal — Short term reversal | 0.000630 | 2/4 | Not retained |
| 8 | IntanSP — Intangible return using Sale2P | 0.000540 | 3/4 | Retained |
| 9 | EquityDuration — Equity Duration | 0.000538 | 3/4 | Retained |
| 10 | VolSD — Volume Variance | 0.000397 | 3/4 | Retained |
| 11 | IntanBM — Intangible return using BM | 0.000305 | 2/4 | Not retained |
| 12 | MomSeason11YrPlus — Return seasonality years 11 to 15 | 0.000205 | 2/4 | Not retained |
| 13 | ShortInterest — Short Interest | 0.000136 | 2/4 | Not retained |
| 14 | MomOffSeason06YrPlus — Off season reversal years 6 to 10 | 0.000125 | 2/4 | Not retained |
| 15 | MomOffSeason11YrPlus — Off season reversal years 11 to 15 | 0.000111 | 2/4 | Not retained |
| 16 | betaVIX — Systematic volatility | 0.000102 | 2/4 | Not retained |
| 17 | GP — gross profits / total assets | 0.000101 | 2/4 | Not retained |
| 18 | ConvDebt — Convertible debt indicator | 0.000072 | 2/4 | Not retained |
| 19 | BidAskSpread — Bid-ask spread | -0.000010 | 3/4 | Not retained |
| 20 | Investment — Investment to revenue | -0.000040 | 1/4 | Not retained |
| 21 | ChInvIA — Change in capital inv (ind adj) | -0.000047 | 2/4 | Not retained |
| 22 | ReturnSkew — Return skewness | -0.000069 | 2/4 | Not retained |
| 23 | RD — R&D over market cap | -0.000098 | 2/4 | Not retained |
| 24 | OrgCap — Organizational capital | -0.000134 | 2/4 | Not retained |
| 25 | TrendFactor — Trend Factor | -0.000156 | 2/4 | Not retained |
| 26 | MaxRet — Maximum return over month | -0.000197 | 1/4 | Not retained |
| 27 | SP — Sales-to-price | -0.000343 | 2/4 | Not retained |
| 28 | InvestPPEInv — change in ppe and inv/assets | -0.000408 | 1/4 | Not retained |
| 29 | ReturnSkew3F — Idiosyncratic skewness (3F model) | -0.000478 | 1/4 | Not retained |
| 30 | NumEarnIncrease — Earnings streak length | -0.000491 | 1/4 | Not retained |
| 31 | CompEquIss — Composite equity issuance | -0.000503 | 2/4 | Not retained |
| 32 | ChEQ — Growth in book equity | -0.000574 | 1/4 | Not retained |
| 33 | IndRetBig — Industry return of big firms | -0.000850 | 0/4 | Not retained |
| 34 | High52 — 52 week high | -0.000908 | 1/4 | Not retained |
| 35 | ChTax — Change in Taxes | -0.001046 | 1/4 | Not retained |
| 36 | LRreversal — Long-run reversal | -0.001236 | 1/4 | Not retained |
| 37 | IntanCFP — Intangible return using CFtoP | -0.001243 | 0/4 | Not retained |
| 38 | AM — Total assets to market | -0.001409 | 2/4 | Not retained |
| 39 | MRreversal — Medium-run reversal | -0.001677 | 1/4 | Not retained |
| 40 | Mom6m — Momentum (6 month) | -0.002258 | 3/4 | Not retained |
| 41 | MomSeason — Return seasonality years 2 to 5 | -0.003082 | 1/4 | Not retained |

The six FF controls are retained as month-level state variables, not ranked as cross-sectional stock characteristics. Explanation: state_FF_MKT = lagged market excess return; state_FF_SMB = lagged size factor (small minus big); state_FF_HML = lagged value factor (high minus low book-to-market); state_FF_RMW = lagged profitability factor (robust minus weak); state_FF_CMA = lagged investment factor (conservative minus aggressive); state_FF_MOM = lagged momentum factor. Within-month permutation leaves them unchanged and therefore cannot establish their usefulness. Their inclusion does not certify tradable factor exposure or a successful FF alpha test.

## Appendix A. Scope, source fidelity and reading the test columns

For each implementation below: meaning uses a linked OpenAP definition when the audit explicitly associates its ledger row; otherwise it is described by its recorded name and input/compute metadata. A coverage match is not proof of exact replication. Test details identify target universe, source inputs, requested dates/constructor arguments, mapping from signal to positions, sessions, the six recorded t-statistics, the recorded four-screen pass count, correlation and Sharpe. Lengthy definitions/specifications are abridged for readability; the data/control-flow and native-result caveats remain source-attributed. Full compute and rule text are preserved in the companion ledger CSV for reproducibility.

IC t is predictive rank-association evidence; return t is evidence for the constructed return stream; alpha t is incremental evidence conditional on that run's benchmark set. The three best-six-month t-statistics are selection-sensitive diagnostics. Sharpe and buy-and-hold comparisons may use different conventions or sessions across records and must not be compared without alignment. The recorded pass count is copied, not recomputed; a count outside 0–4 is flagged, since Excel sometimes converts fractions to dates. Blank fields stay missing, never zero.

## Appendix B — Stock factors and stock-selection implementations #1: price_momentum_off_season_6y_10y

Meaning / matched source labels. MomOffSeason06YrPlus — Off season reversal years 6 to 10. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [MomOffSeason06YrPlus]. Average return in other months over the preceding 6-10 years.

Ranking evidence. Tier A; latest ledger row 155; all recorded rows for this name: 155. Run date: 2026-11-12. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Heston & Sadka 2008, OpenAP #55 MomOffSeason06YrPlus |
| Data and construction inputs | QC US Equities daily bars of SPY's constituents (adjusted closes from 1998-01); Morningstar snapshot: security exchange id; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4346 |
| Full IC / return / alpha t | 3.604 / 3.317 / 3.549 |
| Best-six-month IC / return / alpha t | 3.924 / 3.950 / 3.377 |
| Largest correlation | -0.268 (bid_ask_spread_cs) |
| Sharpe / target buy-and-hold Sharpe | 0.800 / 0.820 |
| Recorded V3 screens passed | 4 |
| Backtest link | https://www.quantconnect.cloud/backtest/d34cad0f6e3d545924c93e149153c9f9/?theme=chrome |

Recorded compute annotations. MomOffSeason06YrPlus, Heston and Sadka (2008), OpenAP #55: the mean monthly return over lags 60 to 119 months, leaving out; the same-calendar-month lags ((lag + 1) divisible by 12), over the lags available, as OpenAP's MomOffSeason06YrPlus.py, with a listed month's; missing return as 0. SignalDoc filter NYSE or AMEX (exchcd 1, 2), from Morningstar's security exchange id. QC adjusted daily closes; from 1998-01 (OpenAP: CRSP from 1926), so early values average fewer lags.; Common construction [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-12, batch 10 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 1, start month 6, sign -1. Adaptations (code comments): QC data from 1998, so early values average fewer lags (OpenAP: CRSP from 1926); NYSE/AMEX filter from Morningstar's exchange id. Run: daily bars for 907 symbols, 346 months, in 41 s. 146826 snapshot rows, total 48 s. 208 formations with values, from 2009-08-01; constituents with a value per formation: median 334, min 319; total time 48 s. Look-ahead check passed with the template's Nov 12 check (window ending 2025-11-12, a year before the factor's last value), copied into 38962264 on Ringo's ask. 4/4: IC over the full period [Middle narrative abridged; full source notes in CSV.] ate diagnostics (cell 6, not retests): plain daily t 3.317, 3.467 without the top 0.1% of days (5 days); positive in 13 of 18 calendar years; long leg t 4.127, short leg t -2.052; t without Paramount (VIAC) rows 3.317 (0 rows); largest annual contribution by target +0.0005 (F), smallest -0.0005 (MA). Sharpe ratios before costs. All four rows passed: saved and backtested on Ringo's ask (Nov 12), from a rerun on Nov 12; the rerun printed the same tests table as this row. Saved as 20261112-212127 (traded as is). Backtest d34cad0f6e3d545924c93e149153c9f9 in project 38962264, save 20261112-212127 (named in its first log line): Sharpe ratio after costs 0.774 vs buy-and-hold of the targets 0.798 over the same 4284 sessions (reported only: V3 no longer requires beating buy-and-hold). LEAN statistics: net profit 11.296%, drawdown 1.4%, 29508 trades. Public link in column W once it is made public.

Interpretation. Positive full-period return and alpha evidence reaches the descriptive threshold. Review costs, dependence, sample provenance and reruns before retention.

## Appendix B — Stock factors and stock-selection implementations #2: fundamental_organizational_capital

Meaning / matched source labels. OrgCap — Organizational capital. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [OrgCap]. Defined recursively. Set xsga to 0 if missing.  Initialize with OrgCap = 4*general expenses (xsga) in the first year, and calculate as .85*OrgCap previous year + xsga/gnpdeflator current year thereafter. Scale by total assets (at).  Keep only december year ends, and non-financials, and non-missing sic code.  Then winsoriz at the 1% level and standardized by subtracting the same month within-industry mean (Fama French 17 industries) and dividing by the same month within industry standard deviation of OrgCap.

Ranking evidence. Tier A; latest ledger row 169; all recorded rows for this name: 169. Run date: 2026-11-12. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Eisfeldt & Papanikolaou 2013, OpenAP #105 OrgCap |
| Data and construction inputs | Morningstar annual (twelve_months): selling_general_and_administration, research_and_development, total_assets, net_income, period_ending_date; Morningstar snapshot: SIC code; BLS CPI-U all items (QC BLSEconomicSurveysCpi, from 2000-02); Fama-French 17 industries from OpenAP's utils/sicff.py; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4116 |
| Full IC / return / alpha t | -0.637 / 2.657 / 2.593 |
| Best-six-month IC / return / alpha t | -3.097 / 3.967 / 3.003 |
| Largest correlation | -0.299 (volatility_21d) |
| Sharpe / target buy-and-hold Sharpe | 0.660 / 0.820 |
| Recorded V3 screens passed | 4 |
| Backtest link | https://www.quantconnect.cloud/backtest/713808bac9ba7571acb8448802812f88/?theme=chrome |

Recorded compute annotations. OrgCap, Eisfeldt and Papanikolaou (2013), OpenAP #105: organizational capital over total assets, as OpenAP's; ZZ1_OrgCap_OrgCapNoAdj.py: December fiscal-year ends only; xsga (0 if missing) deflated; OrgCap = 4 x xsga over a stock's first 12; monthly rows, then 0.85 x its value 12 rows earlier + xsga; over at; winsorized at 1/99 each month; standardized within Fama-French; 17 industries each month; SIC 6xxx and 9999 dropped. xsga = Morningstar SG&A + R&D (Compustat's xsga includes R&D). The [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-12, batch 10 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign +1. Adaptations (code comments): xsga = SG&A + R&D; deflator BLS CPI-U, the latest release by each month's last close (OpenAP: GNP deflator, not in QC); CPI starts in 2000-02, so the recursion starts at a stock's first December-year-end record from 2000-03; winsorizing and FF17 standardizing over each month's constituents. Run: 320 month-end snapshots, 219213 rows, in 38 s. 17575 fiscal years. CPI from 2000-02-18; OrgCap values for 46368 stock-months. 17 formations with values, from 2010-07-01; constituents with a value per formation: median 219, min 195; [Middle narrative abridged; full source notes in CSV.] retests): plain daily t 2.657, 2.613 without the top 0.1% of days (5 days); positive in 11 of 17 calendar years; long leg t 3.612, short leg t -2.044; t without Paramount (VIAC) rows 2.657 (0 rows); largest annual contribution by target +0.0010 (GWW), smallest -0.0007 (PCAR). Sharpe ratios before costs. All four rows passed: saved and backtested on Ringo's ask (Nov 12), from a rerun on Nov 12; the rerun printed the same tests table except alpha t 2.594 (this row: 2.593). Saved as 20261112-223204 (traded as is). Backtest 713808bac9ba7571acb8448802812f88 in project 38962264, save 20261112-223204 (named in its first log line): Sharpe ratio after costs 0.656 vs buy-and-hold of the targets 0.802 over the same 4054 sessions (reported only: V3 no longer requires beating buy-and-hold). LEAN statistics: net profit 7.287%, drawdown 1.4%, 8808 trades. Public link in column W once it is made public.

Interpretation. Positive full-period return and alpha evidence reaches the descriptive threshold. Review costs, dependence, sample provenance and reruns before retention.

## Appendix B — Stock factors and stock-selection implementations #3: fundamental_composite_equity_issuance_5y

Meaning / matched source labels. CompEquIss — Composite equity issuance; Price — Price. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [CompEquIss]. 5 year growth rate of market value of equity minus 5 year stock return.

Original source definition [Price]. Log of absolute value of price (prc).

Ranking evidence. Tier A; latest ledger row 46; all recorded rows for this name: 46. Run date: 2026-10-27. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Daniel & Titman 2006, OpenAP #62 CompEquIss |
| Data and construction inputs | SPY ETF-constituents universe; Morningstar Fundamental month-end snapshots: market_cap, price; adjusted daily closes of the constituents from 2003-12; SPY daily bars for the formation dates |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4334 |
| Full IC / return / alpha t | 0.054 / 2.493 / 2.467 |
| Best-six-month IC / return / alpha t | 3.611 / 3.563 / 3.295 |
| Largest correlation | 0.015 (market_m2_growth_1m) |
| Sharpe / target buy-and-hold Sharpe | 0.600 / 0.860 |
| Recorded V3 screens passed | 4 |
| Backtest link | https://www.quantconnect.cloud/backtest/11e7dd490929070d7ba31c1a02627d76/?theme=chrome |

Recorded compute annotations. CompEquIss, Daniel and Titman (2006), OpenAP #62: composite equity issuance, the log growth of market value of equity; over 60 months minus the stock's 60-month buy-and-hold return, log(mve / l60.mve) - (index / l60.index - 1), as; OpenAP's CompEquIss.py builds it on its monthly panel (both 60-month-old values must exist). Price at or below $5 at; formation is left out (SignalDoc's filter). The buy-and-hold return comes from adjusted daily closes at month ends; (dividends reinvested, as CRSP's [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-10-27. Rule: the list's decile rule (long the top tenth, short the bottom tenth of the signed percentile rank among the session's SPY constituents); OpenAP sign -1. Buy-and-hold return from adjusted month-end closes; market value is Morningstar's company market_cap at each formation (OpenAP's mve_c is the share class's own, which differs for multi-class firms). Both 60-month-old values must exist, as in CompEquIss.py's calendar lag; snapshots from 2004-01. Price at or below $5 left out (SignalDoc filter; 1,807 of 129,089 firm-months). SignalDoc's Portfolio Period is 1 month, as tested. Held 456 targets a session; results from 2009-07. 4/4 but exploratory: the first three rows passed only through best 6-month windows, all with the same sign (IC 3.611, return 3.563, alpha [Middle narrative abridged; full source notes in CSV.]  average 10.1% of valued constituents long and 9.9% short, both sides on every session. Pass gate re-read: no look-ahead (snapshots stamped at or before each formation, closes through the formation session), NY stamps, session's own members, own-values rule, only research.spy/start/end, no filtering beyond the source. Sharpe ratios before costs (0.60 vs 0.86: behind buy-and-hold, so the backtest is expected to fail; see claude/test-checks.md section 3). Turnover 0.7% a session. Saved as 20261027-010642 (positions traded as they are). Backtest 11e7dd490929070d7ba31c1a02627d76 in project 38344225 (run Oct 28), save 20261027-010642 (named in its first log line): Sharpe ratio after costs 0.634 vs buy-and-hold of the targets 0.833 over the same 4274 sessions, so the fifth test FAILS. LEAN statistics: net profit 12.55%, drawdown 3.2%, 57531 trades. Public link in column W (made public Oct 29).

Interpretation. Positive full-period return and alpha evidence reaches the descriptive threshold. Review costs, dependence, sample provenance and reruns before retention.

## Appendix B — Stock factors and stock-selection implementations #4: fundamental_rd_to_market_value

Meaning / matched source labels. RD — R&D over market cap. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [RD]. R&D expense (xrd) over market value of equity.

Ranking evidence. Tier A; latest ledger row 39; all recorded rows for this name: 39. Run date: 2026-10-26. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents (those reporting R&D) |
| Reference / project | Chan, Lakonishok & Sougiannis 2001, OpenAP #142 RD |
| Data and construction inputs | SPY ETF-constituents universe history; Morningstar Fundamental month-end universe snapshots (latest daily snapshot at or before each formation): financial_statements.period_ending_date, income_statement.research_and_development (twelve_months, with income_statement.period_ending_date), market_cap; SPY daily bars for the session calendar |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4334 |
| Full IC / return / alpha t | 2.469 / 3.436 / 2.410 |
| Best-six-month IC / return / alpha t | 3.867 / 3.886 / 3.779 |
| Largest correlation | -0.028 (market_m2_growth_1m) |
| Sharpe / target buy-and-hold Sharpe | 0.830 / 0.940 |
| Recorded V3 screens passed | 4 |
| Backtest link | https://www.quantconnect.cloud/backtest/b9af8b7d6f16b6e54615072e1fcf9597/?theme=chrome |

Recorded compute annotations. RD, Chan, Lakonishok and Sougiannis (2001), OpenAP #142: R&D expense over market value of equity, xrd / mve, as OpenAP's; RD.py builds it (no value without R&D). As in OpenAP's m_aCompustat, a fiscal year's accounts are used from six months; after its end month, for twelve months, the latest fiscal year winning; market value is the formation month's. Point; in time: the accounts come from Morningstar month-end snapshots (the latest daily snapshot stamped at or before each; formation), each [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-10-26. Rule: the list's decile rule (long the top tenth, short the bottom tenth of the signed percentile rank among the session's SPY constituents with a value); OpenAP sign +1. Only firms reporting R&D have a value, as in RD.py: Morningstar has R&D for 33.2% of 14,597 fiscal years (stored negative, so its size is used; zero in 0.3%), so the factor ranks a median 155 constituents a session (held 161). Both sides are used: on average 10.3% of valued constituents long and 9.7% short, short on every session. Timing as OpenAP's m_aCompustat; point in time from Morningstar month-end snapshots, each fiscal year as first seen; market cap from the formation's snapshot. Results from 2009-07. 4/4. The return row passed over the full period (t 3.436), positive in all three sub-periods (t 1.926, 2.060, 1.962); IC (full-period 2.469) and alpha (2.41) have the same sign and passed through best 6-month windows (3.867, 3.779). Pass gate re-read: no look-ahead (snapshots stamped at or before each formation, 6-month lag), NY stamps, session's own members, own-values rule, only research.spy/start/end, no filtering beyond the source. Sharpe ratios before costs. Turnover 0.4% a session. Backtest b9af8b7d6f16b6e54615072e1fcf9597 in project 38344225, save 20261027-001550 (named in its first log line): Sharpe ratio after costs 0.711 vs buy-and-hold of the targets 0.908 over the same 4273 sessions, so the fifth test FAILS. LEAN statistics: net profit 13.328%, drawdown 2.8%, 14684 trades. Public link in column W (made public Oct 29).

Interpretation. Positive full-period return and alpha evidence reaches the descriptive threshold. Review costs, dependence, sample provenance and reruns before retention.

## Appendix B — Stock factors and stock-selection implementations #5: fundamental_share_issuance_5y

Meaning / matched source labels. ShareIss5Y — Share issuance (5 year). The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [ShareIss5Y]. 5-year growth in number of shares. Number of shares is calculated as shrout/cfacshr to adjust for splits.

Ranking evidence. Tier A; latest ledger row 141; all recorded rows for this name: 141. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Daniel & Titman 2006, OpenAP #63 ShareIss5Y |
| Data and construction inputs | QC US Equities daily bars (raw and split-adjusted closes) for SPY's constituents from one month before 2005-01; Morningstar snapshot: shares outstanding (month-end, from 2005-01); SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | 0.603 / 3.151 / 2.242 |
| Best-six-month IC / return / alpha t | 2.209 / 3.030 / 2.593 |
| Largest correlation | 0.371 (gross_profits_to_assets) |
| Sharpe / target buy-and-hold Sharpe | 0.780 / 0.860 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. ShareIss5Y, Daniel and Titman (2006), OpenAP #63: (split-adjusted shares outstanding at t-5 - at t-65) / at t-65, as OpenAP's; ShareIss5Y.py (CRSP shrout x cfacshr). Shares from Morningstar's month-end snapshot; CRSP's cumulative share factor taken as QC's; raw over split-adjusted month-end close, which restates shares in the latest split basis. QC raw and split-adjusted daily closes; from 2004-12, Morningstar snapshots from 2005-01.; Common construction (batch 9, price signals): SPY's [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign -1. Run: 17 June formations with values, from 2010-07-01, median 469 constituents with a value (min 419); the copy check covered 4,108 sessions. Look-ahead check passed (window ending 2012-06-06). 2/4: return row on the full period (t 3.151, positive, as the return) and the copy check (0.371 with gross_profits_to_assets); IC and alpha rows failed (full 0.603 and 2.242, best windows 2.209 and 2.593). IC 0.603 (best 2.209), return 3.151 (best 3.03), alpha 2.242 (best 2.593); copy check 0.371 (gross_profits_to_assets). Windows: IC none; return 2017-08-25 to 2018-02-26 (3.03); alpha none. Sub-period return t 1.305, 2.304, 1.769. Balance: long 10.2%, short 9.9%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Positive full-period return and alpha evidence reaches the descriptive threshold. Review costs, dependence, sample provenance and reruns before retention.

## Appendix B — Stock factors and stock-selection implementations #6: fundamental_cash_based_operating_profitability

Meaning / matched source labels. CBOperProf — Cash-based operating profitability. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [CBOperProf]. Revenue (revt) minus cost (cogs) - (administrative expenses (xsga) - R&D expenses (xrd))  minus annual change in receivables (rect), annual change in investment (invt) and annual change in prepaid expenses, plus annual change in current deferred revenue (drc), long-term deferred revenue (drlt), accounts payable (ap) and accrued expenses (xacc), all divided by total assets (at) in year t. Replace all variables in the numerator with 0 if they are missing. Exclude if share code is greater 11, market value of equity, BM or total assets are missing, or if SIC code between 6000 and 6999.

Ranking evidence. Tier A; latest ledger row 33; all recorded rows for this name: 33. Run date: 2026-10-26. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Ball, Gerakos, Linnainmaa & Nikolaev 2016, OpenAP #96 CBOperProf |
| Data and construction inputs | SPY ETF-constituents universe history; Morningstar Fundamental month-end universe snapshots (latest daily snapshot at or before each formation): financial_statements.period_ending_date, income_statement.total_revenue, cost_of_revenue, selling_general_and_administration, balance_sheet.receivables, inventory, prepaid_assets, current_deferred_revenue, non_current_deferred_revenue, accounts_payable, current_accrued_expenses, total_assets, common_stock_equity (all twelve_months, with the statements' period_ending_date), market_cap, asset_classification.sic; SPY daily bars for the session calendar |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4334 |
| Full IC / return / alpha t | 0.302 / 2.177 / 3.055 |
| Best-six-month IC / return / alpha t | -3.428 / 3.892 / 3.362 |
| Largest correlation | -0.013 (technical_volume_z_21d) |
| Sharpe / target buy-and-hold Sharpe | 0.520 / 0.870 |
| Recorded V3 screens passed | 4 |
| Backtest link | https://www.quantconnect.cloud/backtest/c6036199673c643577f20709df2a577c/?theme=chrome |

Recorded compute annotations. CBOperProf, Ball, Gerakos, Linnainmaa and Nikolaev (2016), OpenAP #96: cash-based operating profitability, as OpenAP's; CBOperProf.py builds it from annual accounts: [(revt - cogs - (xsga - xrd)) - d(rect) - d(invt) - d(xpp) + d(drc + drlt); + d(ap) + d(xacc)] / at, where d() is the change from the panel's value 12 months earlier, the eleven items replaced by; 0 when missing; left out if book-to-market is missing (log(ceq / market value) undefined), market value or total assets; is missing, or [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-10-26. Rule: the list's decile rule (long the top tenth, short the bottom tenth of the signed percentile rank among the session's SPY constituents); OpenAP sign +1. Timing as OpenAP's m_aCompustat (fiscal year used from six months after its end month, for twelve months; changes are from the panel's value 12 months earlier); point in time from Morningstar month-end snapshots, each fiscal year as first seen. The eleven items are zero-filled as in CBOperProf.py (share of fiscal years missing each: prepaid 37.4%, current deferred revenue 49.9%, non-current deferred revenue 74.8%, inventory 24.7%, accrued 13.2%, receivables 9.7%, payables 10.3%, cost of revenue 10.4%, SG&A 4.1%); expense lines are stored negative, so their sizes are used; Morningstar's SG&A (which excludes [Middle narrative abridged; full source notes in CSV.] om 2009-07. 4/4. The alpha row passed over the full period (t 3.055, same sign as the return series, t 2.177; return positive in all three sub-periods); IC passed only through its best 6-month window, with the opposite sign (-3.428, full-period 0.302); return also through its window (3.892). Pass gate re-read: no look-ahead (snapshots stamped at or before each formation, 6-month lag), NY stamps, session's own members, own-values rule, only research.spy/start/end, no filtering beyond the source. Sharpe ratios before costs. Turnover 0.3% a session. Backtest c6036199673c643577f20709df2a577c in project 38344225, save 20261026-232157 (named in its first log line): Sharpe ratio after costs 0.510 vs buy-and-hold of the targets 0.835 over the same 4272 sessions, so the fifth test FAILS. LEAN statistics: net profit 8.267%, drawdown 2.2%, 40904 trades. Public link in column W (made public Oct 29).

Interpretation. Positive full-period return and alpha evidence reaches the descriptive threshold. Review costs, dependence, sample provenance and reruns before retention.

## Appendix B — Stock factors and stock-selection implementations #7: fundamental_book_equity_growth

Meaning / matched source labels. ChEQ — Growth in book equity. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [ChEQ]. Ratio of book equity (ceq) to book equity in the previous year. Include only if book equity is positive this year and last year.

Ranking evidence. Tier A; latest ledger row 102; all recorded rows for this name: 102. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Lockwood & Prombutr 2010, OpenAP #43 ChEQ |
| Data and construction inputs | Morningstar annual (twelve_months): common_stock_equity, total_assets, net_income; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | 0.762 / 2.149 / 3.735 |
| Best-six-month IC / return / alpha t | 3.233 / 3.792 / 4.055 |
| Largest correlation | 0.383 (sales_to_price) |
| Sharpe / target buy-and-hold Sharpe | 0.530 / 0.850 |
| Recorded V3 screens passed | 4 |
| Backtest link | https://www.quantconnect.cloud/backtest/e54eb1f912e1d83141a6e242f68aecd7/?theme=chrome |

Recorded compute annotations. ChEQ, Lockwood and Prombutr (2010), OpenAP #43: book equity over book equity 12 months earlier, when both are positive, as; OpenAP's ChEQ.py. Morningstar: common_stock_equity (twelve_months).; Common construction (batch 9): SPY's constituents from the ETF-constituents listing (stamps kept; members from the listing, as; some rows lack weights); Morningstar month-end snapshots, each fiscal year or quarter used as first seen and only from then;; annual figures as OpenAP's m_aCompustat (from six [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign -1. Run: 17 June formations with values, from 2010-07-01, median 455 constituents with a value (min 420). Look-ahead check passed (window ending 2012-06-06). 4/4: full-period alpha t 3.735 (positive, as the return); IC and return through best 6-month windows (return windows 3.79 and 3.02, and -3.21); copy check 0.383 with sales_to_price. Code re-read against OpenAP ChEQ.py (ceq / ceq 12 months earlier, both positive): same; the published t is 5.38 (1964-2007, equal-weighted quintiles), stronger than this run. Pass-gate diagnostics in cell 6 (not retests): [Middle narrative abridged; full source notes in CSV.] ples omitted; retained in source ledger.] Sharpe ratios before costs. All four rows passed: pass-gate diagnostics in the report; saved and backtested on Ringo's ask (Nov 11), from a rerun with data through Nov 10 and the shared dataset regenerated Nov 11 (39 factors); the rerun printed IC 0.772 (best 3.236), return 2.147 (best 3.792), alpha 3.857 (best 3.86), copy check 0.382 (sales_to_price), Sharpe 0.53 vs 0.85 over 4115 sessions, still 4/4. Saved as 20261111-195201 (positions traded as they are). Backtest e54eb1f912e1d83141a6e242f68aecd7 in project 38962264 (run Nov 12), save 20261111-195201 (named in its first log line): Sharpe ratio after costs 0.545 vs buy-and-hold of the targets 0.833 over the same 4054 sessions (reported only: V3 no longer requires beating buy-and-hold). LEAN statistics: net profit 6.296%, drawdown 1.4%, 30976 trades. Public link in column W (made public Nov 12).

Interpretation. Positive full-period return and alpha evidence reaches the descriptive threshold. Review costs, dependence, sample provenance and reruns before retention.

## Appendix B — Stock factors and stock-selection implementations #8: fundamental_net_operating_assets

Meaning / matched source labels. NOA — Net Operating Assets. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [NOA]. Difference between operating assets and operating liabilities, scaled by lagged total assets. Operating assets are total assets (at) minus cash- and short-term investments (che), operating liabilities are total assets minus long-term debt (dltt), minority interest (mib), deferred charges (dc) and book equity (ceq).

Ranking evidence. Tier B; latest ledger row 91; all recorded rows for this name: 91. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Hirshleifer, Hou, Teoh & Zhang 2004, OpenAP #14 NOA |
| Data and construction inputs | Morningstar annual (twelve_months): total_assets, cash_cash_equivalents_and_marketable_securities, long_term_debt_and_capital_lease_obligation, minority_interest, convertible_loans_total, common_stock_equity, net_income; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4344 |
| Full IC / return / alpha t | 1.000 / 3.228 / 1.863 |
| Best-six-month IC / return / alpha t | 2.593 / 3.658 / 3.185 |
| Largest correlation | 0.376 (volume_sd_36m) |
| Sharpe / target buy-and-hold Sharpe | 0.780 / 0.850 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. NOA, Hirshleifer, Hou, Teoh and Zhang (2004), OpenAP #14: net operating assets over lagged total assets, as OpenAP's NOA.py:; operating assets at - che less operating liabilities at - dltt - mib - dc - ceq, over total assets 12 months earlier (OpenAP's dc; is convertible debt, built in its annual download; it and che and mib are zero-filled there). Morningstar: total_assets,; cash_cash_equivalents_and_marketable_securities, long_term_debt_and_capital_lease_obligation, minority_interest,; [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 1, start month 6, sign -1. Run: 251 snapshots, 14603 fiscal years; 208 formations from 2009-08-01, median 483 constituents with a value (min 425); early run 35 formations. Look-ahead check passed (window ending 2012-06-06). 3/4: return over the full period (3.228); alpha through a window; IC failed. IC 1.0 (best 2.593), return 3.228 (best 3.658), alpha 1.863 (best 3.185); copy check 0.376 (volume_sd_36m). Windows: return 2012-12-07 to 2013-08-23 (3.40), 2016-06-27 to 2017-02-02 (3.66), 2017-07-20 to 2018-03-09 (3.29); alpha 2024-10-08 to 2025-04-14 (3.18); IC none. Sub-period return t 1.505, 2.058, 1.990. Balance: long 10.1%, short 9.9%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #9: fundamental_deferred_revenue_change_to_assets

Meaning / matched source labels. DelDRC — Deferred Revenue. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [DelDRC]. Annual change in deferred revenue (drc) scaled by average total assets (at) in t-1 and t. Exclude if negative book equity (ceq), deferred revenue equal to 0 in both years, revenue less than 5m, or SIC code between 6000 and 6999.

Ranking evidence. Tier B; latest ledger row 45; all recorded rows for this name: 45. Run date: 2026-10-27. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Prakash & Sinha 2013, OpenAP #81 DelDRC |
| Data and construction inputs | SPY ETF-constituents universe; Morningstar Fundamental month-end snapshots: balance_sheet.current_deferred_revenue, total_assets and common_stock_equity, income_statement.total_revenue (twelve_months), period_ending_date, asset_classification.sic; SPY daily bars for the formation dates |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4334 |
| Full IC / return / alpha t | 0.975 / 2.524 / 1.702 |
| Best-six-month IC / return / alpha t | -2.468 / 3.917 / 3.717 |
| Largest correlation | 0.031 (technical_volume_trend) |
| Sharpe / target buy-and-hold Sharpe | 0.610 / 0.870 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. DelDRC, Prakash and Sinha (2013), OpenAP #81: the 12-month change in current deferred revenue over the average of total; assets now and 12 months earlier, (drc - l12.drc) / ((at + l12.at) / 2), as OpenAP's DelDRC.py builds it on its; monthly panel of annual accounts. Left without a value, as there: book equity (ceq) at or below 0, deferred revenue; of 0 with no change, revenue below $5 million, SIC 6000-6999. As in OpenAP's m_aCompustat, a fiscal year's accounts; are used from six months after [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-10-27. Rule: the list's decile rule (long the top tenth, short the bottom tenth of the signed percentile rank among the session's SPY constituents); OpenAP sign +1. Timing as OpenAP's m_aCompustat (fiscal year used from six months after its end month, for twelve months; the lag is the panel's value 12 months earlier); point in time from Morningstar month-end snapshots, each fiscal year as first seen. Morningstar has no current deferred revenue for 49.9% of 14,572 fiscal years (zero 0.6%); OpenAP's m_aCompustat counts a missing drc as 0, and DelDRC.py's filter then drops firms with 0 in both years (75,730 of 154,228 firm-months with a change; all filters together 87,994). SIC from Morningstar, revenue below $5 million left out. SignalDoc's Portfolio Period is 1 month, as tested. Held 204 targets a session; results from 2009-07. 3/4: the IC row failed (full-period 0.975, best 6-month -2.468). Return passed through its best 6-month window (3.917) and was positive over the full period (t 2.524) and in all three sub-periods (1.479, 0.759, 2.060); alpha through its window (3.717, full-period 1.702). Balance check (cell 6): on average 10.3% of valued constituents long and 9.8% short, both sides on every session. Sharpe ratios before costs. Turnover 0.5% a session. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #10: fundamental_share_repurchase

Meaning / matched source labels. ShareRepurchase — Share repurchases. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [ShareRepurchase]. Binary variable equal to 1 if stock repurchase indicated in cash flow statement (prstkc > 0), and 0 if prstkc = 0.

Ranking evidence. Tier B; latest ledger row 130; all recorded rows for this name: 130. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Ikenberry, Lakonishok & Vermaelen 1995, OpenAP #132 ShareRepurchase |
| Data and construction inputs | Morningstar annual (twelve_months): repurchase_of_capital_stock, total_assets, net_income; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | # Discrete signal: OpenAP's sort is long the largest category and short the smallest, equally weighted legs; the positions are
# set in compute, so the values are the positions
rule = None |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | 0.209 / 2.602 / 1.682 |
| Best-six-month IC / return / alpha t | 2.347 / 2.867 / 2.695 |
| Largest correlation | 0.459 (gross_profits_to_assets) |
| Sharpe / target buy-and-hold Sharpe | 0.640 / 0.860 |
| Recorded V3 screens passed | 1 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. ShareRepurchase, Ikenberry, Lakonishok and Vermaelen (1995), OpenAP #132: 1 when the cash flow statement shows a repurchase of; stock (prstkc > 0), 0 when prstkc is 0, as OpenAP's ShareRepurchase.py (prstkc is zero-filled upstream). Morningstar:; repurchase_of_capital_stock (twelve_months, size). Discrete: long the 1s, short the 0s.; Common construction (batch 9): SPY's constituents from the ETF-constituents listing (stamps kept; members from the listing, as; some rows lack weights); [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: OpenAP's discrete sort (long the largest category, short the smallest, equal-weighted legs; positions set in compute, rule = None). Formation: SignalDoc portfolio period 12, start month 6, sign +1. Discrete (1/0) signal. Run: 17 June formations with both legs, from 2010-07-01, median 488 constituents with a value (long 77.1%, short 22.9% of them on average). Look-ahead check passed (window ending 2012-06-06). 1/4: none of the first three rows (full-period return t 2.602). IC 0.209 (best 2.347), return 2.602 (best 2.867), alpha 1.682 (best 2.695); copy check 0.459 (gross_profits_to_assets). Windows: none. Sub-period return t 2.076, 1.685, 0.839. Balance: long 77.2%, short 22.8% of positions. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #11: fundamental_change_net_noncurrent_operating_assets

Meaning / matched source labels. ChNNCOA — Change in Net Noncurrent Op Assets. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [ChNNCOA]. Twelve-month change in noncurrent operating assets. Noncurrent operating assets is ( (at - act - ivao) - (lt - dlc - dltt) )/at.

Ranking evidence. Tier B; latest ledger row 104; all recorded rows for this name: 104. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Soliman 2008, OpenAP #46 ChNNCOA |
| Data and construction inputs | Morningstar annual (twelve_months): total_assets, current_assets, investments_and_advances, total_liabilities_net_minority_interest, current_debt_and_capital_lease_obligation, long_term_debt_and_capital_lease_obligation, net_income; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | 0.594 / 2.173 / 1.649 |
| Best-six-month IC / return / alpha t | 2.967 / 2.701 / 2.694 |
| Largest correlation | 0.165 (investment_to_revenue_vs_own_mean) |
| Sharpe / target buy-and-hold Sharpe | 0.540 / 0.860 |
| Recorded V3 screens passed | 1 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. ChNNCOA, Soliman (2008), OpenAP #46: 12-month change in ((at - act - ivao) - (lt - dlc - dltt)) / at, as OpenAP's ChNNCOA.py.; Morningstar (twelve_months): total_assets, current_assets, investments_and_advances, total_liabilities_net_minority_interest,; current_debt_and_capital_lease_obligation, long_term_debt_and_capital_lease_obligation.; Common construction (batch 9): SPY's constituents from the ETF-constituents listing (stamps kept; members from the listing, as; some rows lack weights); [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign -1. Run: 17 June formations with values, from 2010-07-01, median 476 constituents with a value (min 419). Look-ahead check passed (window ending 2012-06-06). 1/4: none of the first three rows. IC 0.594 (best 2.967), return 2.173 (best 2.701), alpha 1.649 (best 2.694); copy check 0.165 (investment_to_revenue_vs_own_mean). Windows: none. Sub-period return t 1.552, 0.917, 1.382. Balance: long 10.1%, short 9.9%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #12: fundamental_operating_profitability_rd_adjusted

Meaning / matched source labels. OperProfRD — Operating profitability R&D adjusted. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [OperProfRD]. Revenue (revt) minus cost (cogs) - (administrative expenses (xsga) - R&D expenses (xrd)), all divided by total assets (at) in year t. Replace all variables in the numerator with 0 if they are missing. Exclude if share code is greater 11, market value of equity, BM or total assets are missing, or if SIC code between 6000 and 6999.

Ranking evidence. Tier B; latest ledger row 40; all recorded rows for this name: 40. Run date: 2026-10-26. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Ball, Gerakos, Linnainmaa & Nikolaev 2016, OpenAP #133 OperProfRD |
| Data and construction inputs | SPY ETF-constituents universe history; Morningstar Fundamental month-end universe snapshots (latest daily snapshot at or before each formation): financial_statements.period_ending_date, income_statement.total_revenue, cost_of_revenue, selling_general_and_administration, balance_sheet.total_assets, common_stock_equity (all twelve_months, with the statements' period_ending_date), market_cap, asset_classification.sic; SPY daily bars for the session calendar |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4334 |
| Full IC / return / alpha t | -0.127 / 1.561 / 2.710 |
| Best-six-month IC / return / alpha t | 3.285 / -3.992 / 3.737 |
| Largest correlation | -0.017 (market_ust_yield_1m) |
| Sharpe / target buy-and-hold Sharpe | 0.380 / 0.860 |
| Recorded V3 screens passed | 4 |
| Backtest link | https://www.quantconnect.cloud/backtest/ca9b363ab2911fc10a83b3145c91aaeb/?theme=chrome |

Recorded compute annotations. OperProfRD, Ball, Gerakos, Linnainmaa and Nikolaev (2016), OpenAP #133: R&D-adjusted operating profitability,; (revt - cogs - xsga + xrd) / at with missing xrd as 0, as OpenAP's OperProfRD.py builds it from annual accounts; left out; if market value, book equity (ceq) or total assets is missing, or SIC is 6000-6999. OpenAP's shrcd <= 11 filter has no; Morningstar counterpart; S&P 500 members are common shares, and REITs fall in SIC 67xx. Compustat's xsga includes R&D; and Morningstar's SG&A [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-10-26. Rule: the list's decile rule (long the top tenth, short the bottom tenth of the signed percentile rank among the session's SPY constituents); OpenAP sign +1. Numerator is Morningstar revenue - cost of revenue - SG&A (Compustat's xsga - xrd; expense lines stored negative, so their sizes are used); a missing term leaves it missing, as in OperProfRD.py; 86.1% of 14,572 fiscal years have a value. Excluded: missing market cap, book equity or total assets, SIC 6000-6999; OpenAP's shrcd <= 11 filter has no Morningstar counterpart. Timing as OpenAP's m_aCompustat; point in time from Morningstar month-end snapshots, each fiscal year as first seen. Held 362 targets a session; results from 2009-07. 4/4 but exploratory: the first three rows passed only through best 6-month windows, with mixed signs (IC 3.285, return -3.992, alpha 3.737); full-period t-stats -0.127, 1.561, 2.71. Pass gate re-read: no look-ahead (snapshots stamped at or before each formation, 6-month lag), NY stamps, session's own members, own-values rule, only research.spy/start/end, no filtering beyond the source. Sharpe ratios before costs. Turnover 0.2% a session. Backtest ca9b363ab2911fc10a83b3145c91aaeb in project 38344225, save 20261026-235358 (named in its first log line): Sharpe ratio after costs 0.391 vs buy-and-hold of the targets 0.836 over the same 4273 sessions, so the fifth test FAILS. LEAN statistics: net profit 6.838%, drawdown 2.7%, 41738 trades. Public link in column W (made public Oct 29).

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #13: fundamental_payout_yield

Meaning / matched source labels. PayoutYield — Payout Yield. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [PayoutYield]. Sum of dividends (dvc), purchase of common and preferred stock (prstkc) and max(pstkrv lagged 12 months minus pstkrv, 0), with an unavailable preferred-stock difference treated as zero, over market value of equity lagged 6 months.  Exclude if PayoutYield $\leq$ 0, financial firm based on SIC code, ceq <= 0, or less than 2 years in CRSP

Ranking evidence. Tier B; latest ledger row 114; all recorded rows for this name: 114. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Boudoukh et al. 2007, OpenAP #75 PayoutYield |
| Data and construction inputs | Morningstar annual (twelve_months): common_stock_dividend_paid, repurchase_of_capital_stock, common_stock_equity, total_assets, net_income; Morningstar snapshot: market cap, SIC code; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | 1.831 / 1.907 / 1.479 |
| Best-six-month IC / return / alpha t | 2.867 / 3.428 / 2.686 |
| Largest correlation | 0.332 (sales_to_price) |
| Sharpe / target buy-and-hold Sharpe | 0.470 / 0.890 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. PayoutYield, Boudoukh, Michaely, Richardson and Roberts (2007), OpenAP #75: (dvc + prstkc + any fall in preferred redemption value; over 12 months) / market value six months earlier, positive values only, excluding SIC 6000-6999, negative book equity and firms; with fewer than 24 monthly observations, as OpenAP's PayoutYield.py. Morningstar has no pstkrv, so the preferred term is 0 (OpenAP; sets it to 0 when missing); observations are months with a fiscal year in use. Morningstar [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign +1. Run: 17 June formations with values, from 2010-07-01, median 249 constituents with a value (min 76); the cross-section is smaller than other entries because firms without a Morningstar common_stock_dividend_paid value drop out (OpenAP does not zero-fill dvc; Compustat reports 0 for non-payers), besides the SIC, book-equity and positive-payout filters. Look-ahead check passed (window ending 2012-06-06). 2/4: return row through a 6-month window, copy check. IC 1.831 (best 2.867), return 1.907 (best 3.428), alpha 1.479 (best 2.686); copy check 0.332 (sales_to_price). Windows: IC none; return 2014-04-14 to 2014-10-27 (3.43); alpha none. Sub-period return t 1.001, 0.481, 1.737. Balance: long 10.2%, short 9.7%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #14: delequ_spy_annual_quintiles

Meaning / matched source labels. DelEqu — Change in equity to assets. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [DelEqu]. Difference in book equity (ceq) between years t-1 and t, scaled by average total assets (at) in years t-1 and t.

Ranking evidence. Tier B; latest ledger row 50; all recorded rows for this name: 50. Run date: 2026-10-26. Author: Xiafei Zeng. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's historical constituents |
| Reference / project | Quantconnect catalog-151.md entry31 DelEqu; Richardson et al. (2005) Table9A; OpenSourceAP DelEqu.py, CompustatAnnual.py, SignalDoc.csv and 01_PortfolioFunction.R |
| Data and construction inputs | PIT Morningstar balance_sheet.common_stock_equity.twelve_months, total_assets.twelve_months, filing/period metadata; historical SPY membership and calendar |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | rule = None |
| Recorded sessions | 4103 |
| Full IC / return / alpha t | 0.728 / 1.477 / 1.671 |
| Best-six-month IC / return / alpha t | -2.951 / 2.588 / 2.983 |
| Largest correlation | -0.014 (technical_illiquidity) |
| Sharpe / target buy-and-hold Sharpe | 0.370 / 0.860 |
| Recorded V3 screens passed | 1 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Source portfolio function removes degenerate extreme breakpoints.

Source test notes and limitations. Codex run 4. Catalog entry31. Source sign-1, annual equity change over mean assets with calendar lag12; fiscal6month embargo/carry12, first-seen historical annual reports. SignalDoc period12/startmonth6 and blank quantile uses official portfolio function default0.2: June formations, nextmonth holdings, fixed quintile classification -1/0/+1 in compute,rule=None,IC tests classifications. PIT SPY subset, not CRSP full sample. 17formations;12117 annual reports;724targets with values;average449/session;first2010-07-01,last2026-10-23;alpha/correlation4098sessions. 1/4:IC,return,alpha fail;copy passes. Beforecost Sharpe0.37 vs0.86;turnover0.3%/session. Execution1,no retuning. No save/backtest. WHO Xiafei Zeng matches project.json.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #15: fundamental_real_dirty_surplus

Meaning / matched source labels. RDS — Real dirty surplus. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [RDS]. Define Dirty Surplus as annual change in marketable securities adjustment msa plus annual change in retained earnings adjustment (recta) + .65 times the annual change in min(Unrecognized prior service cost (pcupsu) - Pension additional minimum liability (paddml),0). Real dirty surplus is the annual change in book equity (ceq) minus dirty surplus minus (net income (ni) minus dividends preferred (dvp)) + dividends (divamt) - end-of-fiscal-year-stock-price (prcc\_f)*annual change in common shares outstanding (csho).

Ranking evidence. Tier B; latest ledger row 153; all recorded rows for this name: 153. Run date: 2026-11-12. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Landsman et al. 2011, OpenAP #34 RDS |
| Data and construction inputs | Morningstar annual (twelve_months): common_stock_equity, net_income, common_stock_dividend_paid, preferred_stock_dividend_paid, foreign_currency_translation_adjustments, unrealized_gain_loss, ordinary_shares_number, total_assets, period_ending_date; QC US Equities daily split-adjusted closes at fiscal-year ends; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4116 |
| Full IC / return / alpha t | -0.188 / 1.591 / 1.441 |
| Best-six-month IC / return / alpha t | -2.774 / 3.559 / 3.745 |
| Largest correlation | 0.218 (bid_ask_spread_cs) |
| Sharpe / target buy-and-hold Sharpe | 0.390 / 0.900 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. RDS, Landsman et al. (2011), OpenAP #34: real dirty surplus, as OpenAP's RDS.py: the change in ceq, minus dirty surplus (the; changes in msa and recta, each 0 if missing, + 0.65 x the change in min(pcupsu - paddml, 0)), minus (ni - dvp), plus dvc, minus the; fiscal-year-end price times the change in csho; changes over 12 months; missing when recta and msa are missing in both years.; Morningstar fields: recta = foreign_currency_translation_adjustments, msa = unrealized_gain_loss, csho = [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-12, batch 10 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign +1. Adaptations (code comments): recta = foreign_currency_translation_adjustments, msa = unrealized_gain_loss; dvp and dvc 0 where Morningstar leaves them blank; pension term 0 (no pension data; OpenAP also uses 0 when it is missing); fiscal-year-end price from QC split-adjusted closes, because Morningstar's share counts are restated for later splits. Run: 233 month-end snapshots, 163680 rows, in 37 s. 13451 fiscal years. RDS values for 71086 stock-months. 17 formations with values, from 2010-07-01; constituents with a value per formation: median 259, min 238; total time 55 s. Look-ahead check passed with the template's Nov 12 check (window ending 2025-11-12, a year before the factor's last value), copied into 38962264 on Ringo's ask. 3/4: IC failed; return through its best 6-month window (3.559); alpha through its best 6-month window (3.745); copy check passed (0.218 with bid_ask_spread_cs). IC -0.188 (best -2.774), return 1.591 (best 3.559), alpha 1.441 (best 3.745). Windows: IC: none | Return series: 2012-07-12 to 2013-02-15, best t-stat 3.56 | Alpha: 2019-10-21 to 2020-04-29, best t-stat 3.74. Sub-period return t 0.553, 0.583, 1.602. Balance: long 10.2%, short 10.0%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #16: fundamental_net_equity_financing

Meaning / matched source labels. NetEquityFinance — Net equity financing. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [NetEquityFinance]. Sale of common stock (sstk) minus  purchase of common stock (prstkc), scaled by average total assets (at) from years t and t-1. Exclude if absolute value of ratio is greater than 1.

Ranking evidence. Tier B; latest ledger row 116; all recorded rows for this name: 116. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Bradshaw, Richardson & Sloan 2006, OpenAP #78 NetEquityFinance |
| Data and construction inputs | Morningstar annual (twelve_months): issuance_of_capital_stock, repurchase_of_capital_stock, cash_dividends_paid, total_assets, net_income; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | -0.135 / 1.827 / 1.399 |
| Best-six-month IC / return / alpha t | 1.881 / 3.519 / -2.371 |
| Largest correlation | 0.597 (operating_profitability_rd_adjusted) |
| Sharpe / target buy-and-hold Sharpe | 0.450 / 0.850 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. NetEquityFinance, Bradshaw, Richardson and Sloan (2006), OpenAP #78: (sstk - prstkc - dv) / average of total assets now and 12; months earlier, left out when its size exceeds 1, as OpenAP's NetEquityFinance.py. Morningstar (twelve_months):; issuance_of_capital_stock, repurchase_of_capital_stock (size), cash_dividends_paid (size), total_assets.; Common construction (batch 9): SPY's constituents from the ETF-constituents listing (stamps kept; members from the listing, as; some rows lack weights); [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign -1. Run: 17 June formations with values, from 2010-07-01, median 433 constituents with a value (min 382). Look-ahead check passed (window ending 2012-06-06). 2/4: return row through 6-month windows (all positive), copy check. IC -0.135 (best 1.881), return 1.827 (best 3.519), alpha 1.399 (best -2.371); copy check 0.597 (operating_profitability_rd_adjusted). Windows: IC none; return 2014-07-17 to 2015-01-20 (3.08), 2017-07-28 to 2018-02-07 (3.11) and 2019-09-13 to 2020-03-18 (3.52); alpha none. Sub-period return t 0.457, 1.802, 0.739. Balance: long 10.2%, short 9.8%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #17: fundamental_revenue_growth_rank

Meaning / matched source labels. MeanRankRevGrowth — Revenue Growth Rank. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [MeanRankRevGrowth]. Rank firms by their annual revenue growth each year over the past 5 years. MeanRankRevGrowth is the weighted average of ranks over the past 5 years, that is, MeanRankRevGrowth = (5*Rank$_{t-1}$ + 4*Rank$_{t-2}$ + 3*Rank$_{t-3}$ + 2*Rank$_{t-4}$ + 1*Rank$_{t-5}$)/15. Exclude NASDAQ stocks.

Ranking evidence. Tier B; latest ledger row 127; all recorded rows for this name: 127. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Lakonishok, Shleifer & Vishny 1994, OpenAP #140 MeanRankRevGrowth |
| Data and construction inputs | Morningstar annual (twelve_months): total_revenue, total_assets, net_income; Morningstar snapshot: security exchange id; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | 0.754 / 1.600 / 1.356 |
| Best-six-month IC / return / alpha t | 2.830 / 3.365 / -2.720 |
| Largest correlation | 0.284 (sales_to_price) |
| Sharpe / target buy-and-hold Sharpe | 0.400 / 0.820 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. MeanRankRevGrowth, Lakonishok, Shleifer and Vishny (1994), OpenAP #140: (5 rank_t-12 + 4 rank_t-24 + 3 rank_t-36 + 2 rank_t-48 +; rank_t-60) / 15, rank being each month's descending rank of log revenue growth over 12 months (positive revenues), as OpenAP's; MeanRankRevGrowth.py, except that each lag's growth is ranked among the stocks that are SPY constituents when the signal is formed; (OpenAP ranks all CRSP firms each month; the constituents data start in July 2009). SignalDoc filter NYSE or [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign +1. Run: 17 June formations with values, from 2010-07-01, median 317 constituents with a value (min 303) after the NYSE/AMEX filter; snapshots from 2002-06 for the lags. Look-ahead check passed (window ending 2012-06-06). 2/4: return row through a 6-month window, copy check. IC 0.754 (best 2.83), return 1.6 (best 3.365), alpha 1.356 (best -2.72); copy check 0.284 (sales_to_price). Windows: IC none; return 2011-11-02 to 2012-05-17 (3.37); alpha none. Sub-period return t 1.146, -0.391, 1.970. Balance: long 10.0%, short 9.9%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #18: piotroski_fscore_spy

Meaning / matched source labels. PS — Piotroski F-score. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [PS]. Sum of nine indicator variables which are: 1 if net income (ib) greater 0; 1 if net cash flow (oancf) greater 0; 1 if return on assets (ib/at) increased relative to previous year; 1 if net cash flow greater net income; 1 if long-term debt to assets (dltt/at) declined over the previous year;  if current assets to current liabilities (act/lct) increased over the previous year; 1 if ebit/sale (ebit = ib + txt + xint) increased over the previous year; 1 if revenue to assets increased over the previous year; 1 if shrout $\leq$ shrout last year. Include highest quintile of book-to-market only.  Exclude if missing any of the input variables.

Ranking evidence. Tier B; latest ledger row 76; all recorded rows for this name: 76. Run date: 2026-11-09. Author: Zifan Zhang. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Piotroski (2000), Value Investing: The Use of Historical Financial Statement Information to Separate Winners from Losers, Journal of Accounting Research 38 (Supplement), 1-41 |
| Data and construction inputs | SPY's ETF-constituents universe history; point-in-time Morningstar Fundamental month-end snapshots (annual income statement, balance sheet and cash flow statement fields) |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The value's sign: long the above-average scores, short the below-average, the average out
    return np.sign(values) |
| Recorded sessions | 4344 |
| Full IC / return / alpha t | -0.154 / 1.266 / 1.457 |
| Best-six-month IC / return / alpha t | -2.811 / 3.486 / 3.118 |
| Largest correlation | 0.218 (operating_profitability_rd_adjusted) |
| Sharpe / target buy-and-hold Sharpe | 0.310 / 0.860 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. The targets: SPY's constituents on each date. Each universe row lists the members of the; session before its stamp, which is when they're known; stamp it at that session itself.; Formations: each month's last SPY session, except the latest, whose month isn't over.; A formation is known at its session's close: stamp it at the midnight after.; The latest Morningstar snapshot at or before each formation stamp, for the constituents; Each fiscal year as first seen, with the three statements' period [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude Code run 4. zifan-list-2 #4. Piotroski's F-score on all of SPY's constituents (the source applies it within high book-to-market; this entry applies it to all, so it is not a value bet). Nine 0/1 signals: ROA>0, CFO>0, ROA up, CFO/TA>ROA, leverage down, current ratio up, no share issuance, gross margin up, asset turnover up; ROA = net income before extraordinary items over total assets at the start of the year. Value = F-score minus that session's constituents' average F-score; rule the value's sign (long above-average, short below-average). Annual figures as first seen, used from four months after the fiscal year's end month for twelve months, the latest fiscal year winning; prior-year and two-years-back pairing only from records first seen by then. Passed the look-ahead check on the first run. IC row fails; return and alpha pass only in their best 6-month windows.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #19: liquidity_volume_to_market_value

Meaning / matched source labels. VolMkt — Volume to market equity. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [VolMkt]. Average monthly dollar trading volume (vol*abs(prc)) over the previous 12 months, scaled by market value of equity. Exclude if price less than 5.

Ranking evidence. Tier B; latest ledger row 133; all recorded rows for this name: 133. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Haugen & Baker 1996, OpenAP #72 VolMkt |
| Data and construction inputs | QC US Equities daily bars (raw closes and volumes) for SPY's constituents from one month before 2008-05; Morningstar snapshot: shares outstanding (month-end, from 2009-06); SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | -2.532 / 1.241 / 2.943 |
| Best-six-month IC / return / alpha t | -3.668 / 4.248 / 3.236 |
| Largest correlation | 0.840 (short_interest) |
| Sharpe / target buy-and-hold Sharpe | 0.310 / 0.850 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. VolMkt, Haugen and Baker (1996), OpenAP #72: the 12-month mean (at least 10 months) of monthly volume times month-end price, over; market value (shares outstanding times month-end price), as OpenAP's VolMkt.py. SignalDoc filter abs(prc) > 5. QC raw daily bars; (month volume summed, month-end close); Morningstar shares outstanding.; Common construction (batch 9, price signals): SPY's constituents from the ETF-constituents listing (members from the listing, as; some rows lack weights); daily bars [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign -1. Run: 17 June formations with values, from 2010-07-01, median 491 constituents with a value (min 438); the copy check covered 2,198 sessions. Look-ahead check passed (window ending 2012-06-06). 3/4: IC, return and alpha rows through 6-month windows (IC windows mixed, return windows all positive; full-period alpha t 2.943); copy check failed (0.840 with short_interest). IC -2.532 (best -3.668), return 1.241 (best 4.248), alpha 2.943 (best 3.236); copy check 0.840 (short_interest). Windows: IC 2011-01-31 to 2011-08-02 (3.05), 2014-04-16 to 2015-01-29 (-3.67) and 2016-04-07 to 2016-11-25 (-3.29); return 2011-02-08 to 2011-10-05 (3.84), 2015-01-26 to 2015-11-19 (4.25), 2016-12-01 to 2017-06-14 (3.42) and 2019-02-12 to 2019-08-30 (3.46); alpha 2024-10-28 to 2025-05-01 (3.24). Sub-period return t 2.621, 0.174, 0.003. Balance: long 10.2%, short 9.5%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #20: MomSeason11YrPlus

Meaning / matched source labels. MomSeason11YrPlus — Return seasonality years 11 to 15. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [MomSeason11YrPlus]. Average return in the same month over the preceding 11-15 years.

Ranking evidence. Tier B; latest ledger row 195; all recorded rows for this name: 18, 195. Run date: 2026-11-19. Author: Ruiming Li. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | all applicable historical SPY constituents; point-in-time membership |
| Reference / project | https://raw.githubusercontent.com/OpenSourceAP/CrossSection/master/Signals/pyCode/Predictors/MomSeason11YrPlus.py |
| Data and construction inputs | NativeadjustedUSdailycloses; SPYcalendar exactmonthends; historicalMorningstar exchange_id NYS/NYSE/ASE knownatend_time; historicalSPYETFmembership |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # Preset sign-timing fallback; source orientation already fixed in compute.
    return np.sign(values) |
| Recorded sessions | 4351 |
| Full IC / return / alpha t | 1.707 / 2.348 / 1.204 |
| Best-six-month IC / return / alpha t | 3.179 / 3.705 / 3.307 |
| Largest correlation | 0.281 (faber_10_month_sma_sector_etfs) |
| Sharpe / target buy-and-hold Sharpe | 0.570 / 0.820 |
| Recorded V3 screens passed | 4/4 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Heston & Sadka (2008), Table 2, years11–15 annual; OpenSourceAP exact lags.; Formation month m predicts m+1: source calendar lags 131,143,155,167,179.; Fixed SPY-universe adaptation, retaining source NYSE/AMEX listing restriction.; Membership is inclusion in the supplied listing; a missing weight is not an exit.; V3: keep original next-midnight membership availability stamps.; Exact common-calendar last session, not the stock's stale last observed bar.; Calendar index includes all months, so [Abridged; full specification in companion CSV.]

Source test notes and limitations. Run 3. V3 retest of historical Run 2; original factor definition, parameters and rule preserved. Membership timing, callable API, non-fill-forward history and documented snapshot availability corrected for V3. Original: /Users/liruiming/Documents/ChatGPT/4511/factor-finder/runs/run-2-momseason11yrplus-factor-cell.py Membership coverage correction: use actual constituent listings even where weight is missing, as documented in team ledger #89 (10,948 rows on 22 stamps). Known-at timestamps, original formula, targets, parameters and rule retained. Coverage diagnostics are printed for each compute window. Entirely empty factor timestamps are dropped by V3 and do not clear its prior held row. Independently verified statistical 4/4; all three significance rows pass only via selected126-observation windows (full t1.707,2.348,1.204). Frozen years11-15 sign-rule/PIT-SPY adaptation; costs pending. V3; look-ahead=passed (cutoff 2025-11-19). Prior record: {"ledger_number": "17", "local_result": "/Users/liruiming/Documents/ChatGPT/4511/factor-finder/runs/run-2-momseason11yrplus-result.json", "run": 2, "sheet": "Sheet1", "sheet_row": 18, "spreadsheet_id": "14d5DtGH_zGNoRmdJDzRYuLM-0WTnOoAJ91GGHK0H4kU", "template_version": "v2"}. ic passing-window stretches: 2018-12-04 to 2019-06-10 (best t=-3.11); 2026-04-22 to 2026-11-11 (best t=3.18). return passing-window stretches: 2026-04-24 to 2026-11-13 (best t=3.7). alpha passing-window stretches: 2026-03-25 to 2026-10-02 (best t=3.31).

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #21: shorting_flows_spy

Meaning. Short-sale flow intensity, built from the recorded shorting-flow feed and normalized/formed as specified below; flow is distinct from outstanding short interest.

Ranking evidence. Tier B; latest ledger row 72; all recorded rows for this name: 72. Run date: 2026-11-08. Author: Zifan Zhang. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Wang, Yan and Zheng (2020), "Shorting flows, public disclosure, and market efficiency", Journal of Financial Economics; the method follows Boehmer, Jones and Zhang (2008); earlier evidence Diether, Lee and Werner (2009) |
| Data and construction inputs | FINRAShortSaleVolume (Reg SHO daily off-exchange short and total volume, from 2018-08); SPY's ETF-constituents universe |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # Each session's portfolio: long the lowest-shorting quintile, short the highest
    quintile = pd.DataFrame(np.select([values >= 0.8, values <= 0.2], [1.0, -1.0], 0.0), index=values.index, columns=values.columns)
    # The position on a session is the average of the 20 portfolios formed over the 20 sessions before it, skipping the most recent day
    position = sum(quintile.shift(k) for k in range(1, 21)) / 20
    # Nothing is held before the first formation, and a target with no value for 20 sessions holds nothing
    history = values.notna().shift(1).fillna(False)
    for k in range(2, 21):
        history = history / values.notna().shift(k).fillna(False)
    return [Abridged; full specification in companion CSV.] |
| Recorded sessions | 2071 |
| Full IC / return / alpha t | 0.207 / 2.062 / 1.199 |
| Best-six-month IC / return / alpha t | -2.406 / 2.822 / 2.493 |
| Largest correlation | 0.859 (finra_short_sale_volume_short_volume_ratio_sma_21d) |
| Sharpe / target buy-and-hold Sharpe | 0.720 / 0.730 |
| Recorded V3 screens passed | 0 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. The targets: SPY's constituents on each date, known at the midnight after each session; Each day's FINRA short sale volume file, stamped 18:00 of its trade date when FINRA publishes it; One row per stock per trade date: keep the last of the day's deliveries when the file was revised; Attribute each row to the session of its trade date, stamped at the midnight after that session; The stock's short volume over the prior five sessions over its total volume, negated; Each value: the stock's rank [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude Code run 2, zifan-list-1 #3. Each day, the rank among SPY's constituents of the negated 5-session short-volume ratio; long the lowest-shorting quintile and short the highest, each day's portfolio held for 20 sessions after a skipped day, the position the average of the 20 formations. Uses FINRA's off-exchange reported volume only, as the entry's exception allows. The first run's look-ahead check flagged 0.0 positions where values were NaN at the frame's start; fixed by masking positions to NaN where no value in the prior 20 sessions. Copy check failed against the dataset's own finra short volume ratio factor.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #22: price_log_share_price

Meaning / matched source labels. Price — Price. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [Price]. Log of absolute value of price (prc).

Ranking evidence. Tier B; latest ledger row 166; all recorded rows for this name: 166. Run date: 2026-11-12. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Blume & Husic 1973, OpenAP #101 Price |
| Data and construction inputs | QC US Equities daily bars of SPY's constituents (raw closes); SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4346 |
| Full IC / return / alpha t | 4.867 / 1.169 / 1.195 |
| Best-six-month IC / return / alpha t | 3.764 / -3.384 / 2.976 |
| Largest correlation | -0.722 (intangible_return_bm) |
| Sharpe / target buy-and-hold Sharpe | 0.280 / 0.870 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Price, Blume and Husic (1973), OpenAP #101: the log of the month-end price, as OpenAP's Price.py (log(abs(prc))). QC raw daily; closes, the month's last one.; Common construction (batches 9-10, price signals): SPY's constituents from the ETF-constituents listing (members from the listing, as; some rows lack weights); daily bars of every constituent from QC's US Equities (adjusted closes for returns, raw closes and; volumes for prices, dollar volume and turnover); a month's values use that [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-12, batch 10 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 1, start month 12, sign -1. Run: daily bars for 907 symbols, 209 months, in 33 s. 208 formations with values, from 2009-08-01; constituents with a value per formation: median 502, min 495; total time 33 s. Look-ahead check passed with the template's Nov 12 check (window ending 2025-11-12, a year before the factor's last value), copied into 38962264 on Ringo's ask. 2/4: IC over the full period (4.867); return through its best 6-month window (-3.384); alpha failed; copy check failed (-0.722 with intangible_return_bm). IC 4.867 (best 3.764), return 1.169 (best -3.384), alpha 1.195 (best 2.976). Windows: IC: 2012-07-13 to 2013-03-28, best t-stat 3.71; 2013-04-11 to 2013-10-21, best t-stat 3.19; 2014-06-03 to 2014-12-03, best t-stat 3.18; 2016-07-01 to 2017-02-13, best t-stat 3.76; 2018-02-20 to 2018-11-06, best t-stat 3.46; 2021-11-30 to 2022-06-02, best t-stat 3.07 | Return series: 2012-11-21 to 2013-05-31, best t-stat 3.18; 2019-09-11 to 2020-03-18, best t-stat -3.38 | Alpha: none. Sub-period return t 0.947, -0.151, 1.207. Balance: long 10.1%, short 9.9%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #23: amihud_illiquidity_spy

Meaning / matched source labels. Illiquidity — Amihud's illiquidity. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [Illiquidity]. Past twelve month average of: daily return (abs(ret)) divided by turnover((abs(prc)*vol)

Ranking evidence. Tier B; latest ledger row 69; all recorded rows for this name: 69. Run date: 2026-11-08. Author: Zifan Zhang. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Amihud (2002), Illiquidity and stock returns: cross-section and time-series effects, Journal of Financial Markets 5(1), 31-56 |
| Data and construction inputs | SPY's ETF-constituents universe history; the constituents' daily adjusted closes and raw closes and volumes (qb.history, data_normalization_mode ADJUSTED and RAW) |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The value's sign: long the more illiquid half, short the less illiquid half
    return np.sign(values) |
| Recorded sessions | 4343 |
| Full IC / return / alpha t | 5.737 / 1.123 / 1.463 |
| Best-six-month IC / return / alpha t | 5.314 / -2.923 / -2.618 |
| Largest correlation | 0.847 (illiquidity) |
| Sharpe / target buy-and-hold Sharpe | 0.270 / 0.860 |
| Recorded V3 screens passed | 1 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. The targets: SPY's constituents on each date. Each universe row lists the members of the; session before its stamp, which is when they're known.; The constituents' adjusted closes, and their raw closes and volumes, from a year before the; universe's first date with members; Amihud's (2002) illiquidity measure: the year's average of |daily return| over dollar volume,; a year being 252 sessions; Only that session's constituents, before the cross-sectional rank, so a stock that joins SPY; later [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude Code run 1. Amihud's illiquidity: the year's average of |daily return| over dollar volume, ranked among each session's constituents minus 0.5, long the more illiquid half on the value's sign. Two earlier versions failed the look-ahead check because the cross-sectional rank was taken over every column before the session's own membership was applied, so a later member changed earlier ranks; masking to that session's constituents before ranking passed the check. The copy check fails: the dataset already holds an illiquidity factor (correlation 0.847); IC passes, the return and alpha rows do not.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #24: DelCOA

Meaning / matched source labels. DelCOA — Change in current operating assets. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [DelCOA]. Difference in current operating assets (total current assets (act) minus cash and short-term investments (che)) between years t-1 and t, scaled by average total assets (at) in years t-1 and t.

Ranking evidence. Tier B; latest ledger row 186; all recorded rows for this name: 8, 181, 186. Run date: 2026-11-19. Author: Ruiming Li. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | all applicable historical SPY constituents; point-in-time membership |
| Reference / project | Richardson et al. (2005); OpenSourceAP DelCOA.py and documented preprocessing; original Excel row12 |
| Data and construction inputs | QC historical SPY ETF membership; point-in-time Morningstar annual fields and FS/BS filing/period metadata; SPY calendar |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # Preset approved own-history expanding z-score; source orientation is in compute.
    # 126 finite daily own-target observations; no full-sample fit or cross-target statistic.
    average = values.expanding(min_periods=126).mean()
    deviation = values.expanding(min_periods=126).std(ddof=1)
    positions = ((values - average) / deviation.where(deviation > 0)).clip(-2.0, 2.0)
    return positions.where(values.notna()) |
| Recorded sessions | 4226 |
| Full IC / return / alpha t | 0.359 / 1.115 / 2.846 |
| Best-six-month IC / return / alpha t | -2.155 / 3.964 / -4.472 |
| Largest correlation | 0.561 (investment_ppe_inventory) |
| Sharpe / target buy-and-hold Sharpe | 0.270 / 0.830 |
| Recorded V3 screens passed | 3/4 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Richardson et al. (2005), OpenSourceAP DelCOA.py.; Annual preprocessing uses a 6-month fiscal-period embargo and 12-month carry.; Source-negative orientation is fixed before testing; monthly availability lag12.; Membership is inclusion in the supplied listing; a missing weight is not an exit.; Each row describes the preceding session but is known only at its supplied stamp.; V3: keep original next-midnight membership availability stamps.; 31 calendar months cover source 6-month embargo, annual [Abridged; full specification in companion CSV.]

Source test notes and limitations. Run 3. V3 retest of historical Run 2; original factor definition, parameters and rule preserved. Membership timing, callable API, non-fill-forward history and documented snapshot availability corrected for V3. Original: /Users/liruiming/Documents/ChatGPT/4511/factor-finder/runs/run-2-delcoa-factor-cell.py Membership coverage correction: use actual constituent listings even where weight is missing, as documented in team ledger #89 (10,948 rows on 22 stamps). Known-at timestamps, original formula, targets, parameters and rule retained. Coverage diagnostics are printed for each compute window. Entirely empty factor timestamps are dropped by V3 and do not clear its prior held row. Corrects Run 3 attempt 1 membership coverage; prior result /Users/liruiming/Documents/ChatGPT/4511/factor-finder/runs/run-3-delcoa-result.json; prior ledger receipt: Added as row 180 of the ledger; complete 21-column readback verified. V3; look-ahead=passed (cutoff 2025-11-19). Prior record: {"ledger_number": "7", "local_result": "/Users/liruiming/Documents/ChatGPT/4511/factor-finder/runs/run-2-delcoa-result.json", "run": 2, "sheet": "Sheet1", "sheet_row": 8, "spreadsheet_id": "14d5DtGH_zGNoRmdJDzRYuLM-0WTnOoAJ91GGHK0H4kU", "template_version": "v2"}. ic passing-window stretches: none. return passing-window stretches: 2010-09-28 to 2011-06-30 (best t=3.96); 2013-04-24 to 2013-12-31 (best t=3.15); 2017-07-07 to 2018-02-01 (best t=3.3); 2023-11-13 to 2024-05-14 (best t=-3.02). alpha passing-window stretches: 2019-10-03 to 2020-06-23 (best t=-4.47).

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #25: fundamental_enterprise_book_to_market

Meaning / matched source labels. EBM — Enterprise component of BM. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [EBM]. (ceq + che - dltt - dlc - dc - dvpa+ tstkp ) / (mve\_c + che - dltt - dlc - dc - dvpa+ tstkp). Exclude if price less than 5.

Ranking evidence. Tier B; latest ledger row 112; all recorded rows for this name: 112. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Penman, Richardson & Tuna 2007, OpenAP #99 EBM |
| Data and construction inputs | Morningstar annual (twelve_months): common_stock_equity, cash_cash_equivalents_and_marketable_securities, long_term_debt_and_capital_lease_obligation, current_debt_and_capital_lease_obligation, convertible_loans_total, total_assets, net_income; Morningstar snapshot: market cap, raw price; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | -0.903 / 1.345 / 1.114 |
| Best-six-month IC / return / alpha t | -2.382 / -2.805 / 3.812 |
| Largest correlation | 0.514 (volatility_21d) |
| Sharpe / target buy-and-hold Sharpe | 0.330 / 0.860 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. EBM, Penman, Richardson and Tuna (2007), OpenAP #99: enterprise book to market (ceq + temp) / (market value + temp), temp = che -; dltt - dlc - dc - dvpa + tstkp, as OpenAP's ZZ1_EBM_BPEBM.py. SignalDoc filter abs(prc) > 5. Morningstar has neither tstkp nor dvpa,; which OpenAP zero-fills, so both are 0. Morningstar (twelve_months): common_stock_equity,; cash_cash_equivalents_and_marketable_securities, long_term_debt_and_capital_lease_obligation,; current_debt_and_capital_lease_obligation, [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign +1. Run: 17 June formations with values, from 2010-07-01, median 484 constituents with a value (min 418); the copy check covered 2,973 sessions. Look-ahead check passed (window ending 2012-06-06). 2/4: alpha row through a 6-month window, copy check. IC -0.903 (best -2.382), return 1.345 (best -2.805), alpha 1.114 (best 3.812); copy check 0.514 (volatility_21d). Windows: IC none; return none; alpha 2020-11-05 to 2021-06-03 (3.81). Sub-period return t 0.455, -0.034, 2.116. Balance: long 9.9%, short 9.8%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #26: fundamental_net_payout_yield

Meaning / matched source labels. NetPayoutYield — Net Payout Yield. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [NetPayoutYield]. Gross payout is dividends (dvc) plus purchase of common and preferred stock (prstkc) plus max(pstkrv lagged 12 months minus pstkrv, 0). Equity issuance is sale of common and preferred stock (sstk) minus max(pstkrv minus pstkrv lagged 12 months, 0). NetPayoutYield is gross payout minus equity issuance, divided by mve_permco lagged 6 months. An unavailable preferred-stock difference contributes zero to both adjustments; missing flow inputs remain missing. Require finite nonzero yield and finite positive lagged market cap. Exclude financial firms based on SIC code, missing or nonpositive ceq, or less than 2 years in CRSP.

Ranking evidence. Tier B; latest ledger row 121; all recorded rows for this name: 121. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Boudoukh et al. 2007, OpenAP #107 NetPayoutYield |
| Data and construction inputs | Morningstar annual (twelve_months): common_stock_dividend_paid, repurchase_of_capital_stock, issuance_of_capital_stock, common_stock_equity, total_assets, net_income; Morningstar snapshot: market cap, SIC code; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | 2.363 / 2.142 / 1.097 |
| Best-six-month IC / return / alpha t | 3.399 / 2.878 / 3.502 |
| Largest correlation | 0.317 (sales_to_price) |
| Sharpe / target buy-and-hold Sharpe | 0.530 / 0.890 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. NetPayoutYield, Boudoukh, Michaely, Richardson and Roberts (2007), OpenAP #107: (dvc + prstkc + fall in preferred - (sstk - rise in; preferred)) / market value six months earlier, nonzero values only, excluding SIC 6000-6999, book equity not positive and firms; with fewer than 24 monthly observations, as OpenAP's NetPayoutYield.py. Morningstar has no pstkrv, so the preferred terms are 0; (OpenAP sets them to 0 when missing); observations are months with a fiscal year in use. Morningstar [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign +1. Run: 17 June formations with values, from 2010-07-01, median 250 constituents with a value (min 77); the cross-section is smaller than other entries because firms without a Morningstar common_stock_dividend_paid value drop out (OpenAP does not zero-fill dvc; Compustat reports 0 for non-payers), besides the SIC, book-equity and nonzero filters. Look-ahead check passed (window ending 2012-06-06). 3/4: IC and alpha rows through 6-month windows (both positive), copy check; return row failed (full 2.142, best 2.878). IC 2.363 (best 3.399), return 2.142 (best 2.878), alpha 1.097 (best 3.502); copy check 0.317 (sales_to_price). Windows: IC 2024-10-14 to 2025-04-23 (3.40); return none; alpha 2019-03-27 to 2019-10-09 (3.50). Sub-period return t 1.029, 1.393, 1.280. Balance: long 10.2%, short 9.7%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #27: VolumeTrend

Meaning / matched source labels. VolumeTrend — Volume Trend. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [VolumeTrend]. Rolling coefficient from regressing monthly trading volume on a linear time trend over a window of 60 months (require that at least 30 exist). Scale coefficient by 60-month average of trading volume.

Ranking evidence. Tier B; latest ledger row 205; all recorded rows for this name: 205. Run date: 2026-12-01. Author: Barbara Bai. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | Historical GP/coverage universe |
| Reference / project | https://github.com/OpenSourceAP/CrossSection |
| Data and construction inputs | QC adjusted returns; VolumeTrend uses raw share volume |
| Requested period / constructor arguments | 2023–2025; source sign and holding schedule fixed |
| Signal-to-position rule | Source quantile long-short V3 adaptation |
| Recorded sessions | 752 |
| Full IC / return / alpha t | -0.936 / 1.085 / 1.094 |
| Best-six-month IC / return / alpha t | -2.196 / 2.057 / -3.291 |
| Largest correlation | 0.586 |
| Sharpe / target buy-and-hold Sharpe | 0.628 / Not recorded |
| Recorded V3 screens passed | 2/4 |
| Backtest link | https://www.quantconnect.com/project/40272767/a39de804700b4195c9c495671e429f8b |

Source test notes and limitations. Research completed. Native transaction backtest queued; not a completed CAGR. Annualized arithmetic daily mean 1.995% before costs. Temporal truncation PASS. Historical GP/coverage universe; QC adjusted returns; no exact CRSP replication. IntMom uses EW instead of source VW. Exchange filters unavailable. VolumeTrend uses causal cross-sectional trimming. Official factor_research.py unchanged; main.py adds positions-key parameter. Negative best-window alpha is not positive alpha.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #28: fundamental_total_accruals

Meaning / matched source labels. TotalAccruals — Total accruals. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [TotalAccruals]. Before 1988: Change in net working capital ((act - che) - (lct - dlc)) plus change in net noncurrent assets ( (at - act - ivao) - (lt - dlc - dltt)) plus change in net financial assets ( (ivst + ivao - (dltt + dlc + pstk)). Starting in 1988: net income (ni) minus total, operating and investment cashflows (oancf, ivncf, fincf) plus stock sales minus repurchases and dividends (sstk, prstkc, dv)). Scaled by lagged total assets (at). Replace missings in ivao, ivst, dltt, dlc, pstk sstk, prstkc, dv with 0.

Ranking evidence. Tier B; latest ledger row 97; all recorded rows for this name: 97. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Richardson et al. 2005, OpenAP #29 TotalAccruals |
| Data and construction inputs | Morningstar annual (twelve_months): net_income, operating_cash_flow, investing_cash_flow, financing_cash_flow, issuance_of_capital_stock, repurchase_of_capital_stock, cash_dividends_paid, total_assets; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | 0.012 / 1.063 / 1.606 |
| Best-six-month IC / return / alpha t | 3.283 / 2.643 / 3.004 |
| Largest correlation | 0.183 (investment_ppe_inventory) |
| Sharpe / target buy-and-hold Sharpe | 0.260 / 0.860 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. TotalAccruals, Richardson, Sloan, Soliman and Tuna (2005), OpenAP #29: from 1990, ni - (oancf + ivncf + fincf) + (sstk -; prstkc - dv), over total assets 12 months earlier (sstk, prstkc, dv missing as 0), as OpenAP's TotalAccruals.py. Morningstar; (twelve_months): net_income, operating_cash_flow, investing_cash_flow, financing_cash_flow, issuance_of_capital_stock,; repurchase_of_capital_stock (size), cash_dividends_paid (size), total_assets.; Common construction (batch 9): SPY's constituents [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign -1. Run: 17 June formations with values, from 2010-07-01, median 484 constituents with a value (min 433). Look-ahead check passed (window ending 2012-06-06). 3/4: IC and alpha rows through 6-month windows (alpha best 3.004), copy check; return row failed. IC 0.012 (best 3.283), return 1.063 (best 2.643), alpha 1.606 (best 3.004); copy check 0.183 (investment_ppe_inventory). Windows: IC 2025-11-20 to 2026-06-02 (3.28); return none; alpha 2023-05-16 to 2023-11-13 (3.00). Sub-period return t 1.078, 0.771, 0.247. Balance: long 10.0%, short 9.9%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #29: fundamental_change_long_term_investment

Meaning / matched source labels. DelLTI — Change in long-term investment. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [DelLTI]. Difference in investment and advances (ivao) between years t-1 and t, scaled by average total assets (at) in years t-1 and t.

Ranking evidence. Tier B; latest ledger row 117; all recorded rows for this name: 117. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Richardson et al. 2005, OpenAP #87 DelLTI |
| Data and construction inputs | Morningstar annual (twelve_months): investments_and_advances, total_assets, net_income; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | -0.223 / 1.046 / 1.392 |
| Best-six-month IC / return / alpha t | -2.136 / 2.594 / 2.480 |
| Largest correlation | -0.229 (cash_based_operating_profitability) |
| Sharpe / target buy-and-hold Sharpe | 0.260 / 0.860 |
| Recorded V3 screens passed | 1 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. DelLTI, Richardson, Sloan, Soliman and Tuna (2005), OpenAP #87: 12-month change in investments and advances (ivao) over the; average of total assets now and 12 months earlier, as OpenAP's DelLTI.py. Morningstar (twelve_months): investments_and_advances; (zero-filled), total_assets.; Common construction (batch 9): SPY's constituents from the ETF-constituents listing (stamps kept; members from the listing, as; some rows lack weights); Morningstar month-end snapshots, each fiscal year or quarter [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign -1. Run: 17 June formations with values, from 2010-07-01, median 484 constituents with a value (min 433). Look-ahead check passed (window ending 2012-06-06). 1/4: none of the first three rows. IC -0.223 (best -2.136), return 1.046 (best 2.594), alpha 1.392 (best 2.48); copy check -0.229 (cash_based_operating_profitability). Windows: none. Sub-period return t -0.923, 1.719, 0.677. Balance: long 10.0%, short 10.0%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #30: fundamental_change_net_financial_assets

Meaning / matched source labels. DelNetFin — Change in net financial assets. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [DelNetFin]. Compute the sum of short-term investments (ivst) and investments and advances (ivao) minus the sum of long-term debt (dltt), debt in current liabilities (dlc) and preferred stock capital. Divide the difference between the current and one-year lagged sum by total assets (at) averaged over the current and previous fiscal years.

Ranking evidence. Tier B; latest ledger row 98; all recorded rows for this name: 98. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Richardson et al. 2005, OpenAP #33 DelNetFin |
| Data and construction inputs | Morningstar annual (twelve_months): other_short_term_investments, investments_and_advances, long_term_debt_and_capital_lease_obligation, current_debt_and_capital_lease_obligation, preferred_stock, total_assets, net_income; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | 0.224 / 1.620 / 0.979 |
| Best-six-month IC / return / alpha t | -2.519 / 3.170 / -2.605 |
| Largest correlation | 0.218 (investment_to_revenue_vs_own_mean) |
| Sharpe / target buy-and-hold Sharpe | 0.400 / 0.860 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. DelNetFin, Richardson, Sloan, Soliman and Tuna (2005), OpenAP #33: change from 12 months earlier in (ivst + ivao) - (dltt + dlc +; pstk), pstk missing as 0, over the average of total assets now and 12 months earlier, as OpenAP's DelNetFin.py. Morningstar; (twelve_months): other_short_term_investments, investments_and_advances, long_term_debt_and_capital_lease_obligation,; current_debt_and_capital_lease_obligation, preferred_stock, total_assets.; Common construction (batch 9): SPY's constituents [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign +1. Run: 17 June formations with values, from 2010-07-01, median 476 constituents with a value (min 419). Look-ahead check passed (window ending 2012-06-06). 2/4: return row through a 6-month window, copy check. IC 0.224 (best -2.519), return 1.62 (best 3.17), alpha 0.979 (best -2.605); copy check 0.218 (investment_to_revenue_vs_own_mean). Windows: IC none; return 2013-04-24 to 2013-10-29 (3.17); alpha none. Sub-period return t 0.932, 1.054, 0.855. Balance: long 10.0%, short 9.9%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #31: price_long_run_reversal_13m_36m

Meaning / matched source labels. LRreversal — Long-run reversal. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [LRreversal]. Stock return between months t-36 and t-13.

Ranking evidence. Tier B; latest ledger row 163; all recorded rows for this name: 163. Run date: 2026-11-12. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | De Bondt & Thaler 1985, OpenAP #93 LRreversal |
| Data and construction inputs | QC US Equities daily bars of SPY's constituents (adjusted closes from 2006-04); SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4346 |
| Full IC / return / alpha t | 1.205 / 0.965 / 1.602 |
| Best-six-month IC / return / alpha t | -3.693 / -3.912 / 3.765 |
| Largest correlation | -0.529 (composite_equity_issuance_5y) |
| Sharpe / target buy-and-hold Sharpe | 0.230 / 0.870 |
| Recorded V3 screens passed | 4 |
| Backtest link | https://www.quantconnect.cloud/backtest/58fd1c79fe290e28ad62b84d297d7ba0/?theme=chrome |

Recorded compute annotations. LRreversal, De Bondt and Thaler (1985), OpenAP #93: the compounded return over months t-36 to t-13, as OpenAP's LRreversal.py,; with a listed month's missing return as 0 and missing when any of the 24 months is unlisted. QC adjusted daily closes from 2006-04.; Common construction (batches 9-10, price signals): SPY's constituents from the ETF-constituents listing (members from the listing, as; some rows lack weights); daily bars of every constituent from QC's US Equities (adjusted closes for [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-12, batch 10 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 1, start month 12, sign -1. Earlier result: Chenyang posted LRreversal in Slack on Oct 16 (V1 template, before the ledger), 0/4; its backtest showed a September 2024 equity jump that the post left unexplained. Run: daily bars for 907 symbols, 246 months, in 37 s. 208 formations with values, from 2009-08-01; constituents with a value per formation: median 491, min 478; total time 37 s. Look-ahead check passed with the template's Nov 12 check (window ending 2025-11-12, a year before the factor's last value), copied into 38962264 on Ringo's ask. 4/4: IC through its best 6-month window [Middle narrative abridged; full source notes in CSV.]  diagnostics (cell 6, not retests): plain daily t 0.965, 0.211 without the top 0.1% of days (5 days); positive in 10 of 18 calendar years; long leg t 2.707, short leg t -2.76; t without Paramount (VIAC) rows 0.224 (652 rows); largest annual contribution by target +0.0051 (VIAC), smallest -0.0003 (NVDA). Sharpe ratios before costs. All four rows passed: saved and backtested on Ringo's ask (Nov 12), from a rerun on Nov 12; the rerun printed the same tests table as this row. Saved as 20261112-221822 (traded as is). Backtest 58fd1c79fe290e28ad62b84d297d7ba0 in project 38962264, save 20261112-221822 (named in its first log line): Sharpe ratio after costs 0.286 vs buy-and-hold of the targets 0.844 over the same 4284 sessions (reported only: V3 no longer requires beating buy-and-hold). LEAN statistics: net profit 11.82%, drawdown 6%, 54226 trades. Public link in column W once it is made public.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #32: fundamental_taxable_income_to_income

Meaning / matched source labels. Tax — Taxable income to income. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [Tax]. Ratio of Taxes paid and tax share of net income. Numerator is defined as the sum of foreign (txfo) and federal (txfed) income taxes. If either one is missing, numerator is defined as total taxes (txt) minus deferred taxes (txdi). Denominator is the product of the prevailing tax rate and net income (ib). Tax rate is .48 before 1979, .46 from 1979 to 1986, .4 in 1987, .34 between 1988 and 1992 and .35 from 1993 onwards. If net income is negative, and the numerator is positive, tax is defined as 1. Exclude if price less than 5.

Ranking evidence. Tier B; latest ledger row 115; all recorded rows for this name: 115. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Lev & Nissim 2004, OpenAP #77 Tax |
| Data and construction inputs | Morningstar annual (twelve_months): tax_provision, deferred_income_tax, net_income, net_income_discontinuous_operations, total_assets; Morningstar snapshot: raw price; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | 1.903 / 1.061 / 0.948 |
| Best-six-month IC / return / alpha t | 3.076 / 2.989 / 3.016 |
| Largest correlation | 0.394 (gross_profits_to_assets) |
| Sharpe / target buy-and-hold Sharpe | 0.260 / 0.860 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Tax, Lev and Nissim (2004), OpenAP #77: taxes paid over the tax share of net income, as OpenAP's Tax.py. Morningstar has no; txfo or txfed, so the numerator is txt - txdi, over the 35% rate (1993 on) times ib; 1 when ib is 0 with any tax, when the; ratio is missing with ib <= 0, and when ib <= 0 with txt > txdi or with txt or txdi nonzero (OpenAP's conditions with txfo and; txfed missing). SignalDoc filter abs(prc) > 5. Morningstar (twelve_months): tax_provision (sign flipped: stored [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign +1. Run: 17 June formations with values, from 2010-07-01, median 466 constituents with a value (min 414). Look-ahead check passed (window ending 2012-06-06). 3/4: IC and alpha rows through 6-month windows (both positive), copy check; return row failed (best 2.989). IC 1.903 (best 3.076), return 1.061 (best 2.989), alpha 0.948 (best 3.016); copy check 0.394 (gross_profits_to_assets). Windows: IC 2022-07-12 to 2023-03-03 (3.08); return none; alpha 2026-03-17 to 2026-09-15 (3.02). Sub-period return t 1.740, 0.954, -0.562. Balance: long 10.1%, short 9.9%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #33: fundamental_capex_growth_three_year

Meaning / matched source labels. grcapx3y — Change in capex (three years). The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [grcapx3y]. Capital expenditures (capx) divided by the sum of capital expenditures from year - 1, year -2, and year -3.   If capx is missing, replace with annual change in property, plant and equipment (ppent).

Ranking evidence. Tier B; latest ledger row 107; all recorded rows for this name: 107. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Anderson & Garcia-Feijoo 2006, OpenAP #52 grcapx3y |
| Data and construction inputs | Morningstar annual (twelve_months): capital_expenditure, net_ppe, total_assets, net_income; Morningstar snapshot: raw price; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | 1.018 / 0.929 / 2.109 |
| Best-six-month IC / return / alpha t | 2.701 / 2.884 / 3.511 |
| Largest correlation | 0.500 (investment_to_revenue_vs_own_mean) |
| Sharpe / target buy-and-hold Sharpe | 0.230 / 0.860 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. grcapx3y, Anderson and Garcia-Feijoo (2006), OpenAP #52: capx over the average of capx 12, 24 and 36 months earlier on the monthly; panel, capx replaced by the 12-month change in ppent when missing for firms at least 24 months old, as OpenAP's; ZZ1_grcapx_grcapx1y_grcapx3y.py. Firm age counts months with a Morningstar snapshot from 2004-06 (OpenAP: months in CRSP).; Morningstar (twelve_months): capital_expenditure, net_ppe.; Common construction (batch 9): SPY's constituents from the [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign -1. Run: 17 June formations with values, from 2010-07-01, median 468 constituents with a value (min 413); snapshots from 2004-06 for the 36-month lag. Look-ahead check passed (window ending 2012-06-06). 2/4: alpha row through 6-month windows (mixed directions), copy check. IC 1.018 (best 2.701), return 0.929 (best 2.884), alpha 2.109 (best 3.511); copy check 0.500 (investment_to_revenue_vs_own_mean). Windows: IC none; return none; alpha 2020-03-12 to 2020-09-10 (-3.01) and 2023-08-10 to 2024-08-26 (3.51). Sub-period return t 0.843, -1.027, 1.731. Balance: long 10.0%, short 9.9%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #34: fundamental_cash_productivity

Meaning / matched source labels. Cash — Cash to assets; CashProd — Cash Productivity. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [Cash]. Ratio of quarterly cash and short-term investments (cheq) and total assets (atq).

Original source definition [CashProd]. Calculate market value of equity (mve_c) as absolute price (prc) times number of shares outstanding (shrout). Cash productivity is equal to the difference between mve_c and total assets (at) divided by cash and short-term investments (che).

Ranking evidence. Tier B; latest ledger row 44; all recorded rows for this name: 44. Run date: 2026-10-27. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Chandrashekar & Rao 2009, OpenAP #80 CashProd |
| Data and construction inputs | SPY ETF-constituents universe; Morningstar Fundamental month-end snapshots: balance_sheet.total_assets and cash_cash_equivalents_and_marketable_securities (twelve_months), period_ending_date, market_cap; SPY daily bars for the formation dates |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4334 |
| Full IC / return / alpha t | 1.287 / 0.996 / 0.927 |
| Best-six-month IC / return / alpha t | 3.827 / -3.190 / 2.313 |
| Largest correlation | -0.023 (technical_mom_12m_off_season) |
| Sharpe / target buy-and-hold Sharpe | 0.240 / 0.870 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. CashProd, Chandrashekar and Rao (2009), OpenAP #80: market value of equity minus total assets, over cash and short-term; investments, (mve - at) / che, as OpenAP's CashProd.py builds it. As in OpenAP's m_aCompustat, a fiscal year's accounts; are used from six months after its end month, for twelve months, the latest fiscal year winning, and a missing che; counts as 0, which leaves the ratio without a value; market value is the formation month's. Point in time: the accounts; come from [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-10-27. Rule: the list's decile rule (long the top tenth, short the bottom tenth of the signed percentile rank among the session's SPY constituents); OpenAP sign -1. Timing as OpenAP's m_aCompustat; point in time from Morningstar month-end snapshots, each fiscal year as first seen; market cap from the formation's snapshot. Cash and short-term investments are missing for 9.4% of 14,587 fiscal years and zero for 0.1%; OpenAP's m_aCompustat counts a missing che as 0, which leaves those firms without a value (a ratio over 0). SignalDoc's Portfolio Period is 1 month, as tested. Held 428 targets a session; results from 2009-07. 3/4: the alpha row failed (full-period 0.927, best 6-month 2.313); IC and return passed only through best 6-month windows of opposite signs (3.827, -3.19); full-period 1.287, 0.996. Balance check (cell 6): on average 10.1% of valued constituents long and 9.9% short, both sides on every session. Sharpe ratios before costs. Turnover 0.4% a session. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #35: liquidity_zero_trade_days_1m

Meaning / matched source labels. zerotrade1M — Days with zero trades. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [zerotrade1M]. In each month, count the number of days with no trades. Define zerotrade as the number of days without trades plus (the sum of monthly turnover (vol/shrout) divided by 48*10$^5$), multiplied by 21/number of trading days per month. Take 1-month average.

Ranking evidence. Tier B; latest ledger row 134; all recorded rows for this name: 134. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Liu 2006, OpenAP #85 zerotrade1M |
| Data and construction inputs | QC US Equities daily bars (raw closes and volumes) for SPY's constituents from one month before 2008-11; Morningstar snapshot: shares outstanding, security exchange id (month-end, from 2008-11); SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4238 |
| Full IC / return / alpha t | -1.537 / 0.895 / 1.890 |
| Best-six-month IC / return / alpha t | -3.089 / 3.154 / -2.762 |
| Largest correlation | 0.773 (short_interest) |
| Sharpe / target buy-and-hold Sharpe | 0.220 / 0.770 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. zerotrade1M, OpenAP #85: turnover-adjusted zero-trading days over one month (LM1) of; Liu (2006), as OpenAP's ZZ1_zerotrade_zerotradeAlt1_zerotradeAlt12.py: (zero-volume days + (1 / turnover) / 480000) x 21 / days,; over the month, turnover being the sum of daily volume / shares outstanding (in thousands, as CRSP's shrout), the value at; month t from the month ending at t-1 (OpenAP's lag). SignalDoc filter exchcd == 1: NYSE only, from Morningstar's security exchange; id. QC raw daily bars (a [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 12, sign +1. Run: 17 December formations with values, from 2010-01-01, median 343 NYSE constituents with a value (min 334); the copy check covered 2,198 sessions. The first execution stopped before the test on a kernel restart (NameError for research); cell 2 was rerun, no row for that execution. Look-ahead check passed (window ending 2012-06-06). 2/4: IC and return rows through 6-month windows (IC negative, return positive); alpha row failed (best -2.762) and copy check failed (0.773 with short_interest). IC -1.537 (best -3.089), return 0.895 (best 3.154), alpha 1.89 (best -2.762); copy check 0.773 (short_interest). Windows: IC 2012-07-23 to 2013-01-31 (-3.09) and 2018-04-23 to 2018-10-18 (-3.02); return 2011-02-18 to 2011-08-22 (3.15), 2016-12-05 to 2017-06-08 (3.02) and 2019-02-15 to 2019-08-27 (3.13); alpha none. Sub-period return t 1.255, 0.272, 0.211. Balance: long 10.3%, short 9.4%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #36: price_momentum_off_season_11y_15y

Meaning / matched source labels. MomOffSeason11YrPlus — Off season reversal years 11 to 15. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [MomOffSeason11YrPlus]. Average return in other months over the preceding 11-15 years.

Ranking evidence. Tier B; latest ledger row 176; all recorded rows for this name: 176. Run date: 2026-11-12. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Heston & Sadka 2008, OpenAP #135 MomOffSeason11YrPlus |
| Data and construction inputs | QC US Equities daily bars of SPY's constituents (adjusted closes from 1998-01); Morningstar snapshot: security exchange id; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4346 |
| Full IC / return / alpha t | 1.027 / 1.199 / 0.859 |
| Best-six-month IC / return / alpha t | 3.214 / -3.612 / -3.474 |
| Largest correlation | -0.317 (volatility_21d) |
| Sharpe / target buy-and-hold Sharpe | 0.290 / 0.830 |
| Recorded V3 screens passed | 4 |
| Backtest link | https://www.quantconnect.cloud/backtest/364a970ed937422209d6bf38307539fe/?theme=chrome |

Recorded compute annotations. MomOffSeason11YrPlus, Heston and Sadka (2008), OpenAP #135: the mean monthly return over lags 120 to 179 months, leaving out; the same-calendar-month lags ((lag + 1) divisible by 12), over the lags available, as OpenAP's MomOffSeason11YrPlus.py, with a listed month's; missing return as 0. SignalDoc filter NYSE or AMEX (exchcd 1, 2), from Morningstar's security exchange id. QC adjusted daily closes; from 1998-01 (OpenAP: CRSP from 1926), so early values average fewer lags.; Common construction [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-12, batch 10 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 1, start month 6, sign -1. Adaptations (code comments): QC data from 1998, so early values average fewer lags; NYSE/AMEX filter from Morningstar's exchange id. Run: daily bars for 907 symbols, 346 months, in 42 s. 146826 snapshot rows, total 49 s. 208 formations with values, from 2009-08-01; constituents with a value per formation: median 313, min 296; total time 49 s. Look-ahead check passed with the template's Nov 12 check (window ending 2025-11-12, a year before the factor's last value), copied into 38962264 on Ringo's ask. 4/4: IC through its best 6-month window (3.214); return [Middle narrative abridged; full source notes in CSV.] te diagnostics (cell 6, not retests): plain daily t 1.199, 1.094 without the top 0.1% of days (5 days); positive in 11 of 18 calendar years; long leg t 3.325, short leg t -2.53; t without Paramount (VIAC) rows 1.199 (0 rows); largest annual contribution by target +0.0003 (SLB), smallest -0.0004 (CMG). Sharpe ratios before costs. All four rows passed: saved and backtested on Ringo's ask (Nov 12), from a rerun on Nov 12; the rerun printed the same tests table as this row. Saved as 20261112-224525 (traded as is). Backtest 364a970ed937422209d6bf38307539fe in project 38962264, save 20261112-224525 (named in its first log line): Sharpe ratio after costs 0.258 vs buy-and-hold of the targets 0.801 over the same 4284 sessions (reported only: V3 no longer requires beating buy-and-hold). LEAN statistics: net profit 3.218%, drawdown 4.6%, 27480 trades. Public link in column W once it is made public.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #37: fundamental_net_external_financing

Meaning / matched source labels. XFIN — Net external financing. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [XFIN]. Sale of common stock (sstk) minus dividends (dv) minus purchase of common stock (prstkc) plus long-term debt issuance (dltis) minus long-term debt reductions (dltr). Scaled by total assets (at).

Ranking evidence. Tier B; latest ledger row 100; all recorded rows for this name: 100. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Bradshaw, Richardson & Sloan 2006, OpenAP #37 XFIN |
| Data and construction inputs | Morningstar annual (twelve_months): issuance_of_capital_stock, cash_dividends_paid, repurchase_of_capital_stock, long_term_debt_issuance, long_term_debt_payments, net_short_term_debt_issuance, total_assets, net_income; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | -0.299 / 1.730 / 0.849 |
| Best-six-month IC / return / alpha t | -3.219 / 2.613 / -2.609 |
| Largest correlation | 0.526 (gross_profits_to_assets) |
| Sharpe / target buy-and-hold Sharpe | 0.430 / 0.850 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. XFIN, Bradshaw, Richardson and Sloan (2006), OpenAP #37: (sstk - dv - prstkc + dltis - dltr + dlcch) / total assets, dlcch; missing as 0, as OpenAP's XFIN.py. Morningstar (twelve_months): issuance_of_capital_stock, cash_dividends_paid (size),; repurchase_of_capital_stock (size), long_term_debt_issuance, long_term_debt_payments (size), net_short_term_debt_issuance,; total_assets.; Common construction (batch 9): SPY's constituents from the ETF-constituents listing (stamps kept; members from the [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign -1. Run: 17 June formations with values, from 2010-07-01, median 429 constituents with a value (min 342). Look-ahead check passed (window ending 2012-06-06). 2/4: IC row through a 6-month window, copy check. IC -0.299 (best -3.219), return 1.73 (best 2.613), alpha 0.849 (best -2.609); copy check 0.526 (gross_profits_to_assets). Windows: IC 2013-12-10 to 2014-07-16 (-3.22); return none; alpha none. Sub-period return t 0.758, 1.665, 0.656. Balance: long 10.2%, short 9.8%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #38: short_interest_finra_spy_quintiles

Meaning / matched source labels. ShortInterest — Short Interest. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [ShortInterest]. Short-interest from Compustat (shortint) scaled by shares outstanding (shrout). Short-interest data are available bi-weekly with a four day lag. We use the mid-month observation to make sure data would be available in real time.

Ranking evidence. Tier B; latest ledger row 5; all recorded rows for this name: 5. Run date: 2026-10-22. Author: Xiafei Zeng. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | historical SPY constituents |
| Reference / project | Quantconnect factor catalog entry 151 ShortInterest; Dechow, Hutton, Meulbroek and Sloan (2001), Short-sellers, fundamental analysis, and stock returns; OpenSourceAP ShortInterest.py and SignalDoc.csv |
| Data and construction inputs | FINRAShortInterest reported short shares; point-in-time Morningstar company_profile.share_class_level_shares_outstanding; historical SPY ETF membership |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # OpenAP SignalDoc: equal-weight monthly long/short quintiles (LS Quantile=0.2).
    # Values are centered ranks: low short interest is high value.
    return pd.DataFrame(
        np.select([values >= 0.3, values <= -0.3], [1.0, -1.0], 0.0),
        index=values.index, columns=values.columns
    ).where(values.notna()) |
| Recorded sessions | 2191 IC/return; 2188 alpha/correlation |
| Full IC / return / alpha t | -1.577 / 0.848 / 2.263 |
| Best-six-month IC / return / alpha t | -3.476 / 3.337 / 3.753 |
| Largest correlation | 0.048 (fundamental_earning_yield) |
| Sharpe / target buy-and-hold Sharpe | 0.290 / 0.660 |
| Recorded V3 screens passed | 4/4 |
| Backtest link | https://www.quantconnect.cloud/backtest/6941ec38249d967a3aa89d65d50dc828/?theme=chrome |

Recorded compute annotations. Quantconnect factor entry 151, Dechow et al. (2001), OpenAP ShortInterest.; Same short-shares/share-class-shares ratio; FINRA/Morningstar and historical; SPY constituents replace the original Compustat/CRSP providers and sample.; Bulk DataFrame history can return conflicting mapped-ticker rows. Resolve; each conflict from the typed single-security history at that same EndTime.; Never pick the larger/smaller value or discard a target based on performance.; Month-end formation uses the prior [Abridged; full specification in companion CSV.]

Source test notes and limitations. Codex run 2; actual research attempt 2, session-state reconstruction before saving the cost backtest; unchanged compute/rule source hashes and parameters, no retuning. 654 valid targets and 52118 stock-month observations versus 653/52013 originally; coverage difference cause not independently verified. Research 4/4 passes via best-126-session windows. THIS is the research state used for save 20261022-185941. Monthly low-short-interest quintile long, high quintile short; cross-sectional ranks in compute, rule uses own current value. Not original Compustat/CRSP sample replication. 8 conflicting FINRA keys resolved with typed history; extreme ratios not individually audited. Related cost backtest 6941ec38249d967a3aa89d65d50dc828 in xf project 38296815, save 20261022-185941: total return +4.947%, fees USD154201.23, max drawdown 5.6%; cost-test Sharpe 0.318 vs buy-and-hold 0.639 over 2129 sessions, FIFTH TEST FAILS, actual backtest ends 2026-07-24. Public-link verification pending.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #39: fundamental_net_debt_to_price

Meaning / matched source labels. NetDebtPrice — Net debt to price. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [NetDebtPrice]. Long-term debt (dltt) plus debt in current liabilities (dlc) plus preferred stock (pstk) plus preferred dividends in arrears (dvpa) minus treasury stock (tstkp) minus cash and short-term investments (che), scaled by market value of equity. Exclude if SIC between 6000 and 6999, or if missing value for total assets (at), net income (ib), common shares outstanding (csho), book value of equity (ceq) or price close fiscal year (prcc\_f).  Keep only 3rd B/M Quintile, following Table 4 (and in contrast to Table 1).

Ranking evidence. Tier B; latest ledger row 125; all recorded rows for this name: 125. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Penman, Richardson & Tuna 2007, OpenAP #125 NetDebtPrice |
| Data and construction inputs | Morningstar annual (twelve_months): long_term_debt_and_capital_lease_obligation, current_debt_and_capital_lease_obligation, preferred_stock, cash_cash_equivalents_and_marketable_securities, net_income, net_income_discontinuous_operations, common_stock_equity, total_assets; Morningstar snapshot: market cap, SIC code, shares outstanding, raw price; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | -2.338 / 1.228 / 0.847 |
| Best-six-month IC / return / alpha t | -3.534 / 3.042 / -4.343 |
| Largest correlation | 0.391 (gross_profits_to_assets) |
| Sharpe / target buy-and-hold Sharpe | 0.300 / 0.850 |
| Recorded V3 screens passed | 4 |
| Backtest link | https://www.quantconnect.cloud/backtest/2972a75aee7719668edf6518c1709b75/?theme=chrome |

Recorded compute annotations. NetDebtPrice, Penman, Richardson and Tuna (2007), OpenAP #125: (dltt + dlc + pstk + dvpa - tstkp - che) / market value, excluding; SIC 6000-6999 and firms missing at, ib, csho, ceq or prcc_f, kept only in the 3rd to 5th quintile of log(ceq / market value); that month, as OpenAP's NetDebtPrice.py (quintiles among that month's SPY constituents). Morningstar has neither dvpa nor tstkp; (OpenAP zero-fills both: 0). Morningstar (twelve_months): long_term_debt_and_capital_lease_obligation,; [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign -1. Run: 17 June formations with values, from 2010-07-01, median 150 constituents with a value (min 130) after the SIC, missing-item and book-to-market filters. The first run failed the look-ahead check (66,980 of 67,467 rows stamped before 2012-06-06 differed): the book-to-market quintiles ranked every symbol in the panel, including stocks that join SPY later; fixed by ranking only each month's constituents (no row for the failed run). Look-ahead check passed (window ending 2012-06-06). 4/4: every row only through best 6-month windows, in mixed directions [Middle narrative abridged; full source notes in CSV.] d; retained in source ledger.] Sharpe ratios before costs. All four rows passed: pass-gate diagnostics in the report; saved and backtested on Ringo's ask (Nov 11-12), from a rerun on Nov 12 with data through Nov 11 and the shared dataset regenerated Nov 11 (39 factors); the rerun printed IC -2.369 (best -3.533), return 1.245 (best 3.042), alpha 0.824 (best -4.258), copy check 0.392 (gross_profits_to_assets), Sharpe 0.31 vs 0.86 over 4116 sessions, still 4/4. Saved as 20261112-144136 (positions traded as they are). Backtest 2972a75aee7719668edf6518c1709b75 in project 38962264, save 20261112-144136 (named in its first log line): Sharpe ratio after costs 0.157 vs buy-and-hold of the targets 0.827 over the same 4054 sessions (reported only: V3 no longer requires beating buy-and-hold). LEAN statistics: net profit 2.95%, drawdown 4.8%, 6442 trades. Public link in column W (made public Nov 12).

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #40: fundamental_percent_total_accruals

Meaning / matched source labels. PctTotAcc — Percent Total Accruals. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [PctTotAcc]. Net income (ni) minus (purchase of common and preferred stock (prstkcc) minus sale of common and preferred stock (sstk) plus dividends (dvt), cash flow from operations (oancf), from financing (fincf) and investment (ivncf)). Scaled by absolute value of net income.

Ranking evidence. Tier B; latest ledger row 120; all recorded rows for this name: 120. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Hafzalla, Lundholm & Van Winkle 2011, OpenAP #95 PctTotAcc |
| Data and construction inputs | Morningstar annual (twelve_months): net_income, repurchase_of_capital_stock, issuance_of_capital_stock, cash_dividends_paid, operating_cash_flow, financing_cash_flow, investing_cash_flow, total_assets; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | 0.159 / 0.839 / 1.351 |
| Best-six-month IC / return / alpha t | -2.618 / 2.474 / 2.852 |
| Largest correlation | -0.168 (int_mom) |
| Sharpe / target buy-and-hold Sharpe | 0.210 / 0.860 |
| Recorded V3 screens passed | 1 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. PctTotAcc, Hafzalla, Lundholm and Van Winkle (2011), OpenAP #95: (ni - (prstkcc - sstk + dvt + oancf + fincf + ivncf)) / |ni|,; as OpenAP's PctTotAcc.py (prstkcc, sstk and dvt zero-filled upstream). Morningstar (twelve_months): net_income,; repurchase_of_capital_stock (size) for prstkcc, issuance_of_capital_stock, cash_dividends_paid (size, zero-filled as dvt),; operating_cash_flow, financing_cash_flow, investing_cash_flow.; Common construction (batch 9): SPY's constituents from the [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign -1. Run: 17 June formations with values, from 2010-07-01, median 488 constituents with a value (min 438); the copy check covered 2,973 sessions. Look-ahead check passed (window ending 2012-06-06). 1/4: none of the first three rows. IC 0.159 (best -2.618), return 0.839 (best 2.474), alpha 1.351 (best 2.852); copy check -0.168 (int_mom). Windows: none. Sub-period return t 1.416, -0.189, 0.268. Balance: long 10.0%, short 9.9%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #41: fundamental_intangible_return_earnings

Meaning / matched source labels. cfp — Operating Cash flows to price; IntanEP — Intangible return using EP. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [cfp]. Operating cash-flow (oancf) divided by market value of equity. If operating cash-flow is missing, replace by difference betwee net income (ib) and level of accruals, where the latter is the annual change in current assets (act) minus the annual change in cash and short-term investments (che), minus the annual change in current liabilities (lct) plus the annual change in debt in current liabilities (dlc) plus the annual change in payable income taxes (txp) plus depreciation (dp).

Original source definition [IntanEP]. In each month, run a cross-sectional regression of a firm's five-year stock return on the 5 year lagged log EP, where EP = income before extraordinary items (ib)/market value of equity, and a constructed regressor that is the change in log EP from 5 years ago to today plus the five-year stock return. The residual from that regression is IntanEP.

Ranking evidence. Tier B; latest ledger row 144; all recorded rows for this name: 144. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Daniel & Titman 2006, OpenAP #54 IntanEP |
| Data and construction inputs | Morningstar annual (twelve_months): net_income, net_income_discontinuous_operations, total_assets; Morningstar snapshot: market cap, raw price (month-end, from 2005-06); month-end snapshots through qb.add_universe; QC US Equities daily bars (adjusted closes) for SPY's constituents from one month before 2005-06; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | 1.227 / 0.764 / 1.385 |
| Best-six-month IC / return / alpha t | 3.493 / 3.645 / -3.553 |
| Largest correlation | 0.776 (intangible_return_cfp) |
| Sharpe / target buy-and-hold Sharpe | 0.190 / 0.870 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. IntanEP, Daniel and Titman (2006), OpenAP #54: the residual of each month's cross-sectional regression of the 60-month return on; the 60-month lag of log(ib / market value) and (its 60-month change + the 60-month return), as OpenAP's; ZZ1_IntanBM_IntanSP_IntanCFP_IntanEP.py; regressions among that month's SPY constituents (OpenAP: all firms). OpenAP trims the; 60-month return at its 1st and 99th percentiles over the whole sample; point in time here, within each month's constituents.; 60-month [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign -1. Run: 17 June formations with values, from 2010-07-01, median 381 constituents with a value (min 280); the copy check covered 4,108 sessions. Look-ahead check passed (window ending 2012-06-06). 3/4: IC, return and alpha rows through 6-month windows (mixed directions); copy check failed (0.776 with intangible_return_cfp). IC 1.227 (best 3.493), return 0.764 (best 3.645), alpha 1.385 (best -3.553); copy check 0.776 (intangible_return_cfp). Windows: IC 2016-04-05 to 2016-12-08 (3.49); return 2012-11-21 to 2013-08-28 (3.64) and 2016-05-24 to 2017-01-03 (3.26); alpha 2022-07-11 to 2023-01-24 (-3.55), 2023-08-15 to 2024-03-11 (3.21) and 2025-09-04 to 2026-03-11 (-3.10). Sub-period return t 0.669, 0.296, 0.532. Balance: long 10.0%, short 9.9%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #42: liquidity_dollar_volume_lag2

Meaning / matched source labels. DolVol — Past trading volume. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [DolVol]. Log of two-month lagged trading volume (vol) times two-month lagged price (prc).

Ranking evidence. Tier B; latest ledger row 167; all recorded rows for this name: 167. Run date: 2026-11-12. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Brennan, Chordia & Subrahmanyam 1998, OpenAP #102 DolVol |
| Data and construction inputs | QC US Equities daily bars of SPY's constituents (raw closes and volumes); SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4346 |
| Full IC / return / alpha t | 3.866 / 0.759 / 2.240 |
| Best-six-month IC / return / alpha t | 3.011 / 3.214 / 2.741 |
| Largest correlation | 0.705 (illiquidity) |
| Sharpe / target buy-and-hold Sharpe | 0.180 / 0.870 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. DolVol, Brennan, Chordia and Subrahmanyam (1998), OpenAP #102: the log of share volume times price in month t-2, as OpenAP's; DolVol.py (log(vol_lag2 x abs(prc_lag2)); CRSP volume is in hundreds of shares, a constant that doesn't change ranks). QC raw daily; bars: the month's summed volume and its last close.; Common construction (batches 9-10, price signals): SPY's constituents from the ETF-constituents listing (members from the listing, as; some rows lack weights); daily bars of every [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-12, batch 10 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 1, start month 12, sign -1. Run: daily bars for 907 symbols, 212 months, in 37 s. 208 formations with values, from 2009-08-01; constituents with a value per formation: median 501, min 494; total time 37 s. Look-ahead check passed with the template's Nov 12 check (window ending 2025-11-12, a year before the factor's last value), copied into 38962264 on Ringo's ask. 2/4: IC over the full period (3.866); return through its best 6-month window (3.214); alpha failed; copy check failed (0.705 with illiquidity). IC 3.866 (best 3.011), return 0.759 (best 3.214), alpha 2.24 (best 2.741). Windows: IC: 2017-05-10 to 2017-11-06, best t-stat 3.01 | Return series: 2009-11-20 to 2010-06-03, best t-stat 3.21 | Alpha: none. Sub-period return t 1.983, -0.350, 0.572. Balance: long 10.1%, short 9.9%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #43: DelFINL

Meaning / matched source labels. DelFINL — Change in financial liabilities. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [DelFINL]. Difference in financial liabilities (sum of long-term debt (dltt), current liabilitites (dlc) and preferred stock (pstk)) between years t-1 and t, scaled by average total assets (at) in years t-1 and t.

Ranking evidence. Tier B; latest ledger row 189; all recorded rows for this name: 11, 12, 189. Run date: 2026-11-19. Author: Ruiming Li. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | all applicable historical SPY constituents; point-in-time membership |
| Reference / project | Richardson et al. (2005); OpenSourceAP DelFINL.py and documented preprocessing; original Excel row18 |
| Data and construction inputs | QC historical SPY ETF membership; point-in-time Morningstar annual fields and FS/BS filing/period metadata; SPY calendar |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # Preset approved own-history expanding z-score; source orientation is in compute.
    # 126 finite daily own-target observations; no full-sample fit or cross-target statistic.
    average = values.expanding(min_periods=126).mean()
    deviation = values.expanding(min_periods=126).std(ddof=1)
    positions = ((values - average) / deviation.where(deviation > 0)).clip(-2.0, 2.0)
    return positions.where(values.notna()) |
| Recorded sessions | 4226 |
| Full IC / return / alpha t | 0.551 / 0.881 / 0.746 |
| Best-six-month IC / return / alpha t | -2.912 / -3.595 / -2.508 |
| Largest correlation | 0.275 (investment_ppe_inventory) |
| Sharpe / target buy-and-hold Sharpe | 0.220 / 0.820 |
| Recorded V3 screens passed | 2/4 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Richardson et al. (2005), Table 8C, OpenSourceAP DelFINL.py.; Annual preprocessing uses a 6-month fiscal-period embargo and 12-month carry.; Source-negative orientation is fixed before testing; monthly availability lag12.; Membership is inclusion in the supplied listing; a missing weight is not an exit.; Each row describes the preceding session but is known only at its supplied stamp.; V3: keep original next-midnight membership availability stamps.; 31 calendar months cover source 6-month [Abridged; full specification in companion CSV.]

Source test notes and limitations. Run 3. V3 retest of historical Run 2; original factor definition, parameters and rule preserved. Membership timing, callable API, non-fill-forward history and documented snapshot availability corrected for V3. Original: /Users/liruiming/Documents/ChatGPT/4511/factor-finder/runs/run-2-delfinl-factor-cell.py Membership coverage correction: use actual constituent listings even where weight is missing, as documented in team ledger #89 (10,948 rows on 22 stamps). Known-at timestamps, original formula, targets, parameters and rule retained. Coverage diagnostics are printed for each compute window. Entirely empty factor timestamps are dropped by V3 and do not clear its prior held row. V3; look-ahead=passed (cutoff 2025-11-19). Prior record: {"ledger_number": "11", "local_result": "/Users/liruiming/Documents/ChatGPT/4511/factor-finder/runs/run-2-delfinl-result.json", "run": 2, "sheet": "Sheet1", "sheet_row": 12, "spreadsheet_id": "14d5DtGH_zGNoRmdJDzRYuLM-0WTnOoAJ91GGHK0H4kU", "template_version": "v2"}. ic passing-window stretches: none. return passing-window stretches: 2012-10-31 to 2013-05-30 (best t=-3.6); 2014-05-16 to 2014-11-12 (best t=-3.04); 2016-02-09 to 2016-08-10 (best t=-3.08). alpha passing-window stretches: none.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #44: dividend_month_premium_spy

Meaning / matched source labels. DivSeason — Dividend seasonality. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [DivSeason]. Drop if 3rd digit of distcd = 2 or >= 6.  Assign DivSeason = 0 if there was a dividend paid in the last 12 months.  Replace DivSeason = 1 if the third digit of disctcd is 3, 0, or 1, and a positive dividend was paid 2, 5, 8, or 11 months ago, if the third digit is 4 and a dividend was paid 5 or 11 months ago, or if the third digit is 5 and a dividiend was paid 11 months ago.

Ranking evidence. Tier B; latest ledger row 90; all recorded rows for this name: 89, 90. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Hartzmark & Solomon 2013, The Dividend Month Premium, Journal of Financial Economics 109(3); construction as OpenAP's DivSeason.py |
| Data and construction inputs | SPY's ETF constituents universe; QC dividend events of its members (qb.history(Dividend, ...): distribution, by ex-date) from 2008-06; SPY's exchange calendar for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | # The source's legs are the values, so the values are the positions
rule = None |
| Recorded sessions | 4344 |
| Full IC / return / alpha t | 1.671 / 0.734 / 1.035 |
| Best-six-month IC / return / alpha t | -3.264 / 3.044 / 2.801 |
| Largest correlation | -0.048 (volume_z_21d) |
| Sharpe / target buy-and-hold Sharpe | 0.180 / 0.870 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Hartzmark and Solomon (2013), "The Dividend Month Premium", Journal of Financial Economics 109(3): stocks predicted to pay a; dividend in a month, those that paid one 3, 6, 9 or 12 months earlier, earn abnormal returns that month; the long-short comparison; is long the predicted payers and short the stocks that paid a dividend in the past year but are not predicted to pay this month,; equally weighted (37 bp a month; OpenAP's DivSeason, citing the paper's Table 2B, codes this comparison and [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 8 (V3, project 38962264). Correction of the previous row: members now come from the constituents listing rather than rows with a weight (10,948 listed rows without a weight, all on the 22 stamps of the two gaps), so the 2011-12 formation is included: 208 months from 2009-08, none skipped. Otherwise the same definition and code. Rule: the source's comparison: long predicted payers (paid 3, 6, 9 or 12 months earlier), short past-year payers not predicted, equally weighted legs; values +N/n_long and -N/n_short are the positions (rule = None). Dividends: QC dividend events (US Equity Security Master, the corporate actions behind the adjusted bars; the dataset list doesn't name it), by ex-date month; specials count and monthly payers are predicted every month. 365-425 members with a value, 74-221 predicted. Adaptation: SPY's constituents stand in for CRSP stocks. Look-ahead check passed (window ending 2012-06-06). 3/4: IC passed only through best windows (-3.264; 2023-11-10 to 2024-05-15, -3.26, and 2018-12-04 to 2019-07-05, 3.24; full 1.671); return passed only through its best window (3.044, 2018-05-03 to 2018-11-01; full 0.734); alpha failed (1.035, best 2.801); copy check passed (-0.048 with volume_z_21d over 2,973 sessions). Source (1927-2009): 37 bp a month against past-year payers not predicted (53 bp against all other stocks). Sub-period t 0.404, 1.089, -0.183. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #45: price_delay_r2

Meaning / matched source labels. PriceDelayRsq — Price delay r square. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [PriceDelayRsq]. Each July regress stock return on day $t$ on market return in $t, t-1, \ldots, t-4$ using observations from July 1 of the previous year to June 30 of the current year.  Then regress again with no market return lags.  PriceDelay Rsq = 1 - [Rsq from second regression]/[Rsq from first regression]

Ranking evidence. Tier B; latest ledger row 161; all recorded rows for this name: 161. Run date: 2026-11-12. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Hou & Moskowitz 2005, OpenAP #86 PriceDelayRsq |
| Data and construction inputs | QC US Equities daily bars of SPY's constituents (adjusted closes from 2007-06); QC FamaFrench daily factors (marketexcessreturn, smb, hml, riskfreerate); SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4346 |
| Full IC / return / alpha t | -0.864 / 0.734 / 0.792 |
| Best-six-month IC / return / alpha t | -2.683 / 2.663 / 3.087 |
| Largest correlation | -0.457 (volatility_21d) |
| Sharpe / target buy-and-hold Sharpe | 0.180 / 0.870 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. PriceDelayRsq, Hou and Moskowitz (2005), OpenAP #86: 1 - R2 of the daily excess return on mktrf over R2 on mktrf and four of its; lags, from July of the previous year to June (at least 26 days), as OpenAP's ZZ2_PriceDelaySlope_PriceDelayRsq_PriceDelayTstat.py.; SignalDoc portfolio period 12, start month 7: formed at July's last close with the June value. QC adjusted daily closes from 2007-06; and QC's FamaFrench daily factors.; Common construction (batch 10, daily signals): SPY's constituents [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-12, batch 10 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 7, sign +1. Run: daily bars for 907 symbols, 4879 sessions, in 36 s. 14556 stock-years with 26 or more days. 18 formations with values, from 2009-08-01; constituents with a value per formation: median 502, min 495; total time 43 s. Look-ahead check passed with the template's Nov 12 check (window ending 2025-11-12, a year before the factor's last value), copied into 38962264 on Ringo's ask. 2/4: IC failed; return failed; alpha through its best 6-month window (3.087); copy check passed (-0.457 with volatility_21d). IC -0.864 (best -2.683), return 0.734 (best 2.663), alpha 0.792 (best 3.087). Windows: IC: none | Return series: none | Alpha: 2024-09-27 to 2025-04-01, best t-stat 3.09; 2025-12-29 to 2026-07-02, best t-stat 3.06. Sub-period return t 0.271, -0.211, 0.812. Balance: long 10.0%, short 10.0%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #46: price_momentum_season_16y_20y

Meaning / matched source labels. MomSeason16YrPlus — Return seasonality years 16 to 20. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [MomSeason16YrPlus]. Average return in the same month over the preceding 16-20 years.

Ranking evidence. Tier B; latest ledger row 156; all recorded rows for this name: 156. Run date: 2026-11-12. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Heston & Sadka 2008, OpenAP #57 MomSeason16YrPlus |
| Data and construction inputs | QC US Equities daily bars of SPY's constituents (adjusted closes from 1998-01); Morningstar snapshot: security exchange id; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 3234 |
| Full IC / return / alpha t | 1.843 / 1.829 / 0.711 |
| Best-six-month IC / return / alpha t | 3.069 / 3.147 / -2.631 |
| Largest correlation | -0.099 (short_interest) |
| Sharpe / target buy-and-hold Sharpe | 0.510 / 0.730 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. MomSeason16YrPlus, Heston and Sadka (2008), OpenAP #57: the mean return in the same calendar month 16 to 20 years back (lags; 191, 203, 215, 227 and 239 months), over the lags available, as OpenAP's MomSeason16YrPlus.py, with a listed month's missing return; as 0. SignalDoc filter NYSE or AMEX (exchcd 1, 2), from Morningstar's security exchange id. QC adjusted daily closes from 1998-01; (OpenAP: CRSP from 1926), so values start in 2013-12 and early ones average fewer lags.; Common construction [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-12, batch 10 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 1, start month 6, sign +1. Adaptations (code comments): QC data from 1998, so values start in 2013-12 and early ones average fewer lags; NYSE/AMEX filter from Morningstar's exchange id. Run: daily bars for 907 symbols, 346 months, in 41 s. 146826 snapshot rows, total 48 s. 155 formations with values, from 2014-01-01; constituents with a value per formation: median 287, min 272; total time 48 s. Look-ahead check passed with the template's Nov 12 check (window ending 2025-11-12, a year before the factor's last value), copied into 38962264 on Ringo's ask. 3/4: IC through its best 6-month window (3.069); return through its best 6-month window (3.147); alpha failed; copy check passed (-0.099 with short_interest). IC 1.843 (best 3.069), return 1.829 (best 3.147), alpha 0.711 (best -2.631). Windows: IC: 2015-02-02 to 2015-08-03, best t-stat 3.07 | Return series: 2015-02-02 to 2015-08-21, best t-stat 3.15 | Alpha: none. Sub-period return t 2.572, 0.403, 0.309. Balance: long 10.1%, short 9.8%; sessions with no long 21, with no short 21. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #47: sloan_accruals_spy

Meaning / matched source labels. Accruals — Accruals; Cash — Cash to assets. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [Accruals]. Annual change in current total assets (act) minus annual change in cash and short-term investements (che) minus annual change in current liabilities (lct) minus annual change in debt in current liabilities (dlc) minus change in income taxes (txp). All divided by average total assets (at) over this year and last year. Exclude if abs(prc) < 5.

Original source definition [Cash]. Ratio of quarterly cash and short-term investments (cheq) and total assets (atq).

Ranking evidence. Tier B; latest ledger row 70; all recorded rows for this name: 70. Run date: 2026-11-08. Author: Zifan Zhang. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Sloan (1996), Do Stock Prices Fully Reflect Information in Accruals and Cash Flows about Future Earnings?, The Accounting Review 71(3), 289-315 |
| Data and construction inputs | SPY's ETF-constituents universe history; point-in-time Morningstar Fundamental month-end snapshots, annual (twelve_months) balance sheet and income statement fields |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The value's sign: long the low-accruals half, short the high-accruals half
    return np.sign(values) |
| Recorded sessions | 4344 |
| Full IC / return / alpha t | -0.245 / 0.703 / 0.924 |
| Best-six-month IC / return / alpha t | 2.987 / 2.853 / 2.714 |
| Largest correlation | -0.279 (illiquidity) |
| Sharpe / target buy-and-hold Sharpe | 0.170 / 0.870 |
| Recorded V3 screens passed | 1 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. The targets: SPY's constituents on each date. Each universe row lists the members of the; session before its stamp, which is when they're known; stamp it at that session itself.; Formations: each month's last SPY session, except the latest, whose month isn't over.; A formation is known at its session's close: stamp it at the midnight after.; The latest Morningstar snapshot at or before each formation stamp, for the constituents; Each fiscal year as first seen, with the income statement's and [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude Code run 1. Sloan's balance-sheet accruals: ((dCA - dCash) - (dCL - dSTD - dTP) - Dep) over average total assets, annual figures as first seen, used from four months after the fiscal year's end month for twelve months, the latest fiscal year winning; value = the accruals' negative ranked among that session's constituents minus 0.5, rule the value's sign. First version failed the look-ahead check (1,126 rows): the previous-fiscal-year pairing used every record in the window, so a late-filed back-year changed earlier pairings in the full run; the fix pairs each fiscal year only with records first seen by its own first-seen month, and the check passed. Only the copy check passes: the accrual premium does not show in SPY's constituents over 2009-2026.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #48: price_momentum_reversal

Meaning / matched source labels. MomRev — Momentum and LT Reversal. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [MomRev]. Binary variable equal to 1 if firm is in the highest Mom6m quintile and the lowest Mom36m quintile, and equal to 0 if firm is in the lowest Mom6m quintile and the highest Mom36m quintile. Exclude if price less than 5.

Ranking evidence. Tier B; latest ledger row 137; all recorded rows for this name: 137. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Chan & Ko 2006, OpenAP #67 MomRev |
| Data and construction inputs | QC US Equities daily bars (adjusted closes) for SPY's constituents from one month before 2006-06; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | # Discrete signal: OpenAP's sort is long the largest category and short the smallest, equally weighted legs; the positions are
# set in compute, so the values are the positions
rule = None |
| Recorded sessions | 4302 |
| Full IC / return / alpha t | 0.302 / 0.684 / 0.742 |
| Best-six-month IC / return / alpha t | -2.845 / -3.076 / -4.216 |
| Largest correlation | 0.538 (mom_12m_off_season) |
| Sharpe / target buy-and-hold Sharpe | 0.170 / 0.770 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. MomRev, Chan and Ko (2006), OpenAP #67: 1 for the top Mom6m quintile and bottom Mom36m quintile, 0 for the bottom Mom6m quintile; and top Mom36m quintile, as OpenAP's MomRev.py; Mom6m compounds returns t-5 to t-1, Mom36m returns t-36 to t-13; quintiles among; that month's SPY constituents (OpenAP: all CRSP stocks). QC adjusted daily closes from 2006-05. Discrete: long the 1s, short the 0s.; Common construction (batch 9, price signals): SPY's constituents from the ETF-constituents listing [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: OpenAP's discrete sort (long the largest category, short the smallest, equal-weighted legs; positions set in compute, rule = None). Formation: SignalDoc portfolio period 3, start month 6, sign +1. Discrete signal. Run: 69 quarterly formations with both legs (months 3, 6, 9, 12), from 2009-10-01, median 41 constituents with a value (long 52.4%, short 47.6% of them on average); the copy check covered 2,973 sessions. Look-ahead check passed (window ending 2012-06-06). 3/4: return and alpha rows through 6-month windows (mixed directions) and the copy check (0.538 with mom_12m_off_season); IC row failed (full 0.302, best window -2.845). IC 0.302 (best -2.845), return 0.684 (best -3.076), alpha 0.742 (best -4.216); copy check 0.538 (mom_12m_off_season). Windows: IC none; return 2019-10-08 to 2020-04-09 (-3.08); alpha 2019-07-22 to 2020-04-20 (-4.22) and 2021-07-29 to 2022-02-03 (3.18). Sub-period return t -0.375, -0.157, 1.312. Balance: long 52.2%, short 47.8%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #49: fundamental_book_to_market_stattman

Meaning / matched source labels. BM — Book to market, original (Stattman 1980). The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [BM]. Log of tangible book equity (ceqt) over market equity matched at FYE

Ranking evidence. Tier B; latest ledger row 126; all recorded rows for this name: 126. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Stattman 1980, OpenAP #136 BM |
| Data and construction inputs | Morningstar annual (twelve_months): tangible_book_value, total_assets, net_income; Morningstar snapshot: market cap, security exchange id; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | 1.696 / 0.657 / 0.869 |
| Best-six-month IC / return / alpha t | 2.675 / -3.603 / 2.942 |
| Largest correlation | 0.547 (volume_sd_36m) |
| Sharpe / target buy-and-hold Sharpe | 0.160 / 0.760 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. BM, Stattman (1980), OpenAP #136: log of tangible book equity over market value at the fiscal year's end month, as OpenAP's BM.py.; SignalDoc filter NYSE or AMEX (exchcd 1, 2), from Morningstar's security exchange id. Morningstar: tangible_book_value; (twelve_months) for ceqt; market cap at the fiscal year's end month.; Common construction (batch 9): SPY's constituents from the ETF-constituents listing (stamps kept; members from the listing, as; some rows lack weights); Morningstar month-end [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign +1. Run: 17 June formations with values, from 2010-07-01, median 216 constituents with a value (min 202) after the NYSE/AMEX filter and positive tangible book value. Look-ahead check passed (window ending 2012-06-06). 2/4: return row through 6-month windows (mixed directions), copy check. IC 1.696 (best 2.675), return 0.657 (best -3.603), alpha 0.869 (best 2.942); copy check 0.547 (volume_sd_36m). Windows: IC none; return 2014-06-04 to 2015-01-20 (-3.60), 2016-07-06 to 2017-01-03 (3.04) and 2019-09-13 to 2020-03-18 (-3.48); alpha none. Sub-period return t -0.549, -0.088, 1.588. Balance: long 10.1%, short 9.9%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #50: fundamental_change_net_working_capital

Meaning / matched source labels. ChNWC — Change in Net Working Capital. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [ChNWC]. Twelve-month change in net working capital. Net working capital is ( (act - che) - (lct - dlc) )/at

Ranking evidence. Tier B; latest ledger row 108; all recorded rows for this name: 108. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Soliman 2008, OpenAP #56 ChNWC |
| Data and construction inputs | Morningstar annual (twelve_months): current_assets, cash_cash_equivalents_and_marketable_securities, current_liabilities, current_debt_and_capital_lease_obligation, total_assets, net_income; Morningstar snapshot: raw price; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | 1.213 / 0.832 / 0.636 |
| Best-six-month IC / return / alpha t | 2.896 / 3.023 / -2.955 |
| Largest correlation | -0.154 (earning_yield) |
| Sharpe / target buy-and-hold Sharpe | 0.210 / 0.860 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. ChNWC, Soliman (2008), OpenAP #56: 12-month change in net working capital ((act - che) - (lct - dlc)) / at (at <= 0 missing), as; OpenAP's ChNWC.py. SignalDoc filter abs(prc) > 5. Morningstar (twelve_months): current_assets,; cash_cash_equivalents_and_marketable_securities, current_liabilities, current_debt_and_capital_lease_obligation, total_assets.; Common construction (batch 9): SPY's constituents from the ETF-constituents listing (stamps kept; members from the listing, as; some rows lack [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign -1. Run: 17 June formations with values, from 2010-07-01, median 476 constituents with a value (min 416); the copy check covered 2,973 sessions. Look-ahead check passed (window ending 2012-06-06). 2/4: return row through a 6-month window, copy check. IC 1.213 (best 2.896), return 0.832 (best 3.023), alpha 0.636 (best -2.955); copy check -0.154 (earning_yield). Windows: IC none; return 2025-10-09 to 2026-04-10 (3.02); alpha none. Sub-period return t 0.198, -0.974, 1.831. Balance: long 10.1%, short 9.9%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #51: technical_mr_reversal_13m_18m

Meaning / matched source labels. MRreversal — Medium-run reversal. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [MRreversal]. Stock return between months t-18 and t-13.

Ranking evidence. Tier B; latest ledger row 25; all recorded rows for this name: 21, 25. Run date: 2026-10-23. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | De Bondt & Thaler 1985, OpenAP #148 MRreversal |
| Data and construction inputs | SPY ETF-constituents universe history; adjusted daily closes (qb.history, daily) |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4333 |
| Full IC / return / alpha t | 0.636 / 0.975 / 0.589 |
| Best-six-month IC / return / alpha t | 3.511 / 2.608 / -3.083 |
| Largest correlation | -0.021 (market_m2_growth_1m) |
| Sharpe / target buy-and-hold Sharpe | 0.240 / 0.870 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. MRreversal, De Bondt and Thaler (1985), OpenAP #148: each stock's compounded return over months t-18 to t-13, as; OpenAP's MRreversal.py builds it (a missing monthly return counts as 0, and the value is missing only when all six; are, or when the stock has no close in month t). Formed at the close of each month's last session and carried; forward; the current month isn't over, so it isn't formed. Value: the signal times OpenAP's sign (-1), ranked among; that session's SPY constituents with a [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-10-23. Retest of #20 with the decile rule, at Ringo's request (deciles for every entry, replacing OpenAP's quintile cut): long the top tenth, short the bottom tenth; compute unchanged from #20. Results from 2009-07. Exploratory: IC and alpha passed only through best 6-month windows, in opposite directions (+3.511, -3.083); the return series failed in both ways (full t 0.975, best window 2.608). Not 4/4, so no backtest. Sharpe ratios before costs. Turnover 1.9% a session.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #52: fundamental_abnormal_accruals

Meaning / matched source labels. AbnormalAccruals — Abnormal Accruals. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [AbnormalAccruals]. Define Accruals as net income (ib) minus operating cash flow (oancf), divided by average total assets (at) for years t-1 and t. If oancf is missing, replace operating cash flow with funds from operations (fopt) minus the annual change in total current assets (act) plus the annual change in cash and short-term investments (che) plus the annual change in current liabilities (lct) minus the annual change in debt in current liabilities (dlc). For each year t and 2-digit sic code, regress Accruals on: the inverse of average total assets for year t-1, the change in revenue (sale) from year t-1 to t divided by total assets for t-1, propery plant and equipment (ppegt) divided by total assets for t-1.  AbnormalAccrual is the residual from this cross-sectional regression.  See code for more details.

Ranking evidence. Tier B; latest ledger row 149; all recorded rows for this name: 149. Run date: 2026-11-12. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Xie 2001, OpenAP #15 AbnormalAccruals |
| Data and construction inputs | Morningstar annual (twelve_months): net_income, net_income_discontinuous_operations, operating_cash_flow, total_revenue, gross_ppe, total_assets; Morningstar snapshot: SIC code; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4116 |
| Full IC / return / alpha t | 0.148 / 1.238 / 0.577 |
| Best-six-month IC / return / alpha t | -3.229 / 2.829 / 3.125 |
| Largest correlation | -0.251 (illiquidity) |
| Sharpe / target buy-and-hold Sharpe | 0.310 / 0.890 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. AbnormalAccruals, Xie (2001), OpenAP #15: the residual of the modified Jones model, as OpenAP's; ZZ2_AbnormalAccruals_AbnormalAccrualsPercent.py: accruals (ib - oancf) / lagged at regressed on 1 / lagged at, the change in sale /; lagged at and ppegt / lagged at, with an intercept, by 2-digit SIC with 6 or more firms, each variable trimmed at 0.1/99.9%.; OpenAP runs the regressions over all firms of a fiscal year, which uses filings made after the formation date; here they run at; each June [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-12, batch 10 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign -1. Adaptations (code comments): the modified-Jones regressions run at each June formation over that month's constituents by 2-digit SIC (6 or more firms), on the fiscal years in use then (OpenAP: all firms of a fiscal year, which uses later filings); no fopt fallback when oancf is missing. Run: 233 month-end snapshots, 163680 rows, in 37 s. 13451 fiscal years. 367 industry-year regressions. 17 formations with values, from 2010-07-01; constituents with a value per formation: median 369, min 307; total time 38 s. Look-ahead check passed with the template's Nov 12 check (window ending 2025-11-12, a year before the factor's last value), copied into 38962264 on Ringo's ask. 3/4: IC through its best 6-month window (-3.229); return failed; alpha through its best 6-month window (3.125); copy check passed (-0.251 with illiquidity). IC 0.148 (best -3.229), return 1.238 (best 2.829), alpha 0.577 (best 3.125). Windows: IC: 2018-12-27 to 2019-07-11, best t-stat -3.23 | Return series: none | Alpha: 2026-01-14 to 2026-07-20, best t-stat 3.13. Sub-period return t 0.684, 0.729, 0.732. Balance: long 10.1%, short 9.9%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #53: AssetGrowth

Meaning / matched source labels. AssetGrowth — Asset growth. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [AssetGrowth]. Annual growth rate of total assets (at)

Ranking evidence. Tier B; latest ledger row 188; all recorded rows for this name: 10, 188. Run date: 2026-11-19. Author: Ruiming Li. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | all applicable historical SPY constituents; point-in-time membership |
| Reference / project | Cooper, Gulen and Schill (2008); OpenSourceAP AssetGrowth.py and documented preprocessing; original Excel row14 |
| Data and construction inputs | QC historical SPY ETF membership; point-in-time Morningstar annual fields and FS/BS filing/period metadata; SPY calendar |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # Preset approved own-history expanding z-score; source orientation is in compute.
    # 126 finite daily own-target observations; no full-sample fit or cross-target statistic.
    average = values.expanding(min_periods=126).mean()
    deviation = values.expanding(min_periods=126).std(ddof=1)
    positions = ((values - average) / deviation.where(deviation > 0)).clip(-2.0, 2.0)
    return positions.where(values.notna()) |
| Recorded sessions | 4226 |
| Full IC / return / alpha t | 0.015 / 0.603 / 0.556 |
| Best-six-month IC / return / alpha t | -2.491 / 3.143 / 2.707 |
| Largest correlation | 0.492 (investment_ppe_inventory) |
| Sharpe / target buy-and-hold Sharpe | 0.150 / 0.800 |
| Recorded V3 screens passed | 2/4 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Cooper, Gulen & Schill (2008), OpenSourceAP AssetGrowth.py.; Annual preprocessing uses a 6-month fiscal-period embargo and 12-month carry.; Source-negative orientation is fixed before testing; monthly availability lag12.; Membership is inclusion in the supplied listing; a missing weight is not an exit.; Each row describes the preceding session but is known only at its supplied stamp.; V3: keep original next-midnight membership availability stamps.; 31 calendar months cover source 6-month [Abridged; full specification in companion CSV.]

Source test notes and limitations. Run 3. V3 retest of historical Run 2; original factor definition, parameters and rule preserved. Membership timing, callable API, non-fill-forward history and documented snapshot availability corrected for V3. Original: /Users/liruiming/Documents/ChatGPT/4511/factor-finder/runs/run-2-assetgrowth-factor-cell.py Membership coverage correction: use actual constituent listings even where weight is missing, as documented in team ledger #89 (10,948 rows on 22 stamps). Known-at timestamps, original formula, targets, parameters and rule retained. Coverage diagnostics are printed for each compute window. Entirely empty factor timestamps are dropped by V3 and do not clear its prior held row. V3; look-ahead=passed (cutoff 2025-11-19). Prior record: {"ledger_number": "9", "local_result": "/Users/liruiming/Documents/ChatGPT/4511/factor-finder/runs/run-2-assetgrowth-result.json", "run": 2, "sheet": "Sheet1", "sheet_row": 10, "spreadsheet_id": "14d5DtGH_zGNoRmdJDzRYuLM-0WTnOoAJ91GGHK0H4kU", "template_version": "v2"}. ic passing-window stretches: none. return passing-window stretches: 2013-05-09 to 2013-11-12 (best t=3.14). alpha passing-window stretches: none.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #54: fundamental_capex_growth_two_year

Meaning / matched source labels. grcapx — Change in capex (two years). The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [grcapx]. Growth rate of capital expenditures (capx) relative to two years ago.   If capx is missing, replace with annual change in property, plant and equipment (ppent).

Ranking evidence. Tier B; latest ledger row 106; all recorded rows for this name: 106. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Anderson & Garcia-Feijoo 2006, OpenAP #48 grcapx |
| Data and construction inputs | Morningstar annual (twelve_months): capital_expenditure, net_ppe, total_assets, net_income; Morningstar snapshot: raw price; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | -0.080 / 0.463 / 0.938 |
| Best-six-month IC / return / alpha t | 2.933 / 2.684 / 3.709 |
| Largest correlation | 0.437 (investment_to_revenue_vs_own_mean) |
| Sharpe / target buy-and-hold Sharpe | 0.110 / 0.860 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. grcapx, Anderson and Garcia-Feijoo (2006), OpenAP #48: (capx - capx 24 months earlier) / capx 24 months earlier on the monthly; panel, capx replaced by the 12-month change in ppent when missing for firms at least 24 months old, as OpenAP's; ZZ1_grcapx_grcapx1y_grcapx3y.py. Firm age here counts months with a Morningstar snapshot from 2005-12 (OpenAP: months in CRSP).; Morningstar (twelve_months): capital_expenditure, net_ppe.; Common construction (batch 9): SPY's constituents from the [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign -1. Run: 17 June formations with values, from 2010-07-01, median 476 constituents with a value (min 428). Look-ahead check passed (window ending 2012-06-06). 2/4: alpha row through a 6-month window, copy check. IC -0.08 (best 2.933), return 0.463 (best 2.684), alpha 0.938 (best 3.709); copy check 0.437 (investment_to_revenue_vs_own_mean). Windows: IC none; return none; alpha 2023-07-13 to 2024-03-19 (3.71). Sub-period return t -0.785, -1.008, 2.120. Balance: long 10.0%, short 9.9%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #55: fundamental_revenue_surprise

Meaning / matched source labels. Price — Price; RevenueSurprise — Revenue Surprise. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [Price]. Log of absolute value of price (prc).

Original source definition [RevenueSurprise]. Define revenue per share as quarterly revenue (revtq) divided by quarterly common shares outstanding (cshprq). RevenueSurprise is the 4-quarter change in revenue per share minus the average 4-quarter change in revenue per share over the previous 2 years. RevenueSurprise is scaled by its standard deviation over the previous 2 years. Exclude if price less than 5.

Ranking evidence. Tier B; latest ledger row 37; all recorded rows for this name: 37. Run date: 2026-10-26. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Jegadeesh & Livnat 2006, OpenAP #143 RevenueSurprise |
| Data and construction inputs | SPY ETF-constituents universe history; Morningstar Fundamental month-end universe snapshots (latest daily snapshot at or before each formation) from 2004: income_statement.total_revenue and earning_reports.basic_average_shares (three_months, with both period_ending_date), price (raw); SPY daily bars for the session calendar |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4334 |
| Full IC / return / alpha t | 0.712 / 0.461 / 0.780 |
| Best-six-month IC / return / alpha t | 2.761 / 3.906 / 3.773 |
| Largest correlation | 0.027 (technical_mom_12m) |
| Sharpe / target buy-and-hold Sharpe | 0.110 / 0.850 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. RevenueSurprise, Jegadeesh and Livnat (2006), OpenAP #143: standardized revenue surprise, as OpenAP's; RevenueSurprise.py builds it on its monthly panel of quarterly accounts: revenue per share revps = revtq / cshprq;; surprise = revps - l12.revps - drift, where drift is the mean of (revps - l12.revps) at lags 3, 6, ..., 24 months; the; signal is the surprise over the standard deviation (n - 1) of the surprise at lags 3, 6, ..., 24 (means and deviations; over the lags present; a deviation of [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-10-26. Rule: the list's decile rule (long the top tenth, short the bottom tenth of the signed percentile rank among the session's SPY constituents); OpenAP sign +1. Timing as OpenAP's m_QCompustat; the month a quarter first appears in Morningstar's month-end snapshots stands in for the announcement month. Revenue per share uses Morningstar's basic_average_shares for Compustat's cshprq. 59,669 quarters (revenue and shares present for all). Price below $5 at formation (raw) left out, the list's filter. Held 467 targets a session; results from 2009-07. 3/4: the IC row failed (full-period 0.712, best 6-month 2.761); return and alpha passed only through best 6-month windows (3.906, 3.773); full-period 0.461, 0.78. Sharpe ratios before costs. Turnover 1.3% a session. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #56: liquidity_zero_trade_days_12m

Meaning / matched source labels. zerotrade12M — Days with zero trades. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [zerotrade12M]. In each month, count the number of days with no trades. Define zerotrade as the number of days without trades plus (the sum of monthly turnover (vol/shrout) divided by 48*10$^5$), multiplied by 21/number of trading days per month. Take 12-month average.

Ranking evidence. Tier B; latest ledger row 136; all recorded rows for this name: 136. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Liu 2006, OpenAP #61 zerotrade12M |
| Data and construction inputs | QC US Equities daily bars (raw closes and volumes) for SPY's constituents from one month before 2008-05; Morningstar snapshot: shares outstanding, security exchange id (month-end, from 2008-05); SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4344 |
| Full IC / return / alpha t | -2.013 / 0.418 / 2.283 |
| Best-six-month IC / return / alpha t | -3.219 / 3.332 / -3.368 |
| Largest correlation | 0.806 (short_interest) |
| Sharpe / target buy-and-hold Sharpe | 0.100 / 0.810 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. zerotrade12M, OpenAP #61: turnover-adjusted zero-trading days over 12 months (LM12) of; Liu (2006), as OpenAP's ZZ1_zerotrade_zerotradeAlt1_zerotradeAlt12.py: (zero-volume days + (1 / turnover) / 11000) x 21 x 12 / days,; over the 12 months, turnover being the sum of daily volume / shares outstanding (in thousands, as CRSP's shrout), the value at; month t from the 12 months ending at t-1 (OpenAP's lag). SignalDoc filter exchcd == 1: NYSE only, from Morningstar's security exchange; id. QC raw [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 1, start month 12, sign +1. Run: 208 monthly formations with values, from 2009-08-01, median 342 NYSE constituents with a value (min 330); the copy check covered 2,198 sessions. Look-ahead check passed (window ending 2012-06-06). 3/4: IC, return and alpha rows through 6-month windows (mixed directions); copy check failed (0.806 with short_interest). IC -2.013 (best -3.219), return 0.418 (best 3.332), alpha 2.283 (best -3.368); copy check 0.806 (short_interest). Windows: IC 2014-07-18 to 2015-01-30 (-3.22); return 2011-02-17 to 2011-08-25 (3.33), 2016-12-07 to 2017-06-08 (3.08) and 2019-02-15 to 2019-08-28 (3.19); alpha 2020-05-01 to 2020-10-29 (-3.37). Sub-period return t 0.461, 0.516, -0.252. Balance: long 10.1%, short 9.8%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #57: fundamental_earnings_surprise_big_firms

Meaning / matched source labels. EarnSupBig — Earnings surprise of big firms. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [EarnSupBig]. Average monthly value of EarningsSurprise (defined above) of the 30% largest companies by market value of equity in the same Fama-French 48 industry. Exclude the largest 30% of companies for EarnSupBig (not to compute the anomaly)

Ranking evidence. Tier B; latest ledger row 148; all recorded rows for this name: 148. Run date: 2026-11-12. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Hou 2007, OpenAP #8 EarnSupBig |
| Data and construction inputs | Morningstar quarterly (three_months): earning_reports.basic_eps and period_ending_date; Morningstar snapshot: market cap, SIC code; Fama-French 48 industries from OpenAP's utils/sicff.py; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4346 |
| Full IC / return / alpha t | 0.781 / 0.390 / 0.743 |
| Best-six-month IC / return / alpha t | -2.424 / 2.848 / -3.380 |
| Largest correlation | -0.295 (int_mom) |
| Sharpe / target buy-and-hold Sharpe | 0.090 / 0.830 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. EarnSupBig, Hou (2007), OpenAP #8: the mean earnings surprise of the big firms (top 30% by market value) in a stock's Fama-French; 48 industry, for the other firms of that industry, as OpenAP's EarnSupBig.py: surprise = (eps - eps 12 months back - its mean; over lags 3, 6, ..., 24) over the standard deviation of that surprise over lags 3, 6, ..., 24. Quarterly EPS from Morningstar's; earning_reports.basic_eps (OpenAP: Compustat epspxq); Morningstar restates EPS for later splits, the same within [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-12, batch 10 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 1, start month 12, sign +1. Adaptations (code comments): size ranks and industry means over each month's constituents (OpenAP: all CRSP stocks); EPS from Morningstar basic_eps (restated for later splits, the same within a stock, so the scaled surprise is unchanged); FF48 from Morningstar's SIC. Run: 281 month-end snapshots, 195336 rows, in 35 s. 61212 quarters. 208 formations with values, from 2009-08-01; constituents with a value per formation: median 318, min 272; total time 36 s. Look-ahead check passed with the template's Nov 12 check (window ending 2025-11-12, a year before the factor's last value), copied into 38962264 on Ringo's ask. 2/4: IC failed; return failed; alpha through its best 6-month window (-3.38); copy check passed (-0.295 with int_mom). IC 0.781 (best -2.424), return 0.39 (best 2.848), alpha 0.743 (best -3.38). Windows: IC: none | Return series: none | Alpha: 2019-02-01 to 2019-08-07, best t-stat -3.38; 2026-04-29 to 2026-10-30, best t-stat 3.34. Sub-period return t 0.260, -0.540, 1.090. Balance: long 10.2%, short 10.1%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #58: fundamental_earnings_consistency

Meaning / matched source labels. EarningsConsistency — Earnings consistency. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [EarningsConsistency]. Average earnings growth over previous 48 months. Earnings growth is defined as EPS (epspx) minus EPS 12 months ago divided by average EPS 12 and 24 months ago. Exclude if price less than 5, absolute value of 12 month earnings growth greater 600%, or earnings growth and earnings growth 12 months ago have different signs.

Ranking evidence. Tier B; latest ledger row 123; all recorded rows for this name: 123. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Alwathainani 2009, OpenAP #111 EarningsConsistency |
| Data and construction inputs | Morningstar annual (twelve_months): basic_eps, total_assets, net_income; Morningstar snapshot: raw price; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | 0.371 / 1.519 / 0.367 |
| Best-six-month IC / return / alpha t | -2.594 / -3.086 / 2.974 |
| Largest correlation | 0.417 (composite_equity_issuance_5y) |
| Sharpe / target buy-and-hold Sharpe | 0.380 / 0.810 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. EarningsConsistency, Alwathainani (2009), OpenAP #111: the mean of earnings growth now and 12, 24, 36 and 48 months earlier,; growth = (eps - l12.eps) / (0.5 (|l12.eps| + |l24.eps|)), missing when eps or l12.eps is missing, |eps / l12.eps| > 6, or growth; changed sign from 12 months earlier (OpenAP's exceptions), as OpenAP's EarningsConsistency.py. SignalDoc filter abs(prc) > 1.; Morningstar: earning_reports.basic_eps (twelve_months) for epspx; snapshots from 2002-12 for the six years of lags.; [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign +1. Run: 17 June formations with values, from 2010-07-01, median 236 constituents with a value (min 184); snapshots from 2002-12 for the lags; fewer constituents than other entries, as the exceptions (missing eps, sign changes in growth, |eps / l12.eps| > 6) leave many out. Look-ahead check passed (window ending 2012-06-06). 2/4: return row through a 6-month window, copy check. IC 0.371 (best -2.594), return 1.519 (best -3.086), alpha 0.367 (best 2.974); copy check 0.417 (composite_equity_issuance_5y). Windows: IC none; return 2021-11-30 to 2022-06-13 (-3.09); alpha none. Sub-period return t 0.728, 1.657, 0.367. Balance: long 10.2%, short 9.6%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #59: fundamental_cash_flow_to_market

Meaning / matched source labels. CF — Cash flow to market; cfp — Operating Cash flows to price. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [CF]. Net income (ib) plus depreciation (dp) divided by market equity. Exclude NASDAQ stocks.

Original source definition [cfp]. Operating cash-flow (oancf) divided by market value of equity. If operating cash-flow is missing, replace by difference betwee net income (ib) and level of accruals, where the latter is the annual change in current assets (act) minus the annual change in cash and short-term investments (che), minus the annual change in current liabilities (lct) plus the annual change in debt in current liabilities (dlc) plus the annual change in payable income taxes (txp) plus depreciation (dp).

Ranking evidence. Tier B; latest ledger row 118; all recorded rows for this name: 118. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Lakonishok, Shleifer & Vishny 1994, OpenAP #89 CF |
| Data and construction inputs | Morningstar annual (twelve_months): net_income, net_income_discontinuous_operations, depreciation_and_amortization, total_assets; Morningstar snapshot: market cap, security exchange id; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | 2.471 / 1.535 / 0.339 |
| Best-six-month IC / return / alpha t | 3.213 / 2.802 / -2.992 |
| Largest correlation | 0.600 (intangible_return_cfp) |
| Sharpe / target buy-and-hold Sharpe | 0.380 / 0.820 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. CF, Lakonishok, Shleifer and Vishny (1994), OpenAP #89: (ib + dp) / market value, as OpenAP's CF.py. SignalDoc filter NYSE or; AMEX (exchcd 1, 2), from Morningstar's security exchange id. Morningstar (twelve_months): net_income less; net_income_discontinuous_operations for ib, depreciation_and_amortization (cash flow, zero-filled); market cap.; Common construction (batch 9): SPY's constituents from the ETF-constituents listing (stamps kept; members from the listing, as; some rows lack weights); [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign +1. Run: 17 June formations with values, from 2010-07-01, median 342 constituents with a value (min 328) after the NYSE/AMEX filter. Look-ahead check passed (window ending 2012-06-06). 2/4: IC row through a 6-month window, copy check. IC 2.471 (best 3.213), return 1.535 (best 2.802), alpha 0.339 (best -2.992); copy check 0.600 (intangible_return_cfp). Windows: IC 2016-04-07 to 2016-12-08 (3.21); return none; alpha none. Sub-period return t -0.034, 1.170, 1.156. Balance: long 10.0%, short 9.6%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #60: fundamental_gross_profits_to_assets

Meaning / matched source labels. GP — gross profits / total assets. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [GP]. Revenue (sale) - cost of goods solds (cogs), divided by  total assets (at).  Drop if financial.

Ranking evidence. Tier B; latest ledger row 29; all recorded rows for this name: 29. Run date: 2026-10-26. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Novy-Marx 2013, OpenAP #120 GP |
| Data and construction inputs | SPY ETF-constituents universe history; Morningstar Fundamental month-end universe snapshots (latest daily snapshot at or before each formation): financial_statements.period_ending_date, income_statement.total_revenue, income_statement.cost_of_revenue, balance_sheet.total_assets (all twelve_months, with the statements' period_ending_date), asset_classification.sic; SPY daily bars for the session calendar |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4334 |
| Full IC / return / alpha t | 0.096 / 0.322 / 0.630 |
| Best-six-month IC / return / alpha t | 3.027 / 3.059 / 3.461 |
| Largest correlation | 0.021 (technical_illiquidity) |
| Sharpe / target buy-and-hold Sharpe | 0.080 / 0.880 |
| Recorded V3 screens passed | 4 |
| Backtest link | https://www.quantconnect.cloud/backtest/e1cf9563fcf13bb06a91ba8520513f6e/?theme=chrome |

Recorded compute annotations. GP, Novy-Marx (2013), OpenAP #120: gross profits over total assets, (revt - cogs) / at, from annual accounts, with; financial firms (SIC 6000-6999, or no SIC) left out, as OpenAP's GP.py builds it. As in OpenAP's m_aCompustat, a; fiscal year's accounts are used from six months after its end month, for twelve months, the latest fiscal year; winning. Point in time: the accounts come from Morningstar month-end snapshots (the latest daily snapshot stamped at or; before each formation), each fiscal [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-10-26. Rule: the list's decile rule (long the top tenth, short the bottom tenth of the signed percentile rank among the session's SPY constituents); OpenAP sign +1. Timing as OpenAP's m_aCompustat: a fiscal year is used from six months after its end month, for twelve months, the latest winning; point in time from Morningstar month-end snapshots, each fiscal year as first seen and used only from then. Morningstar stores cost_of_revenue negative (88.7% of 14,572 fiscal years; 0.1% positive), so its size is used; it is missing for 10.4%, which leaves those firms out. Financials (SIC 6000-6999 or no SIC) excluded, as GP.py does. Held 382 targets a session; results from 2009-07. 4/4 but exploratory: the first three rows passed only through best 6-month windows (IC 3.027, return 3.059, alpha 3.461); full-period t-stats 0.096, 0.322, 0.63. Pass gate re-read: no look-ahead (snapshots stamped at or before each formation, 6-month lag), NY stamps, session's own members, own-values rule, only research.spy/start/end, no filtering beyond the source. Sharpe ratios before costs. Turnover 0.2% a session. Backtest e1cf9563fcf13bb06a91ba8520513f6e in project 38344225, save 20261026-231058 (named in its first log line): Sharpe ratio after costs 0.060 vs buy-and-hold of the targets 0.847 over the same 4272 sessions, so the fifth test FAILS. LEAN statistics: net profit 1.17%, drawdown 4.6%, 43240 trades. Public link in column W (made public Oct 29).

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #61: price_coskewness_monthly_60m

Meaning / matched source labels. Coskewness — Coskewness. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [Coskewness]. Signal is the sample counterpart of $E[\tilde{r}_{it} \tilde{r}_{mt}^2]/( SD[\tilde{r}_{it} ] SD[\tilde{r}_{mt}]^2$ where $\tilde{r}_{it}$ is the de-meaned stock excess return and $\tilde{r}_{mt}$ is the de-meaned market excess return.  Signal is computed using the past 60 months of monthly data, and using the NYSE/AMEX CRSP VW index for the market (msic).  See code for details.

Ranking evidence. Tier B; latest ledger row 175; all recorded rows for this name: 175. Run date: 2026-11-12. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Harvey & Siddique 2000, OpenAP #131 Coskewness |
| Data and construction inputs | QC US Equities daily bars of SPY's constituents (adjusted closes from 2004-04); QC FamaFrench daily factors (marketexcessreturn, smb, hml, riskfreerate), compounded to months; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4346 |
| Full IC / return / alpha t | -0.345 / 0.309 / 1.845 |
| Best-six-month IC / return / alpha t | -3.153 / 2.743 / -2.537 |
| Largest correlation | 0.263 (illiquidity) |
| Sharpe / target buy-and-hold Sharpe | 0.070 / 0.870 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Coskewness, Harvey and Siddique (2000), OpenAP #131: the coskewness of the monthly excess return with the monthly excess market; return over the 60 months ending with month t (at least 12), as OpenAP's Coskewness.py. Monthly returns from QC adjusted month-end; closes; monthly mktrf and rf compounded from QC's FamaFrench daily factors (OpenAP: Ken French's monthly file). SignalDoc filter; shrcd <= 11 holds for SPY's constituents. Data from 2004-04.; Common construction (batch 10, daily signals): [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-12, batch 10 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 1, start month 12, sign -1. Adaptations (code comments): monthly mktrf and rf compounded from QC's daily FamaFrench factors (OpenAP: Ken French's monthly file). Run: daily bars for 907 symbols, 5698 sessions, in 37 s. 208 formations with values, from 2009-08-01; constituents with a value per formation: median 499, min 490; total time 37 s. Look-ahead check passed with the template's Nov 12 check (window ending 2025-11-12, a year before the factor's last value), copied into 38962264 on Ringo's ask. 2/4: IC through its best 6-month window (-3.153); return failed; alpha failed; copy check passed (0.263 with illiquidity). IC -0.345 (best -3.153), return 0.309 (best 2.743), alpha 1.845 (best -2.537). Windows: IC: 2012-07-12 to 2013-01-15, best t-stat -3.13; 2014-06-02 to 2015-01-02, best t-stat -3.15 | Return series: none | Alpha: none. Sub-period return t 0.217, 1.322, -0.370. Balance: long 10.1%, short 9.9%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #62: fundamental_operating_cash_flow_to_price

Meaning / matched source labels. cfp — Operating Cash flows to price. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [cfp]. Operating cash-flow (oancf) divided by market value of equity. If operating cash-flow is missing, replace by difference betwee net income (ib) and level of accruals, where the latter is the annual change in current assets (act) minus the annual change in cash and short-term investments (che), minus the annual change in current liabilities (lct) plus the annual change in debt in current liabilities (dlc) plus the annual change in payable income taxes (txp) plus depreciation (dp).

Ranking evidence. Tier B; latest ledger row 122; all recorded rows for this name: 122. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Desai, Rajgopal & Venkatachalam 2004, OpenAP #108 cfp |
| Data and construction inputs | Morningstar annual (twelve_months): operating_cash_flow, net_income, net_income_discontinuous_operations, current_assets, cash_cash_equivalents_and_marketable_securities, current_liabilities, current_debt_and_capital_lease_obligation, income_tax_payable, depreciation_and_amortization, total_assets; Morningstar snapshot: market cap; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | 1.627 / 0.521 / 0.279 |
| Best-six-month IC / return / alpha t | 3.366 / 3.293 / 3.604 |
| Largest correlation | 0.702 (sales_to_price) |
| Sharpe / target buy-and-hold Sharpe | 0.130 / 0.860 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. cfp, Desai, Rajgopal and Venkatachalam (2004), OpenAP #108: oancf / market value; when oancf is missing, (ib - accruals) / market; value, accruals = (act - l12.act - (che - l12.che)) - ((lct - l12.lct) - (dlc - l12.dlc) - (txp - l12.txp) - dp), as OpenAP's; cfp.py. Morningstar (twelve_months): operating_cash_flow, net_income less discontinued operations, current_assets,; cash_cash_equivalents_and_marketable_securities, current_liabilities, current_debt_and_capital_lease_obligation,; [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign +1. Run: 17 June formations with values, from 2010-07-01, median 488 constituents with a value (min 436). Look-ahead check passed (window ending 2012-06-06). 3/4: IC, return and alpha rows through 6-month windows (return windows mixed); copy check failed (0.702 with sales_to_price). IC 1.627 (best 3.366), return 0.521 (best 3.293), alpha 0.279 (best 3.604); copy check 0.702 (sales_to_price). Windows: IC 2016-04-06 to 2016-12-06 (3.37); return 2014-09-18 to 2015-08-05 (-3.05), 2016-06-10 to 2017-01-03 (3.29) and 2019-09-16 to 2020-03-18 (-3.29); alpha 2023-07-26 to 2024-02-26 (3.60). Sub-period return t -1.428, 0.502, 1.053. Balance: long 10.0%, short 9.9%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #63: fundamental_investment_to_revenue_vs_own_mean

Meaning / matched source labels. Investment — Investment to revenue. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [Investment]. Ratio of capital investment (capx) to revenue (revt) divided by the firm-specific 36-month rolling mean of that ratio. Exclude if revenue less than \$10m.

Ranking evidence. Tier B; latest ledger row 34; all recorded rows for this name: 34. Run date: 2026-10-26. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Titman, Wei & Xie 2004, OpenAP #103 Investment |
| Data and construction inputs | SPY ETF-constituents universe history; Morningstar Fundamental month-end universe snapshots (latest daily snapshot at or before each formation): financial_statements.period_ending_date, cash_flow_statement.capital_expenditure, income_statement.total_revenue (twelve_months, with the statements' period_ending_date); SPY daily bars for the session calendar |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4334 |
| Full IC / return / alpha t | -0.063 / 0.734 / 0.259 |
| Best-six-month IC / return / alpha t | 3.027 / 3.314 / 3.619 |
| Largest correlation | -0.026 (technical_mom_season_short) |
| Sharpe / target buy-and-hold Sharpe | 0.180 / 0.860 |
| Recorded V3 screens passed | 4 |
| Backtest link | https://www.quantconnect.cloud/backtest/5d2bda8af5dc7bed0d87948c1c6ab947/?theme=chrome |

Recorded compute annotations. Investment, Titman, Wei and Xie (2004), OpenAP #103: capital expenditure over revenue, capx / revt, divided by the; firm's own rolling mean of that ratio over the 36 months of its monthly panel up to and including the current month; (at least 24), left out when revenue is below $10 million, as OpenAP's Investment.py builds it. As in OpenAP's; m_aCompustat, a fiscal year's accounts are used from six months after its end month, for twelve months, the latest; fiscal year winning. Point in time: [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-10-26. Rule: the list's decile rule (long the top tenth, short the bottom tenth of the signed percentile rank among the session's SPY constituents); OpenAP sign -1. Timing as OpenAP's m_aCompustat; point in time from Morningstar month-end snapshots, each fiscal year as first seen. Morningstar capital_expenditure is stored positive (98.8% of 14,527 fiscal years; missing 0.9%). The 36-month mean runs over the monthly panel up to and including the current month, with at least 24 months, as OpenAP's asrol; revenue below $10 million is left out. Held 468 targets a session; results from 2009-07. 4/4 but exploratory: the first three rows passed only through best 6-month windows (IC 3.027, return 3.314, alpha 3.619); full-period t-stats -0.063, 0.734, 0.259. Pass gate re-read: no look-ahead (snapshots stamped at or before each formation, 6-month lag, trailing mean), NY stamps, session's own members, own-values rule, only research.spy/start/end, no filtering beyond the source. Sharpe ratios before costs. Turnover 0.5% a session. Backtest 5d2bda8af5dc7bed0d87948c1c6ab947 in project 38344225, save 20261026-233133 (named in its first log line): Sharpe ratio after costs 0.100 vs buy-and-hold of the targets 0.828 over the same 4272 sessions, so the fifth test FAILS. LEAN statistics: net profit 1.058%, drawdown 2.3%, 59046 trades. Public link in column W (made public Oct 29).

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #64: momseason_06_10y_spy_monthly_deciles

Meaning / matched source labels. MomSeason06YrPlus — Return seasonality years 6 to 10; ShortInterest — Short Interest. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [MomSeason06YrPlus]. Average return in the same month over the preceding 6-10 years.

Original source definition [ShortInterest]. Short-interest from Compustat (shortint) scaled by shares outstanding (shrout). Short-interest data are available bi-weekly with a four day lag. We use the mid-month observation to make sure data would be available in real time.

Ranking evidence. Tier B; latest ledger row 48; all recorded rows for this name: 48. Run date: 2026-10-26. Author: Xiafei Zeng. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | historical SPY constituents listed on NYSE/AMEX |
| Reference / project | Quantconnect factor catalog-151.md entry 32 MomSeason06YrPlus; Heston and Sadka (2008), Seasonality in the cross-section of stock returns, Table 2 Years 6-10 Annual; OpenSourceAP MomSeason06YrPlus.py and SignalDoc.csv |
| Data and construction inputs | US ETF Constituents weight; adjusted US Equities close; PIT Morningstar security_reference.exchange_id (NYS/ASE) |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # Source EW deciles: long highest seasonal-return tenth, short lowest tenth.
    return pd.DataFrame(
        np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0),
        index=values.index, columns=values.columns
    ).where(values.notna()) |
| Recorded sessions | 4333 |
| Full IC / return / alpha t | -0.158 / 0.426 / 0.241 |
| Best-six-month IC / return / alpha t | 3.825 / 3.264 / 3.500 |
| Largest correlation | -0.018 (market_m2_growth_1m) |
| Sharpe / target buy-and-hold Sharpe | 0.100 / 0.820 |
| Recorded V3 screens passed | 4 |
| Backtest link | https://www.quantconnect.com/project/38296815 |

Recorded compute annotations. Heston & Sadka (2008), Table 2, years6–10 annual; OpenSourceAP exact lags.; Formation month m predicts m+1: source calendar lags 71,83,95,107,119.; Fixed SPY-universe adaptation, retaining source NYSE/AMEX listing restriction.; Exact common-calendar last session, not the stock's stale last observed bar.; Calendar index includes all months, so shifts are genuine calendar lags.; Official Morningstar mapping NYS=NYSE, ASE=AMEX; LEAN also recognizes NYSE.; Month-end cross-sectional deciles stay [Abridged; full specification in companion CSV.]

Source test notes and limitations. Codex run 3. Catalog entry 32. Source calendar-month lags71/83/95/107/119 mean of available observations; monthly EW deciles, sign+1. Month-end ranks fixed before execution and carried through month; PIT monthly NYSE/AMEX classification and daily SPY membership mask. Historical SPY subset replaces CRSP full sample; adjusted closes; unknown QC bars remain NaN, no invented0. 208 formation months;139131 historical listing observations;514 targets with values;first2009-08-03;average328targets/session. All first3rows pass only via best126windows; full-period t-stats weak. Beforecost Sharpe0.10 vs buyhold0.82, turnover4.1%/session. Research screening 4/4 passed and point-in-time/source audit completed. WHO Xiafei Zeng matches project.json. Execution1, no retuning. Cost backtest COMPLETED, final cost comparison FAILED: template Sharpe after costs 0.004 versus buy-and-hold 0.796 over the same 4272 sessions, through 2026-07-29. Total return -0.146%; CAGR -0.009%; drawdown 3.800%; total fees USD615658.87; platform Sharpe -2.916 (different from template Sharpe). Verified save identity 20261027-022544. Valid backtest ID efa7e06ee6e4ee4b4ed7addf250ca2b8; name MomSeason06YrPlus xf Run3 Retry Save 20261027-022544. Original submission e34659c65098acc02c1606ebdd58ef40 read old ShortInterest save20261022-185941 and is excluded from this factor's results. Research signals end2026-10-23; backtest end2026-07-29 under returned platform date limit. Project link requires login; public sharing not enabled.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #65: price_log_market_value

Meaning / matched source labels. Size — Size. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [Size]. Log of monthly market value of equity (abs(prc)*shrout)).

Ranking evidence. Tier B; latest ledger row 165; all recorded rows for this name: 165. Run date: 2026-11-12. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Banz 1981, OpenAP #98 Size |
| Data and construction inputs | Morningstar snapshot: market cap; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4116 |
| Full IC / return / alpha t | 5.358 / 0.221 / 1.674 |
| Best-six-month IC / return / alpha t | 4.195 / -3.111 / -2.618 |
| Largest correlation | 0.846 (illiquidity) |
| Sharpe / target buy-and-hold Sharpe | 0.050 / 0.860 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Size, Banz (1981), OpenAP #98: the log of market value at month t, as OpenAP's Size.py (log(mve_c), mve_c = abs(prc) x shrout).; Market value from Morningstar's month-end snapshot (market_cap, 0 as missing; company level, where CRSP's mve_c is per share class).; Common construction (batches 9-10, price signals): SPY's constituents from the ETF-constituents listing (members from the listing, as; some rows lack weights); daily bars of every constituent from QC's US Equities (adjusted closes for [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-12, batch 10 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign -1. Adaptations (code comments): Morningstar's company-level market cap (CRSP's mve_c is per share class). Run: 146826 snapshot rows, total 33 s. 17 formations with values, from 2010-07-01; constituents with a value per formation: median 493, min 440; total time 33 s. Look-ahead check passed with the template's Nov 12 check (window ending 2025-11-12, a year before the factor's last value), copied into 38962264 on Ringo's ask. 2/4: IC over the full period (5.358); return through its best 6-month window (-3.111); alpha failed; copy check failed (0.846 with illiquidity). IC 5.358 (best 4.195), return 0.221 (best -3.111), alpha 1.674 (best -2.618). Windows: IC: 2012-08-03 to 2013-02-05, best t-stat 3.00; 2013-07-19 to 2014-03-04, best t-stat 3.44; 2014-06-04 to 2015-03-19, best t-stat 3.55; 2015-11-09 to 2016-12-09, best t-stat 3.77; 2017-11-27 to 2019-03-27, best t-stat 4.19; 2021-11-17 to 2022-06-14, best t-stat 3.49; 2022-08-23 to 2023-03-01, best t-stat 3.04 | Return series: 2019-09-17 to 2020-03-18, best t-stat -3.11 | Alpha: none. Sub-period return t 0.484, 0.162, -0.158. Balance: long 9.3%, short 10.0%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #66: fundamental_long_term_operating_asset_growth

Meaning / matched source labels. GrLTNOA — Growth in long term operating assets. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [GrLTNOA]. Annual growth in net operating assets, minus accruals. Net operating assets are (rect + invt + ppent + aco + intan + ao- ap- lco- lo) / at. Accruals are ( rect-l12.rect + invt - l12.invt + aco - l12.aco - (ap - l12.ap + lco - l12.lco) - dp ) / ((at + l12.at)/2)

Ranking evidence. Tier B; latest ledger row 128; all recorded rows for this name: 128. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Fairfield, Whisenant & Yohn 2003, OpenAP #147 GrLTNOA |
| Data and construction inputs | Morningstar annual (twelve_months): receivables, inventory, net_ppe, other_current_assets, goodwill_and_other_intangible_assets, other_non_current_assets, accounts_payable, other_current_liabilities, other_non_current_liabilities, total_assets, depreciation_and_amortization, net_income; Morningstar snapshot: raw price; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | 0.134 / 0.483 / 0.184 |
| Best-six-month IC / return / alpha t | -3.477 / 4.021 / -2.865 |
| Largest correlation | -0.278 (wti_crude_oil) |
| Sharpe / target buy-and-hold Sharpe | 0.120 / 0.860 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. GrLTNOA, Fairfield, Whisenant and Yohn (2003), OpenAP #147: (rect + invt + ppent + aco + intan + ao) / at less its value 12 months; earlier, less accruals (changes in rect, invt and aco less changes in ap and lco, less dp, over average at), as OpenAP's; GrLTNOA.py. SignalDoc filter abs(prc) > 5. Morningstar (twelve_months): receivables, inventory, net_ppe, other_current_assets,; goodwill_and_other_intangible_assets, other_non_current_assets, accounts_payable, other_current_liabilities, [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign +1. Run: 17 June formations with values, from 2010-07-01, median 477 constituents with a value (min 424); the copy check covered 2,973 sessions. Look-ahead check passed (window ending 2012-06-06). 3/4: IC and return rows through 6-month windows (return windows mixed), copy check; alpha row failed (best -2.865). IC 0.134 (best -3.477), return 0.483 (best 4.021), alpha 0.184 (best -2.865); copy check -0.278 (wti_crude_oil). Windows: IC 2011-02-08 to 2011-10-10 (-3.48); return 2011-04-29 to 2011-12-06 (-3.29), 2014-11-24 to 2015-07-20 (3.48) and 2025-07-22 to 2026-05-07 (4.02); alpha none. Sub-period return t -0.545, -0.518, 1.429. Balance: long 10.0%, short 9.9%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #67: fundamental_sales_to_price

Meaning / matched source labels. SP — Sales-to-price. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [SP]. Ratio of annual sales (sale) to market value of equity.

Ranking evidence. Tier B; latest ledger row 43; all recorded rows for this name: 43. Run date: 2026-10-26. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Barbee, Mukherji & Raines 1996, OpenAP #117 SP |
| Data and construction inputs | SPY ETF-constituents universe history; Morningstar Fundamental month-end universe snapshots (latest daily snapshot at or before each formation): financial_statements.period_ending_date, income_statement.total_revenue (twelve_months, with income_statement.period_ending_date), market_cap; SPY daily bars for the session calendar |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4334 |
| Full IC / return / alpha t | 3.390 / 1.071 / 0.178 |
| Best-six-month IC / return / alpha t | 3.579 / 3.466 / -3.722 |
| Largest correlation | -0.015 (market_m2_growth_1m) |
| Sharpe / target buy-and-hold Sharpe | 0.260 / 0.860 |
| Recorded V3 screens passed | 4 |
| Backtest link | https://www.quantconnect.cloud/backtest/4bc898d3f0621a05295309f2b4560898/?theme=chrome |

Recorded compute annotations. SP, Barbee, Mukherji and Raines (1996), OpenAP #117: annual sales over market value of equity, sale / mve, as OpenAP's; SP.py builds it. As in OpenAP's m_aCompustat, a fiscal year's accounts are used from six months after its end month,; for twelve months, the latest fiscal year winning; market value is the formation month's. Point in time: the accounts; come from Morningstar month-end snapshots (the latest daily snapshot stamped at or before each formation), each fiscal; year's figures as [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-10-26. Rule: the list's decile rule (long the top tenth, short the bottom tenth of the signed percentile rank among the session's SPY constituents); OpenAP sign +1. Sales present for all 14,597 fiscal years; market cap from the formation's snapshot. Timing as OpenAP's m_aCompustat; point in time from Morningstar month-end snapshots, each fiscal year as first seen. Held 478 targets a session; results from 2009-07. 4/4. The IC row passed over the full period (t 3.39, same sign as the return series, t 1.071); return passed only through its best 6-month window (3.466), and alpha only through a window of the opposite sign (-3.722, full-period 0.178). Pass gate re-read: no look-ahead (snapshots stamped at or before each formation, 6-month lag), NY stamps, session's own members, own-values rule, only research.spy/start/end, no filtering beyond the source. Sharpe ratios before costs. Turnover 0.4% a session. Backtest 4bc898d3f0621a05295309f2b4560898 in project 38344225, save 20261027-000534 (named in its first log line): Sharpe ratio after costs 0.282 vs buy-and-hold of the targets 0.831 over the same 4273 sessions, so the fifth test FAILS. LEAN statistics: net profit 6.279%, drawdown 3.9%, 66885 trades. Public link in column W (made public Oct 29).

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #68: fundamental_percent_operating_accruals

Meaning / matched source labels. PctAcc — Percent Operating Accruals. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [PctAcc]. Income before extraordinary items (ib) minus net cash flow (oancf) divided by absolute value of ib. If oancf is missing, PctAcc is defined as ( (act - act$_{t-12}$) - (che - che$_{t-12}$) - (  (lct - lct$_{t-12}$) - (dlc - dlc$_{t-12}$) - (txp - txp$_{t-12}$) - dp ) )/abs(ib). In either case, if ib is equal to 0, divide by .01 instead. Exclude if price less than 5.

Ranking evidence. Tier B; latest ledger row 119; all recorded rows for this name: 119. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Hafzalla, Lundholm & Van Winkle 2011, OpenAP #94 PctAcc |
| Data and construction inputs | Morningstar annual (twelve_months): net_income, net_income_discontinuous_operations, operating_cash_flow, current_assets, cash_cash_equivalents_and_marketable_securities, current_liabilities, current_debt_and_capital_lease_obligation, income_tax_payable, depreciation_and_amortization, total_assets; Morningstar snapshot: raw price; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | 1.761 / 0.136 / 0.548 |
| Best-six-month IC / return / alpha t | 2.594 / -3.521 / 2.789 |
| Largest correlation | -0.384 (gross_profits_to_assets) |
| Sharpe / target buy-and-hold Sharpe | 0.030 / 0.860 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. PctAcc, Hafzalla, Lundholm and Van Winkle (2011), OpenAP #94: (ib - oancf) / |ib| (0.01 in place of |ib| when ib is 0); when; oancf is missing, the balance-sheet accruals ((act - l12.act) - (che - l12.che) - ((lct - l12.lct) - (dlc - l12.dlc) - (txp -; l12.txp) - dp)) over |ib|, as OpenAP's PctAcc.py. SignalDoc filter abs(prc) > 5. Morningstar (twelve_months): net_income less; discontinued operations, operating_cash_flow, current_assets, cash_cash_equivalents_and_marketable_securities,; [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign -1. Run: 17 June formations with values, from 2010-07-01, median 488 constituents with a value (min 434). Look-ahead check passed (window ending 2012-06-06). 2/4: return row through 6-month windows (mixed directions), copy check. IC 1.761 (best 2.594), return 0.136 (best -3.521), alpha 0.548 (best 2.789); copy check -0.384 (gross_profits_to_assets). Windows: IC none; return 2019-09-16 to 2020-03-19 (-3.52) and 2021-11-03 to 2022-05-17 (3.27); alpha none. Sub-period return t -1.440, 0.386, 1.040. Balance: long 10.0%, short 9.9%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #69: price_dividend_yield_expected_class

Meaning / matched source labels. cfp — Operating Cash flows to price; DivYieldST — Predicted div yield next month. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [cfp]. Operating cash-flow (oancf) divided by market value of equity. If operating cash-flow is missing, replace by difference betwee net income (ib) and level of accruals, where the latter is the annual change in current assets (act) minus the annual change in cash and short-term investments (che), minus the annual change in current liabilities (lct) plus the annual change in debt in current liabilities (dlc) plus the annual change in payable income taxes (txp) plus depreciation (dp).

Original source definition [DivYieldST]. Using CRSP distributions, keep only distcd beginning in 12 and if the third digit of distcd is 3, 4, or 5.  Also keep only if stock paid a dividend in the last 12 months.  Define Ediv1 = div 2 months ago if distcd's 3rd digit is 0, 1, or 3.  Define Ediv1 = div 5 months ago if the distcd 3rd digit is 4.  Define Ediv = div 11 months ago if the distcd 3rd digit is 5.  Define Edy1 as Ediv1/abs(prc).  Finally, discretize Edy1 to smooth around the huge mass at 0 as follows: DivYieldST = 0 if Edy1 = 0, 1 if Edy is between 0 and 0.005, 2 if Edy1 is between 0.005 and 0.010, and 3 if Edy > 0.010.

Ranking evidence. Tier B; latest ledger row 152; all recorded rows for this name: 152. Run date: 2026-11-12. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Litzenberger & Ramaswamy 1979, OpenAP #30 DivYieldST |
| Data and construction inputs | QC US Equity Security Master Dividend history (distribution per share, by ex-date); QC US Equities daily bars of SPY's constituents (raw closes, adjusted closes); SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | # Discrete signal: OpenAP's sort is long the largest category and short the smallest, equally weighted legs; the positions are
# set in compute, so the values are the positions
rule = None |
| Recorded sessions | 4346 |
| Full IC / return / alpha t | 2.077 / 0.127 / 1.353 |
| Best-six-month IC / return / alpha t | 2.993 / -2.724 / 3.265 |
| Largest correlation | 0.365 (intangible_return_cfp) |
| Sharpe / target buy-and-hold Sharpe | 0.030 / 0.880 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. DivYieldST, Litzenberger and Ramaswamy (1979), OpenAP #30: the expected dividend yield class, as OpenAP's DivYieldST.py: Edy1 = the; dividend paid (by ex-date month) 2 months back over the month-end price, for stocks with a dividend in the last 12 months; 0 if; Edy1 = 0, else its tercile 1-3 among positive values. QC's Dividend history does not mark specials or payment frequency, so every; distribution counts and all payers use the 2-month lag (OpenAP: ordinary dividends only, 5 or 11 months [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-12, batch 10 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: OpenAP's discrete sort (long the largest category, short the smallest, equal-weighted legs; positions set in compute, rule = None). Formation: SignalDoc portfolio period 1, start month 6, sign +1. Adaptations (code comments): QC's Dividend history has no CRSP distribution or frequency codes, so specials are included and every payer uses the 2-month lag (OpenAP: ordinary dividends, 5 or 11 months for semiannual or annual payers); terciles over each month's constituents; SignalDoc gives no portfolio period or start month, so OpenAP's defaults (monthly, June). The comment's OpenAP number was corrected (#149 to #30) after the run; code otherwise as run. Long leg (class 3) about 11% of names, short leg (class 0) about 67%. Run: daily bars for 907 symbols, 4670 sessions, in 40 s. 36486 dividend rows for 723 symbols. 208 formations with both legs, from 2009-08-01; constituents with a value per formation: median 407; long 11.0%, short 67.3% on average; total time 60 s. Look-ahead check passed with the template's Nov 12 check (window ending 2025-11-12, a year before the factor's last value), copied into 38962264 on Ringo's ask. 2/4: IC failed; return failed; alpha through its best 6-month window (3.265); copy check passed (0.365 with intangible_return_cfp). IC 2.077 (best 2.993), return 0.127 (best -2.724), alpha 1.353 (best 3.265). Windows: IC: none | Return series: none | Alpha: 2026-01-14 to 2026-08-03, best t-stat 3.27. Sub-period return t 0.389, 0.234, -0.318. Balance: long 10.9%, short 67.3%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #70: fundamental_market_leverage

Meaning / matched source labels. Leverage — Market leverage. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [Leverage]. Total liabilities (lt) divided by market value of equity.

Ranking evidence. Tier B; latest ledger row 113; all recorded rows for this name: 113. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Bhandari 1988, OpenAP #74 Leverage |
| Data and construction inputs | Morningstar annual (twelve_months): total_liabilities_net_minority_interest, total_assets, net_income; Morningstar snapshot: market cap; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | 3.155 / 0.127 / 0.800 |
| Best-six-month IC / return / alpha t | 3.667 / 3.398 / -2.961 |
| Largest correlation | 0.633 (sales_to_price) |
| Sharpe / target buy-and-hold Sharpe | 0.030 / 0.860 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Leverage, Bhandari (1988), OpenAP #74: total liabilities over market value, as OpenAP's Leverage.py. Morningstar:; total_liabilities_net_minority_interest (twelve_months), market cap.; Common construction (batch 9): SPY's constituents from the ETF-constituents listing (stamps kept; members from the listing, as; some rows lack weights); Morningstar month-end snapshots, each fiscal year or quarter used as first seen and only from then;; annual figures as OpenAP's m_aCompustat (from six months [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign +1. Run: 17 June formations with values, from 2010-07-01, median 488 constituents with a value (min 436). Look-ahead check passed (window ending 2012-06-06). 3/4: full-period IC t 3.155 (positive, as the return) and IC windows; return row through 6-month windows (mixed directions); copy check 0.633 with sales_to_price; alpha row failed (best -2.961). IC 3.155 (best 3.667), return 0.127 (best 3.398), alpha 0.8 (best -2.961); copy check 0.633 (sales_to_price). Windows: IC 2016-02-29 to 2016-11-30 (3.67) and 2021-11-30 to 2022-06-03 (3.20); return 2016-06-28 to 2017-01-06 (3.40) and 2019-09-13 to 2020-03-18 (-3.23); alpha none. Sub-period return t -0.370, 0.036, 0.409. Balance: long 10.0%, short 9.9%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #71: fundamental_tangibility

Meaning / matched source labels. tang — Tangibility. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [tang]. Cash and short-term investments (che) plus .715*receivables (rect) + .547*inventory (invt) + .535* property, plant and equipment (ppent), scaled by total assets (at). Only defined for manufacturing firms (SIC $\geq$ 2000 and SIC <4000). Exclude the lowest tercile of manufacturing firms by total assets.

Ranking evidence. Tier B; latest ledger row 131; all recorded rows for this name: 131. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Hahn & Lee 2009, OpenAP #90 tang |
| Data and construction inputs | Morningstar annual (twelve_months): cash_cash_equivalents_and_marketable_securities, receivables, inventory, gross_ppe, total_assets, net_income; Morningstar snapshot: SIC code; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4344 |
| Full IC / return / alpha t | -0.060 / 2.361 / 0.126 |
| Best-six-month IC / return / alpha t | -2.415 / 3.794 / 4.320 |
| Largest correlation | 0.535 (bid_ask_spread_cs) |
| Sharpe / target buy-and-hold Sharpe | 0.570 / 0.870 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. tang, Hahn and Lee (2009), OpenAP #90: (che + 0.715 rect + 0.547 invt + 0.535 ppegt) / at, manufacturing firms only (SIC 2000; to 3999), as OpenAP's tang.py. Morningstar (twelve_months): cash_cash_equivalents_and_marketable_securities, receivables,; inventory, gross_ppe, total_assets; SIC from the Morningstar snapshot.; Common construction (batch 9): SPY's constituents from the ETF-constituents listing (stamps kept; members from the listing, as; some rows lack weights); Morningstar month-end [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 1, start month 6, sign +1. Run: 208 monthly formations with values, from 2009-08-01, median 165 constituents with a value (min 148), SIC 2000 to 3999 only. Look-ahead check passed (window ending 2012-06-06). 3/4: return and alpha rows through 6-month windows (all positive), copy check; IC row failed (best -2.415). IC -0.06 (best -2.415), return 2.361 (best 3.794), alpha 0.126 (best 4.32); copy check 0.535 (bid_ask_spread_cs). Windows: IC none; return 2016-06-28 to 2016-12-23 (3.03), 2017-07-28 to 2018-01-29 (3.13) and 2025-11-04 to 2026-07-22 (3.79); alpha 2021-09-15 to 2022-04-18 (4.32) and 2025-12-23 to 2026-09-30 (3.77). Sub-period return t 0.262, 1.706, 2.100. Balance: long 10.3%, short 9.7%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #72: fundamental_net_debt_financing

Meaning / matched source labels. NetDebtFinance — Net debt financing. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [NetDebtFinance]. Long-term debt issuance (dltis) minus long-term debt reduction (dltr) minus current debt changes (dlcch), scaled by average total assets (at) in years t-1 and t. Replace missing values of dlcch with 0. Exclude if ratio is greater than 1.

Ranking evidence. Tier B; latest ledger row 95; all recorded rows for this name: 95. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Bradshaw, Richardson & Sloan 2006, OpenAP #24 NetDebtFinance |
| Data and construction inputs | Morningstar annual (twelve_months): long_term_debt_issuance, long_term_debt_payments, net_short_term_debt_issuance, total_assets, net_income; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | -0.169 / 0.129 / 0.103 |
| Best-six-month IC / return / alpha t | -2.946 / -2.962 / -2.541 |
| Largest correlation | 0.217 (investment_to_revenue_vs_own_mean) |
| Sharpe / target buy-and-hold Sharpe | 0.030 / 0.850 |
| Recorded V3 screens passed | 1 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. NetDebtFinance, Bradshaw, Richardson and Sloan (2006), OpenAP #24: (dltis - dltr + dlcch) / average of total assets now and 12; months earlier, missing dlcch as 0, left out when the ratio's size exceeds 1, as OpenAP's NetDebtFinance.py. Morningstar; (twelve_months): long_term_debt_issuance, long_term_debt_payments (size), net_short_term_debt_issuance, total_assets.; Common construction (batch 9): SPY's constituents from the ETF-constituents listing (stamps kept; members from the listing, as; [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign -1. Run: 17 June formations with values, from 2010-07-01 (the constituents data start in July 2009, after the June 2009 formation), median 471 constituents with a value (min 368). Look-ahead check passed (window ending 2012-06-06). 1/4: none of the first three rows. IC -0.169 (best -2.946), return 0.129 (best -2.962), alpha 0.103 (best -2.541); copy check 0.217 (investment_to_revenue_vs_own_mean). Windows: none. Sub-period return t -0.979, 0.077, 0.828. Balance: long 10.0%, short 9.9%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #73: liquidity_zero_trade_days_6m

Meaning / matched source labels. zerotrade6M — Days with zero trades. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [zerotrade6M]. In each month, count the number of days with no trades. Define zerotrade as the number of days without trades plus (the sum of monthly turnover (vol/shrout) divided by 48*10$^5$), multiplied by 21/number of trading days per month. Zerotrade is the 6-month average of that variable.

Ranking evidence. Tier B; latest ledger row 135; all recorded rows for this name: 135. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Liu 2006, OpenAP #70 zerotrade6M |
| Data and construction inputs | QC US Equities daily bars (raw closes and volumes) for SPY's constituents from one month before 2008-11; Morningstar snapshot: shares outstanding, security exchange id (month-end, from 2008-11); SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4344 |
| Full IC / return / alpha t | -1.531 / 0.082 / 1.522 |
| Best-six-month IC / return / alpha t | -3.578 / 3.861 / -3.041 |
| Largest correlation | 0.820 (short_interest) |
| Sharpe / target buy-and-hold Sharpe | 0.020 / 0.810 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. zerotrade6M, OpenAP #70: turnover-adjusted zero-trading days over six months (LM6) of; Liu (2006), as OpenAP's ZZ1_zerotrade_zerotradeAlt1_zerotradeAlt12.py: (zero-volume days + (1 / turnover) / 11000) x 21 x 6 / days,; over the six months, turnover being the sum of daily volume / shares outstanding (in thousands, as CRSP's shrout), the value at; month t from the six months ending at t-1 (OpenAP's lag). SignalDoc filter exchcd == 1: NYSE only, from Morningstar's security exchange; id. QC raw [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 1, start month 12, sign +1. Run: 208 monthly formations with values, from 2009-08-01, median 343 NYSE constituents with a value (min 331); the copy check covered 2,198 sessions. Look-ahead check passed (window ending 2012-06-06). 3/4: IC, return and alpha rows through 6-month windows (mixed directions); copy check failed (0.820 with short_interest). IC -1.531 (best -3.578), return 0.082 (best 3.861), alpha 1.522 (best -3.041); copy check 0.820 (short_interest). Windows: IC 2011-05-04 to 2011-11-29 (3.20) and 2012-07-18 to 2013-02-14 (-3.58); return 2011-02-08 to 2011-10-04 (3.86) and 2016-12-07 to 2017-06-08 (3.01); alpha 2021-02-01 to 2021-07-30 (-3.04). Sub-period return t 0.248, 0.310, -0.444. Balance: long 10.1%, short 9.8%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #74: price_trend_factor

Meaning / matched source labels. TrendFactor — Trend Factor. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [TrendFactor]. See paper section 2.1 and 2.2

Ranking evidence. Tier B; latest ledger row 147; all recorded rows for this name: 147. Run date: 2026-11-12. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Han, Zhou & Zhu 2016, OpenAP #1 TrendFactor |
| Data and construction inputs | QC US Equities daily bars of SPY's constituents (split-adjusted closes from 2005-01, adjusted closes, raw closes); SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4325 |
| Full IC / return / alpha t | 0.709 / 0.273 / 0.077 |
| Best-six-month IC / return / alpha t | -3.904 / 3.900 / 3.350 |
| Largest correlation | 0.414 (mom_12m_off_season) |
| Sharpe / target buy-and-hold Sharpe | 0.070 / 0.840 |
| Recorded V3 screens passed | 4 |
| Backtest link | https://www.quantconnect.cloud/backtest/52871e9efff7214ac145f8741ee87721/?theme=chrome |

Recorded compute annotations. TrendFactor, Han, Zhou and Zhu (2016), OpenAP #1: the sum of each normalized moving average of split-adjusted daily closes (3 to; 1000 days) times the mean of its slope from monthly cross-sectional regressions of next-month returns on those averages over the past; 12 months, as OpenAP's TrendFactor.py. Regressions over each month's SPY constituents (OpenAP: all CRSP stocks passing the filters; below), so slopes start with the listing in 2009. QC split-adjusted daily closes from 2005-01; monthly [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-12, batch 10 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 1, start month 6, sign +1. Adaptations (code comments): cross-sectional regressions over each month's constituents with a raw price of 5 or more (OpenAP: all CRSP stocks with exchange, share-code, price and NYSE-size filters; the size cut is left out). The comment's OpenAP number was corrected (#41 to #1) after the run; code otherwise as run. Earlier result: Ruiming posted TrendFactor in Slack on Oct 15 (V1 template, before the ledger), 0/4. Run: daily bars for 907 symbols, 4418 sessions, in 36 s. moving averages done, 69 s. cross-sectional regressions in 207 months, from 2009-07. [Middle narrative abridged; full source notes in CSV.] agnostics (cell 6, not retests): plain daily t 0.273, 0.287 without the top 0.1% of days (5 days); positive in 7 of 18 calendar years; long leg t 2.667, short leg t -2.378; t without Paramount (VIAC) rows 0.202 (1006 rows); largest annual contribution by target +0.0003 (VIAC), smallest -0.0003 (NFLX). Sharpe ratios before costs. All four rows passed: saved and backtested on Ringo's ask (Nov 12), from a rerun on Nov 12; the rerun printed the same tests table as this row. Saved as 20261112-210626 (traded as is). Backtest 52871e9efff7214ac145f8741ee87721 in project 38962264, save 20261112-210626 (named in its first log line): Sharpe ratio after costs 0.014 vs buy-and-hold of the targets 0.811 over the same 4263 sessions (reported only: V3 no longer requires beating buy-and-hold). LEAN statistics: net profit 0.167%, drawdown 5.6%, 67690 trades. Public link in column W once it is made public.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #75: fundamental_earnings_surprise_sue

Meaning / matched source labels. EarningsSurprise — Earnings Surprise; Price — Price. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [EarningsSurprise]. EPS (epspxq) minus EPS twelve months ago - Drift, scaled by standard deviation of that expression. Drift is the average earnings growth (EPS - EPS twelve months ago) over the past two years. Exclude if price less than 5

Original source definition [Price]. Log of absolute value of price (prc).

Ranking evidence. Tier B; latest ledger row 36; all recorded rows for this name: 36. Run date: 2026-10-26. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Foster, Olsen & Shevlin 1984, OpenAP #138 EarningsSurprise |
| Data and construction inputs | SPY ETF-constituents universe history; Morningstar Fundamental month-end universe snapshots (latest daily snapshot at or before each formation) from 2004: earning_reports.basic_eps and earning_reports.period_ending_date (three_months), price (raw); SPY daily bars for the session calendar |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4334 |
| Full IC / return / alpha t | 2.228 / 0.051 / 0.594 |
| Best-six-month IC / return / alpha t | 3.755 / -2.703 / -2.818 |
| Largest correlation | 0.025 (technical_mom_12m_off_season) |
| Sharpe / target buy-and-hold Sharpe | 0.010 / 0.850 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. EarningsSurprise, Foster, Olsen and Shevlin (1984), OpenAP #138: standardized unexpected earnings, as OpenAP's; EarningsSurprise.py builds it on its monthly panel of quarterly EPS (epspxq): surprise = eps - l12.eps - drift, where; drift is the mean of (eps - l12.eps) at lags 3, 6, ..., 24 months; the signal is the surprise over the standard; deviation (n - 1) of the surprise at lags 3, 6, ..., 24 (means and deviations over the lags present; a deviation of; 1e-10 or less leaves it missing). [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-10-26. Rule: the list's decile rule (long the top tenth, short the bottom tenth of the signed percentile rank among the session's SPY constituents); OpenAP sign +1. Timing as OpenAP's m_QCompustat (a quarter used from the later of three months after its end month and its announcement month, for three months; announced more than six months late is dropped); the month a quarter first appears in Morningstar's month-end snapshots stands in for the announcement month. EPS is Morningstar's basic_eps (Compustat's epspxq excludes extraordinary items; US GAAP dropped those in 2015). 59,572 quarters with EPS from 273 month-end snapshots (2004 onward). Price below $5 at formation (raw) left out, the list's filter. Held 468 targets a session; results from 2009-07. 2/4: only the IC row (full-period 2.228, best 6-month 3.755) and the copy check passed; the decile positions earned nothing (return t 0.051, best window -2.703; alpha 0.594, -2.818). Sharpe ratios before costs. Turnover 1.6% a session. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #76: fundamental_intangible_return_sales

Meaning / matched source labels. cfp — Operating Cash flows to price; IntanBM — Intangible return using BM; IntanCFP — Intangible return using CFtoP; IntanEP — Intangible return using EP; IntanSP — Intangible return using Sale2P. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [cfp]. Operating cash-flow (oancf) divided by market value of equity. If operating cash-flow is missing, replace by difference betwee net income (ib) and level of accruals, where the latter is the annual change in current assets (act) minus the annual change in cash and short-term investments (che), minus the annual change in current liabilities (lct) plus the annual change in debt in current liabilities (dlc) plus the annual change in payable income taxes (txp) plus depreciation (dp).

Original source definition [IntanBM]. In each month, run a cross-sectional regression of a firm's five-year stock return on 5 year lagged log BM (book equity (ceq)/market value of equity) and a constructed regressor that is the change in log BM from 5 years ago to today plus the five-year stock return. The residual from that regression is IntanBM.

Original source definition [IntanCFP]. In each month, run a cross-sectional regression of a firm's five-year stock return on the 5 year lagged log CFP, where CFP = (income before extraordinary items (ib) plus depreciation (dp))/market value of equity, and a constructed regressor that is the change in log CFP from 5 years ago to today plus the five-year stock return. The residual from that regression is IntanCFP.

Original source definition [IntanEP]. In each month, run a cross-sectional regression of a firm's five-year stock return on the 5 year lagged log EP, where EP = income before extraordinary items (ib)/market value of equity, and a constructed regressor that is the change in log EP from 5 years ago to today plus the five-year stock return. The residual from that regression is IntanEP.

Original source definition [IntanSP]. In each month, run a cross-sectional regression of a firm's five-year stock return on 5 year lagged log SP (sales (sale)/market value of equity) and a constructed regressor that is the change in log SP from 5 years ago to today plus the five-year stock return. The residual from that regression is IntanSP.

Ranking evidence. Tier B; latest ledger row 145; all recorded rows for this name: 145. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Daniel & Titman 2006, OpenAP #68 IntanSP |
| Data and construction inputs | Morningstar annual (twelve_months): total_revenue, total_assets, net_income; Morningstar snapshot: market cap (month-end, from 2005-06); month-end snapshots through qb.add_universe; QC US Equities daily bars (adjusted closes) for SPY's constituents from one month before 2005-06; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | 2.094 / 0.531 / 0.031 |
| Best-six-month IC / return / alpha t | 3.554 / 3.092 / 3.486 |
| Largest correlation | 0.677 (intangible_return_cfp) |
| Sharpe / target buy-and-hold Sharpe | 0.130 / 0.870 |
| Recorded V3 screens passed | 4 |
| Backtest link | https://www.quantconnect.cloud/backtest/688fc0f3e8c26b07334ce73c372fd7f1/?theme=chrome |

Recorded compute annotations. IntanSP, Daniel and Titman (2006), OpenAP #68: the residual of each month's cross-sectional regression of the 60-month return on; the 60-month lag of log(sale / market value) and (its 60-month change + the 60-month return), as OpenAP's; ZZ1_IntanBM_IntanSP_IntanCFP_IntanEP.py; regressions among that month's SPY constituents (OpenAP: all firms). OpenAP trims the; 60-month return at its 1st and 99th percentiles over the whole sample; point in time here, within each month's constituents.; 60-month [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign -1. Run: 17 June formations with values, from 2010-07-01, median 459 constituents with a value (min 353); the copy check covered 4,108 sessions. Look-ahead check passed (window ending 2012-06-06). 4/4: all four rows, the IC, return and alpha rows only through best 6-month windows (IC 3.55 and return 3.09 positive; alpha windows 3.00, -3.09 and 3.49; full-period t 2.094, 0.531, 0.031), copy check 0.677 with intangible_return_cfp (below 0.7; sales_to_price 0.616). Code re-read against OpenAP ZZ1_IntanBM_IntanSP_IntanCFP_IntanEP.py: same regression, with the [Middle narrative abridged; full source notes in CSV.] 021-11-10 (3.00), 2025-07-09 to 2026-01-06 (-3.09) and 2026-01-28 to 2026-08-04 (3.49). Sub-period return t 0.527, 0.169, 0.352. Balance: long 9.8%, short 9.9%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. All four rows passed: pass-gate diagnostics in the report; saved and backtested on Ringo's ask (Nov 11), from a rerun with data one session longer and the shared dataset regenerated Nov 11 (39 factors). Saved as 20261111-175401 (positions traded as they are). Backtest 688fc0f3e8c26b07334ce73c372fd7f1 in project 38962264, save 20261111-175401 (named in its first log line): Sharpe ratio after costs 0.079 vs buy-and-hold of the targets 0.847 over the same 4053 sessions (reported only: V3 no longer requires beating buy-and-hold). LEAN statistics: net profit 1.35%, drawdown 4.5%, 28775 trades. Public link in column W (made public Nov 11).

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #77: tsmom_12m_sp1500

Meaning. Time-series momentum across S&P 1500 stocks: use each stock's own trailing 12-month performance to determine directional exposure rather than rank only relative winners.

Ranking evidence. Tier B; latest ledger row 3; all recorded rows for this name: 3. Run date: 2026-10-21. Author: Derek. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | the S&P Composite 1500's stocks (SPY's, MDY's and IJR's constituents) |
| Reference / project | Moskowitz, Ooi and Pedersen (2012), Time series momentum, Journal of Financial Economics 104(2); list time-series-momentum-sp1500.md, entry 1 |
| Data and construction inputs | constituents universes of SPY, MDY and IJR; the stocks' daily closes |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # Long when the past 12 months' return is positive, short when it is negative
    return np.sign(values) |
| Recorded sessions | 4331 |
| Full IC / return / alpha t | -2.560 / 0.024 / 0.351 |
| Best-six-month IC / return / alpha t | -2.830 / 2.974 / -2.804 |
| Largest correlation | 0.054 (technical_mom_12m_off_season) |
| Sharpe / target buy-and-hold Sharpe | 0.010 / 0.740 |
| Recorded V3 screens passed | 1 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. The targets: the stocks in SPY, MDY or IJR on each date. Each row lists the members of the session before its stamp, so stamp it at the start of that session.; On every date any of the three lists, each ETF's latest list; a stock is a target when it is in at least one of them; Each session's value: the stock's return over the past 252 sessions, to the close of the session before; A column per stock that was ever a constituent, so each is a target. A stock gets a value only on the sessions it's [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude Code run 12. List entry 1: each S&P 1500 stock long or short on the sign of its own past 252-session return to the previous close (the source's rule, without its volatility scaling, as the list specifies). ETF constituents data starts June 2009, so results run from 2009-07. Held 1439 targets a session on average.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #78: fundamental_book_leverage

Meaning / matched source labels. BookLeverage — Book leverage (annual). The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [BookLeverage]. Total assets (at) divided by book value of equity plus deferred taxes (txditc) and preferred stock. Equity is shareholder equity (seq) if available, or book equity (ceq) plus preferred stock (pstk, if missing pstkrv, if missing pstkl), or total assets minus total liabilities (lt).

Ranking evidence. Tier B; latest ledger row 103; all recorded rows for this name: 103. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Fama & French 1992, OpenAP #45 BookLeverage |
| Data and construction inputs | Morningstar annual (twelve_months): stockholders_equity, common_stock_equity, preferred_stock, total_assets, total_liabilities_net_minority_interest, non_current_deferred_taxes_liabilities, net_income; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | -0.739 / 0.018 / 0.088 |
| Best-six-month IC / return / alpha t | 2.136 / -2.989 / 2.917 |
| Largest correlation | -0.397 (sales_to_price) |
| Sharpe / target buy-and-hold Sharpe | 0.000 / 0.860 |
| Recorded V3 screens passed | 1 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. BookLeverage, Fama and French (1992), OpenAP #45: total assets over book equity, book equity being shareholder equity (seq; else; ceq + preferred; else at - lt) + txditc - preferred, missing when it is 0, as OpenAP's BookLeverage.py (preferred is pstk;; Morningstar lacks pstkrv and pstkl). Morningstar (twelve_months): stockholders_equity, common_stock_equity, preferred_stock,; total_assets, total_liabilities_net_minority_interest, non_current_deferred_taxes_liabilities (zero-filled).; Common [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign -1. Run: 17 June formations with values, from 2010-07-01, median 386 constituents with a value (min 318); fewer than other entries, as book equity is missing where Morningstar has no preferred_stock. Look-ahead check passed (window ending 2012-06-06). 1/4: none of the first three rows. IC -0.739 (best 2.136), return 0.018 (best -2.989), alpha 0.088 (best 2.917); copy check -0.397 (sales_to_price). Windows: none. Sub-period return t 0.028, 0.196, -0.238. Balance: long 10.1%, short 9.9%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #79: fundamental_inventory_growth

Meaning / matched source labels. InvGrowth — Inventory Growth. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [InvGrowth]. Defate invt growth using gnp deflator.  Signal is deflated invt growth rate from fiscal year t to fiscal year t-1.  Drop if 1 digit sic code is 4 or 6, or if at or ppent <= 0

Ranking evidence. Tier B; latest ledger row 151; all recorded rows for this name: 151. Run date: 2026-11-12. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Belo & Lin 2012, OpenAP #25 InvGrowth |
| Data and construction inputs | Morningstar annual (twelve_months): inventory, net_ppe, total_assets, net_income; Morningstar snapshot: SIC code; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4116 |
| Full IC / return / alpha t | 1.442 / 0.003 / 0.628 |
| Best-six-month IC / return / alpha t | 2.659 / -3.227 / 3.472 |
| Largest correlation | -0.373 (operating_profitability_rd_adjusted) |
| Sharpe / target buy-and-hold Sharpe | 0.000 / 0.870 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. InvGrowth, Belo and Lin (2012), OpenAP #25: inventory over inventory 12 months earlier minus 1, dropping SIC 4xxx and 6xxx and; requiring at > 0 and ppent > 0 or missing, as OpenAP's InvGrowth.py. OpenAP deflates invt by the GNP deflator of each month; the; deflator ratio is the same for every stock in a month, so it does not change ranks and is left out. invt zero-filled as in; OpenAP's m_aCompustat; SIC from Morningstar's snapshot (OpenAP: Compustat sic).; Common construction (batches 9-10): [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-12, batch 10 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign -1. Adaptations (code comments): the GNP deflator is left out because its ratio is the same for every stock in a month and does not change ranks; SIC from Morningstar. Run: 233 month-end snapshots, 163680 rows, in 36 s. 13451 fiscal years. 17 formations with values, from 2010-07-01; constituents with a value per formation: median 296, min 269; total time 37 s. Look-ahead check passed with the template's Nov 12 check (window ending 2025-11-12, a year before the factor's last value), copied into 38962264 on Ringo's ask. 3/4: IC failed; return through its best 6-month window (-3.227); alpha through its best 6-month window (3.472); copy check passed (-0.373 with operating_profitability_rd_adjusted). IC 1.442 (best 2.659), return 0.003 (best -3.227), alpha 0.628 (best 3.472). Windows: IC: none | Return series: 2014-04-29 to 2015-01-20, best t-stat -3.23 | Alpha: 2019-02-11 to 2019-08-20, best t-stat 3.47; 2023-07-10 to 2024-01-08, best t-stat 3.06. Sub-period return t -1.126, 1.155, -0.274. Balance: long 10.0%, short 9.8%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — Stock factors and stock-selection implementations #80: streversal_spy_monthly_deciles

Meaning / matched source labels. STreversal — Short term reversal. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [STreversal]. Stock return (ret) over the previous month.

Ranking evidence. Tier C; latest ledger row 47; all recorded rows for this name: 47. Run date: 2026-10-26. Author: Xiafei Zeng. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's historical constituents |
| Reference / project | Quantconnect factor catalog-151.md entry 2 STreversal; Jegadeesh (1990), Evidence of Predictable Behavior of Security Returns, Table 2 S1 Jan-Dec; OpenSourceAP STreversal.py and SignalDoc.csv |
| Data and construction inputs | US ETF Constituents weight; US Equities adjusted daily close aggregated to exact completed calendar-month return |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # Source EW deciles: long top tenth of negative-return ranks, short bottom tenth.
    return pd.DataFrame(
        np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0),
        index=values.index, columns=values.columns
    ).where(values.notna()) |
| Recorded sessions | 4333 |
| Full IC / return / alpha t | 0.372 / 1.099 / -0.002 |
| Best-six-month IC / return / alpha t | 2.493 / 2.990 / -3.061 |
| Largest correlation | -0.015 (technical_mom_12m_off_season) |
| Sharpe / target buy-and-hold Sharpe | 0.270 / 0.860 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Catalog #2 STreversal, Jegadeesh (1990), OpenAP sign -1, monthly deciles.; Exact calendar-month returns; historical SPY targets replace CRSP's full sample.; Cross-target comparison lives in compute; held ranks stay fixed within the month.

Source test notes and limitations. Codex run 3. Catalog entry 2. Source sign -1, equal-weight monthly deciles; exact calendar-month return, not 21-session approximation. Historical SPY universe adaptation of CRSP full sample; unknown QC bars remain NaN, not invented 0. 207 formations, 849 targets with values, first 2009-08-03, last 2026-10-23; average 500 targets/session. IC and return fail; alpha only passes best126 window. No retuning/sign flip. 4.2% daily turnover. No save/backtest because 2/4. WHO checked matches project.json: Xiafei Zeng.

Interpretation. Positive raw-return evidence does not translate into positive incremental alpha. Do not describe this as demonstrated alpha.

## Appendix B — Stock factors and stock-selection implementations #81: momoffseason_2_5y_spy_monthly_deciles

Meaning / matched source labels. MomOffSeason — Off season long-term reversal. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [MomOffSeason]. Average return in other months over the preceding 2-5 years.

Ranking evidence. Tier C; latest ledger row 51; all recorded rows for this name: 51. Run date: 2026-10-26. Author: Xiafei Zeng. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | historical SPY constituents listed on NYSE/AMEX |
| Reference / project | Quantconnect catalog-151.md entry39 MomOffSeason; Heston and Sadka (2008) Table2 Years2-5 Nonannual; OpenSourceAP MomOffSeason.py, SignalDoc.csv,01_PortfolioFunction.R |
| Data and construction inputs | SPY historical ETF membership; adjusted daily close calendar-month returns; PIT Morningstar security_reference.exchange_id |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | rule = None |
| Recorded sessions | 4333 |
| Full IC / return / alpha t | -0.064 / 0.234 / -0.063 |
| Best-six-month IC / return / alpha t | 2.797 / -3.155 / -2.901 |
| Largest correlation | -0.031 (market_m2_growth_1m) |
| Sharpe / target buy-and-hold Sharpe | 0.060 / 0.810 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Heston & Sadka (2008), Table 2, years2–5 nonannual; OpenSourceAP exact lags.; Formation month m predicts m+1: source calendar lags12..59 excluding (lag+1)%12==0.; Fixed SPY-universe adaptation, retaining source NYSE/AMEX listing restriction.; Exact common-calendar last session, not the stock's stale last observed bar.; Calendar index includes all months, so shifts are genuine calendar lags.; Official Morningstar mapping NYS=NYSE, ASE=AMEX; LEAN also recognizes NYSE.; Month-end cross-sectional [Abridged; full specification in companion CSV.]

Source test notes and limitations. Codex run 4. Catalog entry39. Source negative mean of calendar-month return lags12..59 excluding(lag+1)%12==0,44lags,mean of available observations. Source EW monthly deciles, exact q10/q90 thresholds; fixed source portfolio classifications -1/0/+1 in compute,rule=None,IC tests classifications. Historical NYSE/AMEX listing and daily SPY membership; subset adaptation,not CRSP full sample; unknown QC prices remainNaN rather than invented observed-missing0. 208formations;139131listing observations;531historical targets;average343/session;first2009-08-03;1477260valid cells;alpha/correlation4328sessions. 2/4: IC and alpha fail;return passes only best126window. Beforecost Sharpe0.06 vs0.81;turnover1.4%/session. Execution1,no retuning/signflip. No save/backtest. WHO Xiafei Zeng matches project.json.

Interpretation. Positive raw-return evidence does not translate into positive incremental alpha. Do not describe this as demonstrated alpha.

## Appendix B — Stock factors and stock-selection implementations #82: CompositeDebtIssuance

Meaning / matched source labels. CompositeDebtIssuance — Composite debt issuance. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [CompositeDebtIssuance]. Log of long-term debt (dltt) plus debt in current liabilties (dlc) minus log of the same variable 5 years ago.

Ranking evidence. Tier C; latest ledger row 187; all recorded rows for this name: 9, 182, 187. Run date: 2026-11-19. Author: Ruiming Li. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | all applicable historical SPY constituents; point-in-time membership |
| Reference / project | Lyandres, Sun and Zhang (2008); OpenSourceAP CompositeDebtIssuance.py and documented preprocessing; original Excel row13 |
| Data and construction inputs | QC historical SPY ETF membership; point-in-time Morningstar annual fields and FS/BS filing/period metadata; SPY calendar |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # Preset approved own-history expanding z-score; source orientation is in compute.
    # 126 finite daily own-target observations; no full-sample fit or cross-target statistic.
    average = values.expanding(min_periods=126).mean()
    deviation = values.expanding(min_periods=126).std(ddof=1)
    positions = ((values - average) / deviation.where(deviation > 0)).clip(-2.0, 2.0)
    return positions.where(values.notna()) |
| Recorded sessions | 4226 |
| Full IC / return / alpha t | -0.205 / 0.859 / -0.069 |
| Best-six-month IC / return / alpha t | 2.962 / 2.935 / -2.731 |
| Largest correlation | -0.344 (short_interest) |
| Sharpe / target buy-and-hold Sharpe | 0.210 / 0.810 |
| Recorded V3 screens passed | 1/4 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Lyandres, Sun & Zhang (2008), OpenSourceAP CompositeDebtIssuance.py.; Annual preprocessing uses a 6-month fiscal-period embargo and 12-month carry.; Source-negative orientation is fixed before testing; monthly availability lag60.; Membership is inclusion in the supplied listing; a missing weight is not an exit.; Each row describes the preceding session but is known only at its supplied stamp.; V3: keep original next-midnight membership availability stamps.; 79 calendar months cover source [Abridged; full specification in companion CSV.]

Source test notes and limitations. Run 3. V3 retest of historical Run 2; original factor definition, parameters and rule preserved. Membership timing, callable API, non-fill-forward history and documented snapshot availability corrected for V3. Original: /Users/liruiming/Documents/ChatGPT/4511/factor-finder/runs/run-2-compositedebtissuance-factor-cell.py Membership coverage correction: use actual constituent listings even where weight is missing, as documented in team ledger #89 (10,948 rows on 22 stamps). Known-at timestamps, original formula, targets, parameters and rule retained. Coverage diagnostics are printed for each compute window. Entirely empty factor timestamps are dropped by V3 and do not clear its prior held row. Corrects Run 3 attempt 1 membership coverage; prior result /Users/liruiming/Documents/ChatGPT/4511/factor-finder/runs/run-3-compositedebtissuance-result.json; prior ledger receipt: Added as row 181 of the ledger; complete 21-column readback verified. V3; look-ahead=passed (cutoff 2025-11-19). Prior record: {"ledger_number": "8", "local_result": "/Users/liruiming/Documents/ChatGPT/4511/factor-finder/runs/run-2-compositedebtissuance-result.json", "run": 2, "sheet": "Sheet1", "sheet_row": 9, "spreadsheet_id": "14d5DtGH_zGNoRmdJDzRYuLM-0WTnOoAJ91GGHK0H4kU", "template_version": "v2"}. ic passing-window stretches: none. return passing-window stretches: none. alpha passing-window stretches: none.

Interpretation. Positive raw-return evidence does not translate into positive incremental alpha. Do not describe this as demonstrated alpha.

## Appendix B — Stock factors and stock-selection implementations #83: within_industry_reversal_spy

Meaning. Short-horizon reversal within industry peer groups, separating stock-specific recent relative returns from common industry moves.

Ranking evidence. Tier C; latest ledger row 84; all recorded rows for this name: 84. Run date: 2026-11-09. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Hameed & Mian 2015, Industries and Stock Return Reversals, Journal of Financial and Quantitative Analysis 50(1-2) |
| Data and construction inputs | SPY's ETF constituents universe; daily adjusted closes of its members; Morningstar month-end snapshots (US Fundamental universe): asset_classification.morningstar_sector_code and price; SPY's exchange calendar for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | # The source's weights are the values, so the values are the positions
rule = None |
| Recorded sessions | 4343 |
| Full IC / return / alpha t | 0.485 / 0.184 / -0.116 |
| Best-six-month IC / return / alpha t | 2.778 / 2.716 / -3.084 |
| Largest correlation | 0.452 (mfi_21d) |
| Sharpe / target buy-and-hold Sharpe | 0.040 / 0.840 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Hameed and Mian (2015), "Industries and Stock Return Reversals", Journal of Financial and Quantitative Analysis 50(1-2): the; intra-industry reversal strategy. At the end of month t-1 each stock's weight is proportional to minus its industry-relative; return, -(R_j - R_ind), where R_j is the stock's return in month t-1 and R_ind the equal-weighted average return of the stocks in; its industry that month; the weights are scaled to one dollar long and one dollar short (equal-weighted strategy), [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-09, batch 7 (V3, project 38962264). Rule: the source's intra-industry strategy, which uses weights, not deciles (the kickoff said deciles; the source was followed): each stock's weight proportional to minus its month t-1 return relative to its industry's equal-weighted average, scaled to $1 long and $1 short, held month t; the value is N x weight and is the position (rule = None). Stocks below $5 left out (snapshot's raw price). Adaptations: Morningstar's sector code (11 sectors) stands in for the source's Fama-French 17 industries (the closest Morningstar level in size); SPY's constituents stand in for CRSP common stocks. Look-ahead check passed (window ending 2012-06-06). 207 months from 2009-08, 419-499 stocks a month; no month-end without constituents rows. 2/4: IC (0.485, best 2.778) and return (0.184, best 2.716) failed; alpha passed only through its best 6-month window (-3.084, 2023-03-28 to 2023-09-26; full -0.116); copy check passed (0.452 with mfi_21d over 2,973 sessions). Sub-period t 0.813, 0.848, -0.911. Source (1968-2010): 1.14% a month, t 7.76. Largest single-day contributions come from concentrated weights: AIG in 2009 (position -71.3 of about 450 on 2009-09-21, return +0.329), First Republic 2023-04-28 (return -0.695), APA 2020-05-04, in line with known events; raw bars not checked. Balance: long 50.7%, short 49.3%. Turnover 3.4% a session. Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Positive raw-return evidence does not translate into positive incremental alpha. Do not describe this as demonstrated alpha.

## Appendix B — Stock factors and stock-selection implementations #84: InvestPPEInv

Meaning / matched source labels. InvestPPEInv — change in ppe and inv/assets. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [InvestPPEInv]. One-year change in property, plants and equipment (ppegt) plus one year change in inventory (invt), scaled by one-year lagged assets (at).

Ranking evidence. Tier C; latest ledger row 190; all recorded rows for this name: 13, 190. Run date: 2026-11-19. Author: Ruiming Li. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | all applicable historical SPY constituents; point-in-time membership |
| Reference / project | Lyandres, Sun and Zhang (2008); OpenSourceAP InvestPPEInv.py and documented preprocessing; original Excel row22 |
| Data and construction inputs | QC historical SPY ETF membership; point-in-time Morningstar annual fields and FS/BS filing/period metadata; SPY calendar |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # Preset approved own-history expanding z-score; source orientation is in compute.
    # 126 finite daily own-target observations; no full-sample fit or cross-target statistic.
    average = values.expanding(min_periods=126).mean()
    deviation = values.expanding(min_periods=126).std(ddof=1)
    positions = ((values - average) / deviation.where(deviation > 0)).clip(-2.0, 2.0)
    return positions.where(values.notna()) |
| Recorded sessions | 4226 |
| Full IC / return / alpha t | -1.217 / 0.079 / -0.120 |
| Best-six-month IC / return / alpha t | 3.241 / 4.336 / -2.214 |
| Largest correlation | 1.0 (investment_ppe_inventory) |
| Sharpe / target buy-and-hold Sharpe | 0.020 / 0.830 |
| Recorded V3 screens passed | 2/4 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Lyandres, Sun and Zhang (2008), text p.2837, OpenSourceAP InvestPPEInv.py.; Annual preprocessing uses a 6-month fiscal-period embargo and 12-month carry.; Source-negative orientation is fixed before testing; monthly availability lag12.; Membership is inclusion in the supplied listing; a missing weight is not an exit.; Each row describes the preceding session but is known only at its supplied stamp.; V3: keep original next-midnight membership availability stamps.; 31 calendar months cover source [Abridged; full specification in companion CSV.]

Source test notes and limitations. Run 3. V3 retest of historical Run 2; original factor definition, parameters and rule preserved. Membership timing, callable API, non-fill-forward history and documented snapshot availability corrected for V3. Original: /Users/liruiming/Documents/ChatGPT/4511/factor-finder/runs/run-2-investppeinv-factor-cell.py Membership coverage correction: use actual constituent listings even where weight is missing, as documented in team ledger #89 (10,948 rows on 22 stamps). Known-at timestamps, original formula, targets, parameters and rule retained. Coverage diagnostics are printed for each compute window. Entirely empty factor timestamps are dropped by V3 and do not clear its prior held row. V3; look-ahead=passed (cutoff 2025-11-19). Prior record: {"ledger_number": "12", "local_result": "/Users/liruiming/Documents/ChatGPT/4511/factor-finder/runs/run-2-investppeinv-result.json", "run": 2, "sheet": "Sheet1", "sheet_row": 13, "spreadsheet_id": "14d5DtGH_zGNoRmdJDzRYuLM-0WTnOoAJ91GGHK0H4kU", "template_version": "v2"}. ic passing-window stretches: 2017-07-21 to 2018-01-26 (best t=3.24). return passing-window stretches: 2014-04-14 to 2014-10-15 (best t=-3.21); 2017-06-22 to 2018-02-02 (best t=4.34). alpha passing-window stretches: none.

Interpretation. Positive raw-return evidence does not translate into positive incremental alpha. Do not describe this as demonstrated alpha.

## Appendix B — Stock factors and stock-selection implementations #85: ShareIss1Y

Meaning / matched source labels. ShareIss1Y — Share issuance (1 year). The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [ShareIss1Y]. Growth in number of shares between t-18 and t-6. Number of shares is calculated as shrout/cfacshr to adjust for splits.

Ranking evidence. Tier C; latest ledger row 191; all recorded rows for this name: 14, 191. Run date: 2026-11-19. Author: Ruiming Li. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | all applicable historical SPY constituents; point-in-time membership |
| Reference / project | Pontiff and Woodgate (2008); OpenSourceAP ShareIss1Y.py and documented preprocessing; original Excel row24 |
| Data and construction inputs | QC historicalSPY membership; historical Morningstar splitrestated shareclasscount and splitfactor validation; SPY calendar |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # Preset own-target expanding z-score, source orientation already in compute.
    average = values.expanding(min_periods=126).mean()
    deviation = values.expanding(min_periods=126).std(ddof=1)
    positions = ((values - average) / deviation.where(deviation > 0)).clip(-2.0, 2.0)
    return positions.where(values.notna()) |
| Recorded sessions | 4226 |
| Full IC / return / alpha t | 0.258 / 1.873 / -0.177 |
| Best-six-month IC / return / alpha t | -2.783 / 3.371 / -2.591 |
| Largest correlation | 0.399 (faber_10_month_sma_sector_etfs) |
| Sharpe / target buy-and-hold Sharpe | 0.460 / 0.840 |
| Recorded V3 screens passed | 2/4 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Pontiff and Woodgate (2008), OpenSourceAP ShareIss1Y.py; source Sign=-1.; Source adjusted shares=shrout*cfacshr. Verified Morningstar class shares; are already split-restated: use them directly, with no second split factor.; Membership is inclusion in the supplied listing; a missing weight is not an exit.; Each row describes the preceding session but is known only at its supplied stamp.; V3: keep original next-midnight membership availability stamps.; Source calendar endpoints are t-6 and t-18, [Abridged; full specification in companion CSV.]

Source test notes and limitations. Run 3. V3 retest of historical Run 2; original factor definition, parameters and rule preserved. Membership timing, callable API, non-fill-forward history and documented snapshot availability corrected for V3. Original: /Users/liruiming/Documents/ChatGPT/4511/factor-finder/runs/run-2-shareiss1y-factor-cell.py Membership coverage correction: use actual constituent listings even where weight is missing, as documented in team ledger #89 (10,948 rows on 22 stamps). Known-at timestamps, original formula, targets, parameters and rule retained. Coverage diagnostics are printed for each compute window. Entirely empty factor timestamps are dropped by V3 and do not clear its prior held row. V3; look-ahead=passed (cutoff 2025-11-19). Prior record: {"ledger_number": "13", "local_result": "/Users/liruiming/Documents/ChatGPT/4511/factor-finder/runs/run-2-shareiss1y-result.json", "run": 2, "sheet": "Sheet1", "sheet_row": 14, "spreadsheet_id": "14d5DtGH_zGNoRmdJDzRYuLM-0WTnOoAJ91GGHK0H4kU", "template_version": "v2"}. ic passing-window stretches: none. return passing-window stretches: 2013-04-17 to 2013-10-22 (best t=3.37). alpha passing-window stretches: none.

Interpretation. Positive raw-return evidence does not translate into positive incremental alpha. Do not describe this as demonstrated alpha.

## Appendix B — Stock factors and stock-selection implementations #86: price_residual_momentum_ff3

Meaning / matched source labels. ResidualMomentum — Momentum based on FF3 residuals. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [ResidualMomentum]. Run a rolling regression over 36 months of excess return (retrf) on excess market return (mktrf), size and value factors (smb, hml) and compute idiosyncratic returns as the one-month lagged residual. ResidualMomentum is the rolling mean of the residual divided by the rolling standard deviation of the residual, both computed over the past 11 months.

Ranking evidence. Tier C; latest ledger row 150; all recorded rows for this name: 150. Run date: 2026-11-12. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Blitz, Huij & Martens 2011, OpenAP #16 ResidualMomentum |
| Data and construction inputs | QC US Equities daily bars of SPY's constituents (adjusted closes, raw closes); QC FamaFrench daily factors (marketexcessreturn, smb, hml, riskfreerate), compounded to months; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4346 |
| Full IC / return / alpha t | 0.452 / 0.752 / -0.209 |
| Best-six-month IC / return / alpha t | -3.595 / -3.154 / 2.799 |
| Largest correlation | 0.758 (mom_12m_off_season) |
| Sharpe / target buy-and-hold Sharpe | 0.180 / 0.850 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. ResidualMomentum, Blitz, Huij and Martens (2011), OpenAP #16: the mean over months t-11 to t-1 of the residual from a rolling; 36-month Fama-French three-factor regression of the monthly excess return, divided by its standard deviation over those months, as; OpenAP's ZZ1_ResidualMomentum6m_ResidualMomentum.py (each month's residual from the window ending that month). Monthly returns from; QC adjusted month-end closes; monthly mktrf, smb, hml and rf compounded from QC's FamaFrench daily factors [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-12, batch 10 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 1, start month 12, sign +1. Adaptations (code comments): monthly mktrf, smb, hml and rf compounded from QC's daily FamaFrench factors (OpenAP: Ken French's monthly file); 36-month windows over calendar months. Run: daily bars for 907 symbols, 5424 sessions, in 39 s. 208 formations with values, from 2009-08-01; constituents with a value per formation: median 487, min 474; total time 53 s. Look-ahead check passed with the template's Nov 12 check (window ending 2025-11-12, a year before the factor's last value), copied into 38962264 on Ringo's ask. 2/4: IC through its best 6-month window (-3.595); return through its best 6-month window (-3.154); alpha failed; copy check failed (0.758 with mom_12m_off_season). IC 0.452 (best -3.595), return 0.752 (best -3.154), alpha -0.209 (best 2.799). Windows: IC: 2010-08-20 to 2011-05-06, best t-stat -3.60 | Return series: 2010-07-28 to 2011-02-25, best t-stat -3.15 | Alpha: none. Sub-period return t -0.366, 0.212, 1.028. Balance: long 10.1%, short 9.9%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Positive raw-return evidence does not translate into positive incremental alpha. Do not describe this as demonstrated alpha.

## Appendix B — Stock factors and stock-selection implementations #87: fundamental_enterprise_multiple

Meaning / matched source labels. EntMult — Enterprise Multiple. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [EntMult]. Market value of equity + long-term debt (dltt) + debt in current liabilities (dlc) + deferred charges (dc) - cash and short-term investments (che) , divided by operating income (oibdp). Exclude if missing book equity or negative operating income.

Ranking evidence. Tier C; latest ledger row 96; all recorded rows for this name: 96. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Loughran & Wellman 2011, OpenAP #26 EntMult |
| Data and construction inputs | Morningstar annual (twelve_months): long_term_debt_and_capital_lease_obligation, current_debt_and_capital_lease_obligation, convertible_loans_total, cash_cash_equivalents_and_marketable_securities, ebitda, common_stock_equity, total_assets, net_income; Morningstar snapshot: market cap; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | 1.774 / 0.381 / -0.280 |
| Best-six-month IC / return / alpha t | 3.234 / -3.241 / -3.572 |
| Largest correlation | 0.733 (sales_to_price) |
| Sharpe / target buy-and-hold Sharpe | 0.090 / 0.870 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. EntMult, Loughran and Wellman (2011), OpenAP #26: (market value + dltt + dlc + dc - che) / oibdp, missing when ceq or oibdp is; negative, as OpenAP's EntMult.py. Morningstar (twelve_months): long_term_debt_and_capital_lease_obligation,; current_debt_and_capital_lease_obligation, convertible_loans_total, cash_cash_equivalents_and_marketable_securities, ebitda for; oibdp, common_stock_equity.; Common construction (batch 9): SPY's constituents from the ETF-constituents listing (stamps kept; [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign -1. Run: 17 June formations with values, from 2010-07-01, median 421 constituents with a value (min 359). Look-ahead check passed (window ending 2012-06-06). 3/4: IC, return and alpha rows through 6-month windows; copy check failed (0.733 with sales_to_price). IC 1.774 (best 3.234), return 0.381 (best -3.241), alpha -0.28 (best -3.572); copy check 0.733 (sales_to_price). Windows: IC 2016-05-10 to 2016-12-01 (3.23); return 2016-06-13 to 2016-12-08 (3.03) and 2019-09-16 to 2020-03-18 (-3.24); alpha 2019-12-10 to 2020-09-02 (-3.57). Sub-period return t -0.868, 0.229, 0.763. Balance: long 10.0%, short 9.8%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Positive raw-return evidence does not translate into positive incremental alpha. Do not describe this as demonstrated alpha.

## Appendix B — Stock factors and stock-selection implementations #88: fundamental_leverage_component_book_to_market

Meaning / matched source labels. BPEBM — Leverage component of BM. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [BPEBM]. BP - EBM, where BP = (ceq + tstkp - dvpa)/(shrout*abs(prc)), and EBM is defined above. Exclude if price less than 5.

Ranking evidence. Tier C; latest ledger row 111; all recorded rows for this name: 111. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Penman, Richardson & Tuna 2007, OpenAP #69 BPEBM |
| Data and construction inputs | Morningstar annual (twelve_months): common_stock_equity, cash_cash_equivalents_and_marketable_securities, long_term_debt_and_capital_lease_obligation, current_debt_and_capital_lease_obligation, convertible_loans_total, total_assets, net_income; Morningstar snapshot: market cap, raw price; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | -2.604 / 0.816 / -0.382 |
| Best-six-month IC / return / alpha t | -2.507 / -2.774 / 3.216 |
| Largest correlation | 0.476 (volatility_21d) |
| Sharpe / target buy-and-hold Sharpe | 0.200 / 0.860 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. BPEBM, Penman, Richardson and Tuna (2007), OpenAP #69: BP - EBM, with BP = (ceq + tstkp - dvpa) / market value and EBM = (ceq +; temp) / (market value + temp), temp = che - dltt - dlc - dc - dvpa + tstkp, as OpenAP's ZZ1_EBM_BPEBM.py. SignalDoc filter; abs(prc) > 5. Morningstar has neither tstkp nor dvpa,; which OpenAP zero-fills, so both are 0. Morningstar (twelve_months): common_stock_equity,; cash_cash_equivalents_and_marketable_securities, long_term_debt_and_capital_lease_obligation,; [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign -1. Run: 17 June formations with values, from 2010-07-01, median 484 constituents with a value (min 418); the copy check covered 2,973 sessions. Look-ahead check passed (window ending 2012-06-06). 2/4: alpha row through a 6-month window, copy check; full-period IC t -2.604 (opposite to the return) does not count. IC -2.604 (best -2.507), return 0.816 (best -2.774), alpha -0.382 (best 3.216); copy check 0.476 (volatility_21d). Windows: IC none; return none; alpha 2020-11-10 to 2021-05-26 (3.22). Sub-period return t 0.313, 0.619, 0.436. Balance: long 10.0%, short 9.8%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Positive raw-return evidence does not translate into positive incremental alpha. Do not describe this as demonstrated alpha.

## Appendix B — Stock factors and stock-selection implementations #89: price_beta_vix_change

Meaning / matched source labels. betaVIX — Systematic volatility. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [betaVIX]. Coefficient on daily change in the VIX of a 1-month rolling window regression of daily stock excess returns on market return and the daily change in the CBOE S&P 100 volatility index (downloaded from FRED). Require at least 15 non-missing observations.

Ranking evidence. Tier C; latest ledger row 159; all recorded rows for this name: 159. Run date: 2026-11-12. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Ang et al. 2006, OpenAP #76 betaVIX |
| Data and construction inputs | QC US Equities daily bars of SPY's constituents (adjusted closes); QC FamaFrench daily factors (marketexcessreturn, smb, hml, riskfreerate); QC VIX index daily closes (from 2003-07); SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4346 |
| Full IC / return / alpha t | -0.957 / 0.586 / -0.386 |
| Best-six-month IC / return / alpha t | -3.250 / 3.017 / -3.956 |
| Largest correlation | -0.422 (vix) |
| Sharpe / target buy-and-hold Sharpe | 0.140 / 0.870 |
| Recorded V3 screens passed | 4 |
| Backtest link | https://www.quantconnect.cloud/backtest/58d50ae65d3d374912285cfac7552a7e/?theme=chrome |

Recorded compute annotations. betaVIX, Ang et al. (2006), OpenAP #76: the coefficient on the daily change in VIX in a rolling regression of the daily excess; return on mktrf and dVIX over the stock's last 20 days (at least 15), the month's last value, as OpenAP's ZZ2_betaVIX.py. VIX daily; closes from QC's index data (from 2003-07), dVIX their change over the previous VIX session; QC adjusted daily closes from 2009-02; and QC's FamaFrench daily factors.; Common construction (batch 10, daily signals): SPY's constituents from [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-12, batch 10 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 1, start month 6, sign -1. Run: daily bars for 907 symbols, 4482 sessions, in 35 s. 154001 stock-months; VIX closes 2009-01-20 to 2026-11-09. 208 formations with values, from 2009-08-01; constituents with a value per formation: median 502, min 495; total time 44 s. Look-ahead check passed with the template's Nov 12 check (window ending 2025-11-12, a year before the factor's last value), copied into 38962264 on Ringo's ask. 4/4: IC through its best 6-month window (-3.25); return through its best 6-month window (3.017); alpha through its best 6-month window (-3.956); copy check [Middle narrative abridged; full source notes in CSV.] ostics (cell 6, not retests): plain daily t 0.586, -0.554 without the top 0.1% of days (5 days); positive in 9 of 18 calendar years; long leg t 2.779, short leg t -2.788; t without Paramount (VIAC) rows -0.398 (1408 rows); largest annual contribution by target +0.0052 (VIAC), smallest -0.0003 (FFIV). Sharpe ratios before costs. All four rows passed: saved and backtested on Ringo's ask (Nov 12), from a rerun on Nov 12; the rerun printed the same tests table as this row. Saved as 20261112-220340 (traded as is). Backtest 58d50ae65d3d374912285cfac7552a7e in project 38962264, save 20261112-220340 (named in its first log line): Sharpe ratio after costs 0.295 vs buy-and-hold of the targets 0.841 over the same 4284 sessions (reported only: V3 no longer requires beating buy-and-hold). LEAN statistics: net profit 12.142%, drawdown 4.8%, 71124 trades. Public link in column W once it is made public.

Interpretation. Positive raw-return evidence does not translate into positive incremental alpha. Do not describe this as demonstrated alpha.

## Appendix B — Stock factors and stock-selection implementations #90: fundamental_rd_ability

Meaning / matched source labels. RDAbility — R&D ability. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [RDAbility]. Regress log of sales growth (sale over sale in previous year) on log of (1+ xrd/sale) in 5 bivariate regressions with (1+xrd/sale) lagged by $1, \ldots, 5$ years. Run regressions over previous 8 years and require at least 6 non-missing observations. Also require at least half of past research and development observations to be non-zero. RDAbility is the mean of the coefficients on the five lags of log(1+xrd/sale). Set to missing if firm is not in the highest tercile of xrd/sale in a year or if reseach and development expenses are non-positive.

Ranking evidence. Tier C; latest ledger row 172; all recorded rows for this name: 172. Run date: 2026-11-12. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Cohen, Diether & Malloy 2013, OpenAP #113 RDAbility |
| Data and construction inputs | Morningstar annual (twelve_months): research_and_development, total_revenue, total_assets, net_income, period_ending_date; Morningstar snapshot: raw price; month-end snapshots from 1998-06 through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4346 |
| Full IC / return / alpha t | 0.775 / 1.189 / -0.402 |
| Best-six-month IC / return / alpha t | 2.863 / 2.665 / 2.876 |
| Largest correlation | 0.270 (faber_10_month_sma_sector_etfs) |
| Sharpe / target buy-and-hold Sharpe | 0.290 / 1.060 |
| Recorded V3 screens passed | 1 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. RDAbility, Cohen, Diether and Malloy (2013), OpenAP #113: the mean over lags n = 1..5 of the slope from regressing log(sale /; previous sale) on log(1 + xrd/sale) lagged n fiscal years, over the last 8 fiscal years (at least 6 pairs; missing when fewer than; half of the lagged R&D values are positive), kept for the top tercile of xrd/sale (xrd > 0) among the firms whose fiscal year; becomes available that month, as OpenAP's RDAbility.py, then used for 12 months. Fiscal years from Morningstar [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-12, batch 10 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 1, start month 6, sign +1. Adaptations (code comments): fiscal years from Morningstar snapshots from 1998-06 (OpenAP: Compustat from 1950); R&D terciles over each month's constituents. Thin: median 48 constituents with a value per formation (min 2; ADSK's daily contributions in Aug-Sep 2009 equal its full return), and 125 sessions with no short. Run: 341 month-end snapshots, 231194 rows, in 42 s. 18545 fiscal years. 4256 fiscal years with an ability estimate, 892 in the top R&D tercile. 208 formations with values, from 2009-08-01; constituents with a value per formation: median 48, min 2; total time 43 s. Look-ahead check passed with the template's Nov 12 check (window ending 2025-11-12, a year before the factor's last value), copied into 38962264 on Ringo's ask. 1/4: IC failed; return failed; alpha failed; copy check passed (0.270 with faber_10_month_sma_sector_etfs). IC 0.775 (best 2.863), return 1.189 (best 2.665), alpha -0.402 (best 2.876). Windows: IC: none | Return series: none | Alpha: none. Sub-period return t 0.789, 0.341, 0.916. Balance: long 11.4%, short 8.6%; sessions with no long 0, with no short 125. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Positive raw-return evidence does not translate into positive incremental alpha. Do not describe this as demonstrated alpha.

## Appendix B — Stock factors and stock-selection implementations #91: fundamental_cash_to_assets_quarterly

Meaning / matched source labels. Cash — Cash to assets. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [Cash]. Ratio of quarterly cash and short-term investments (cheq) and total assets (atq).

Ranking evidence. Tier C; latest ledger row 57; all recorded rows for this name: 35, 57. Run date: 2026-11-05. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Palazzo 2012, OpenAP #127 Cash |
| Data and construction inputs | SPY ETF-constituents universe history; Morningstar Fundamental month-end universe snapshots (latest daily snapshot at or before each formation): financial_statements.period_ending_date, balance_sheet.cash_cash_equivalents_and_marketable_securities and balance_sheet.total_assets (three_months, with balance_sheet.period_ending_date); SPY daily bars for the session calendar |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4341 |
| Full IC / return / alpha t | -0.339 / 0.294 / -0.463 |
| Best-six-month IC / return / alpha t | 2.529 / 3.001 / -2.778 |
| Largest correlation | -0.527 (sales_to_price) |
| Sharpe / target buy-and-hold Sharpe | 0.070 / 0.850 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Cash, Palazzo (2012), OpenAP #127: quarterly cash and short-term investments over total assets, cheq / atq, for atq > 0,; as OpenAP's Cash.py builds it: each quarter is used from the month it is announced (rdq) for three months, the newest; announcement winning. CORRECTION of Sheet1 #34: OpenAP's DL_CompustatQuarterly.py sets a missing cheq to 0 before Cash.py; runs, so a quarter without cash counts as 0 here too (#34 left those firms out). Point in time: the quarters come from; Morningstar [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-05. CORRECTION of #34 (code mistake, Ringo's yes Nov 5): missing Morningstar cash and short-term investments now counts as 0, as OpenAP's DL_CompustatQuarterly.py does before Cash.py (9.3% of 55,357 quarters); everything else as #34, in V3 form (project 38962264: universe stamps kept, fill_forward=False, requests end at research.end). Look-ahead check passed (window ending 2012-06-03). Rule: the list's decile rule; OpenAP sign +1; formed monthly (SignalDoc period 1). Held 456 targets a session; balance long 10.1%, short 10.6%, no session without a leg. 2/4: the return row passed only through its best 6-month window (3.001, 2019-09-18 to 2020-03-18), its full-period t 0.294; IC (-0.339, best 2.529) and alpha (-0.463, best -2.778) failed; copy check passed (-0.527 with sales_to_price). Sharpe ratios before costs. Turnover 0.6% a session. Not 4/4, so no backtest.

Interpretation. Positive raw-return evidence does not translate into positive incremental alpha. Do not describe this as demonstrated alpha.

## Appendix B — Stock factors and stock-selection implementations #92: technical_bid_ask_spread_cs

Meaning / matched source labels. BidAskSpread — Bid-ask spread. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [BidAskSpread]. Effective bid ask spread based on Corwin-Schulz scaled by stock price.

Ranking evidence. Tier C; latest ledger row 28; all recorded rows for this name: 24, 28. Run date: 2026-10-23. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Amihud & Mendelson 1986 (Corwin & Schultz 2012 estimator), OpenAP #145 BidAskSpread |
| Data and construction inputs | SPY ETF-constituents universe history; adjusted daily highs, lows, closes and volumes (qb.history, daily) |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4332 |
| Full IC / return / alpha t | 0.062 / 1.461 / -0.491 |
| Best-six-month IC / return / alpha t | 3.107 / 3.308 / 3.553 |
| Largest correlation | 0.009 (technical_mom_season_short) |
| Sharpe / target buy-and-hold Sharpe | 0.350 / 0.860 |
| Recorded V3 screens passed | 4 |
| Backtest link | https://www.quantconnect.cloud/backtest/6f93821f97c3cabd6eba9876e7849542/?theme=chrome |

Recorded compute annotations. BidAskSpread, Amihud and Mendelson (1986), OpenAP #145, measured as OpenAP does with the Corwin and Schultz (2012); high-low estimator, following OpenAP's corwin_schultz_edit.sas (an edit of Corwin's code) step by step. Each stock's; sessions with a bar are taken in order. A range with high = low, a non-positive price or zero volume is replaced from; the last good range and the close; a range with high/low above 8 is dropped; the range is shifted when the prior; close lies outside it; the 2-day [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-10-23. Retest of #23 with the decile rule, at Ringo's request (deciles for every entry, replacing OpenAP's cut of sevenths): long the top tenth, short the bottom tenth; compute unchanged from #23. Results from 2009-08. 4/4 but exploratory: the first three rows passed only through best 6-month windows (IC 3.107, return 3.308, alpha 3.553); full-period t-stats 0.062, 1.461, -0.491. Pass gate re-read (same code as #23): no look-ahead, NY stamps, session's own members, own-values rule, only research.spy/start/end, no filtering beyond the source. Sharpe ratios before costs. Turnover 3.2% a session. Backtest 6f93821f97c3cabd6eba9876e7849542 in project 38344225, save 20261023-234120 (named in its first log line): Sharpe ratio after costs 0.354 vs buy-and-hold of the targets 0.827 over the same 4269 sessions, so the fifth test FAILS. LEAN statistics: net profit 14.105%, drawdown 3.9%, 83029 trades. Public link in column W (made public Oct 29).

Interpretation. Positive raw-return evidence does not translate into positive incremental alpha. Do not describe this as demonstrated alpha.

## Appendix B — Stock factors and stock-selection implementations #93: fundamental_return_on_assets_quarterly

Meaning / matched source labels. roaq — Return on assets (qtrly). The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [roaq]. Quarterly net income (ibq) divided by lagged total assets (atq).

Ranking evidence. Tier C; latest ledger row 92; all recorded rows for this name: 92. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Balakrishnan, Bartov & Faurel 2010, OpenAP #27 roaq |
| Data and construction inputs | Morningstar quarterly (three_months): net_income, net_income_discontinuous_operations, total_assets; Morningstar snapshot: raw price; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4344 |
| Full IC / return / alpha t | -0.449 / 0.027 / -0.494 |
| Best-six-month IC / return / alpha t | 3.044 / 3.547 / 2.482 |
| Largest correlation | 0.649 (operating_profitability_rd_adjusted) |
| Sharpe / target buy-and-hold Sharpe | 0.010 / 0.850 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. roaq, Balakrishnan, Bartov and Faurel (2010), OpenAP #27: quarterly income before extraordinary items over total assets three; months earlier on the monthly panel, ibq / l3.atq, as OpenAP's roaq.py. Morningstar (three_months): ibq is net_income less; net_income_discontinuous_operations (0 when missing), atq is total_assets. SignalDoc filter abs(prc) > 1.; Common construction (batch 9): SPY's constituents from the ETF-constituents listing (stamps kept; members from the listing, as; some rows [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 1, start month 12, sign +1. Run: 257 snapshots, 56630 quarters; 208 formations from 2009-08-01, median 481 constituents with a value (min 324). Look-ahead check passed (window ending 2012-06-06). 3/4: IC and return only through best 6-month windows; alpha failed. IC -0.449 (best 3.044), return 0.027 (best 3.547), alpha -0.494 (best 2.482); copy check 0.649 (operating_profitability_rd_adjusted). Windows: IC 2021-03-09 to 2021-09-03 (3.04); return 2011-02-08 to 2011-08-23 (3.19), 2014-07-14 to 2015-01-30 (3.55), 2019-09-17 to 2020-03-18 (3.19); alpha none. Sub-period return t -0.209, 0.442, -0.392. Balance: long 10.1%, short 9.9%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Positive raw-return evidence does not translate into positive incremental alpha. Do not describe this as demonstrated alpha.

## Appendix B — Stock factors and stock-selection implementations #94: fundamental_intangible_return_cfp

Meaning / matched source labels. IntanBM — Intangible return using BM; IntanCFP — Intangible return using CFtoP; IntanEP — Intangible return using EP; IntanSP — Intangible return using Sale2P; Price — Price. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [IntanBM]. In each month, run a cross-sectional regression of a firm's five-year stock return on 5 year lagged log BM (book equity (ceq)/market value of equity) and a constructed regressor that is the change in log BM from 5 years ago to today plus the five-year stock return. The residual from that regression is IntanBM.

Original source definition [IntanCFP]. In each month, run a cross-sectional regression of a firm's five-year stock return on the 5 year lagged log CFP, where CFP = (income before extraordinary items (ib) plus depreciation (dp))/market value of equity, and a constructed regressor that is the change in log CFP from 5 years ago to today plus the five-year stock return. The residual from that regression is IntanCFP.

Original source definition [IntanEP]. In each month, run a cross-sectional regression of a firm's five-year stock return on the 5 year lagged log EP, where EP = income before extraordinary items (ib)/market value of equity, and a constructed regressor that is the change in log EP from 5 years ago to today plus the five-year stock return. The residual from that regression is IntanEP.

Original source definition [IntanSP]. In each month, run a cross-sectional regression of a firm's five-year stock return on 5 year lagged log SP (sales (sale)/market value of equity) and a constructed regressor that is the change in log SP from 5 years ago to today plus the five-year stock return. The residual from that regression is IntanSP.

Original source definition [Price]. Log of absolute value of price (prc).

Ranking evidence. Tier C; latest ledger row 54; all recorded rows for this name: 53, 54. Run date: 2026-10-28. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Daniel & Titman 2006, OpenAP #49 IntanCFP |
| Data and construction inputs | SPY ETF-constituents universe; Morningstar Fundamental month-end snapshots: income_statement.net_income and net_income_discontinuous_operations, cash_flow_statement.depreciation_and_amortization (twelve_months), period_ending_date, market_cap, price; adjusted daily closes of the constituents from 2003-12; SPY daily bars for the formation dates |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4335 |
| Full IC / return / alpha t | 2.232 / 0.373 / -0.537 |
| Best-six-month IC / return / alpha t | 4.085 / 3.577 / -4.629 |
| Largest correlation | -0.026 (market_m2_growth_1m) |
| Sharpe / target buy-and-hold Sharpe | 0.090 / 0.870 |
| Recorded V3 screens passed | 4 |
| Backtest link | https://www.quantconnect.cloud/backtest/d94bc82359ac6b289390ff10b9a2c7d9/?theme=chrome |

Recorded compute annotations. IntanCFP, Daniel and Titman (2006), OpenAP #49: the intangible return using cash flow to price. Each month, regress the; stocks' 60-month return on their log cash-flow-to-price 60 months earlier and on the 60-month change in log; cash-flow-to-price plus the 60-month return; the residual is IntanCFP, as OpenAP's; ZZ1_IntanBM_IntanSP_IntanCFP_IntanEP.py builds it. Log cash-flow-to-price is log((ib + dp) / mve), missing where the; ratio isn't positive, and both 60-month-old values must exist. [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-10-28. Correction of #52: the same factor with ib = Morningstar net_income less net_income_discontinuous_operations (missing counts as 0; discontinued operations not 0 in 37.0% of 15,765 fiscal years), because net_income_from_continuing_operation_net_minority_interest, used in #52, equals net_income even when discontinued operations aren't 0, and Morningstar's net_income_extraordinary doesn't hold extraordinary items (above $1m for 48.2% of constituents' latest fiscal years on the 2015-07-01 snapshot). Everything else as #52. Rule: the list's decile rule (long the top tenth, short the bottom tenth of the signed percentile rank among the session's SPY constituents); OpenAP sign -1. Monthly cross-sectional OLS (with intercept) of the 60-month return on lagged log CFP and [Middle narrative abridged; full source notes in CSV.] age 10.1% of valued constituents long and 9.9% short, both sides on every session. Pass gate re-read: no look-ahead (snapshots stamped at or before each formation, closes through the formation session, per-month trimming), NY stamps, session's own members, own-values rule, only research.spy/start/end, no filtering beyond the source. Sharpe ratios before costs (0.09 vs 0.87: behind buy-and-hold, so the backtest is expected to fail; see claude/test-checks.md section 3). Turnover 0.9% a session. Saved as 20261028-152106 (positions traded as they are). Backtest d94bc82359ac6b289390ff10b9a2c7d9 in project 38344225, save 20261028-152106 (named in its first log line): Sharpe ratio after costs 0.075 vs buy-and-hold of the targets 0.837 over the same 4273 sessions, so the fifth test FAILS. LEAN statistics: net profit 1.076%, drawdown 5%, 40561 trades. Public link in column W (made public Oct 29).

Interpretation. Positive raw-return evidence does not translate into positive incremental alpha. Do not describe this as demonstrated alpha.

## Appendix B — Stock factors and stock-selection implementations #95: fundamental_debt_issuance

Meaning / matched source labels. DebtIssuance — Debt Issuance. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [DebtIssuance]. Equal to 1 if debt issuance (dltis) greater 0 and 0 otherwise. Exclude if share code > 11 or missing book-to-market.

Ranking evidence. Tier C; latest ledger row 94; all recorded rows for this name: 94. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Spiess & Affleck-Graves 1999, OpenAP #126 DebtIssuance |
| Data and construction inputs | Morningstar annual (twelve_months): long_term_debt_issuance, common_stock_equity, total_assets, net_income; Morningstar snapshot: market cap; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | # Discrete signal: OpenAP's sort is long the largest category and short the smallest, equally weighted legs; the positions are
# set in compute, so the values are the positions
rule = None |
| Recorded sessions | 4344 |
| Full IC / return / alpha t | 0.330 / 0.429 / -0.764 |
| Best-six-month IC / return / alpha t | -2.364 / 2.475 / -2.824 |
| Largest correlation | 0.463 (gross_profits_to_assets) |
| Sharpe / target buy-and-hold Sharpe | 0.100 / 0.840 |
| Recorded V3 screens passed | 1 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. DebtIssuance, Spiess and Affleck-Graves (1999), OpenAP #126: 1 when long-term debt issuance (dltis) is positive, else 0, missing; when log(ceq / market value) is missing, as OpenAP's DebtIssuance.py (its CRSP share-code filter, shrcd > 11 out, has no; Morningstar counterpart and is not applied). Morningstar: long_term_debt_issuance, common_stock_equity (twelve_months).; Discrete with sign -1: long the 0s (no issuance), short the 1s.; Common construction (batch 9): SPY's constituents from the [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: OpenAP's discrete sort (long the largest category, short the smallest, equal-weighted legs; positions set in compute, rule = None). Formation: SignalDoc portfolio period 1, start month 6, sign -1. Discrete (1/0) signal; OpenAP's CRSP share-code filter (shrcd > 11 out) has no Morningstar counterpart and is not applied. Run: 208 formations from 2009-08-01, median 465 constituents with a value. Look-ahead check passed (window ending 2012-06-06). 1/4: none of the first three rows. IC 0.33 (best -2.364), return 0.429 (best 2.475), alpha -0.764 (best -2.824); copy check 0.463 (gross_profits_to_assets). Windows: none. Sub-period return t 0.449, 1.152, -0.782. Balance: long (no issuance) 26.3%, short 73.7%, equal-weighted legs. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Positive raw-return evidence does not translate into positive incremental alpha. Do not describe this as demonstrated alpha.

## Appendix B — Stock factors and stock-selection implementations #96: price_firm_age_momentum

Meaning / matched source labels. FirmAgeMom — Firm Age - Momentum. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [FirmAgeMom]. 6 month return, restricted to the bottom quintile of the cross-sectional firm age distribution. Exclude if price less than 5 or firm younger than 12 months.

Ranking evidence. Tier C; latest ledger row 140; all recorded rows for this name: 140. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Zhang 2006, OpenAP #20 FirmAgeMom |
| Data and construction inputs | QC US Equities daily bars (adjusted closes and raw closes and volumes) for SPY's constituents from one month before 2009-01; first trade dates from QC's security identifiers; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4344 |
| Full IC / return / alpha t | -1.160 / 0.189 / -0.952 |
| Best-six-month IC / return / alpha t | -3.202 / 2.645 / -3.146 |
| Largest correlation | 0.664 (mom_12m_off_season) |
| Sharpe / target buy-and-hold Sharpe | 0.050 / 0.750 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. FirmAgeMom, Zhang (2006), OpenAP #20: Mom6m (returns t-5 to t-1) for the youngest quintile of firm age, excluding prices below 5; and firms younger than 12 months, as OpenAP's FirmAgeMom.py: a listed month's missing return counts as 0, and the price and age; filters drop rows before the calendar lags, so each of the five lagged months must pass them too; age quintiles among that month's; SPY constituents passing the filters. Firm age is months since the first trade date in QC's security [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 1, start month 6, sign +1. Run: 208 monthly formations with values, from 2009-08-01, median 99 constituents with a value (min 93); the copy check covered 2,973 sessions. The age sort is not OpenAP's before 2013: QC's firm age stops at 1998, so most constituents tie at the oldest age, and the tie (rank method min) puts them in the youngest quintile; median targets with a value 473 to 489 a year in 2009-2012 (2012-06-01: 487 targets, 392 with a security-identifier date of 1998-01-02 or earlier), 96 to 100 from 2013 (none dated 1998 or earlier). Look-ahead check passed (window ending 2012-06-06). 3/4: IC row through a 6-month window (2010 to 2011, inside the years with the faulty age sort) and alpha row through a window (both negative), and the copy check (0.664 with mom_12m_off_season); return row failed (full 0.189, best window 2.645). IC -1.16 (best -3.202), return 0.189 (best 2.645), alpha -0.952 (best -3.146); copy check 0.664 (mom_12m_off_season). Windows: IC 2010-01-19 to 2011-05-04 (-3.20); return none; alpha 2025-12-09 to 2026-07-31 (-3.15). Sub-period return t 0.142, 0.409, -0.174. Balance: long 10.2%, short 9.4%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Positive raw-return evidence does not translate into positive incremental alpha. Do not describe this as demonstrated alpha.

## Appendix B — Stock factors and stock-selection implementations #97: price_beta_tail_risk

Meaning / matched source labels. BetaTailRisk — Tail risk beta. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [BetaTailRisk]. Each month, compute the 5th percentile over daily returns over all firms. For all daily return observations with return below that 5th percentile, compute the average of (log(ret/5th percentile of cross-sectional return distribution). Call that average tailEX. BetaTailRisk is the coefficient of a 120-month rolling regression of a firm's stock return on tailEX. Exclude if price less than 5 or share code greater than 11.

Ranking evidence. Tier C; latest ledger row 174; all recorded rows for this name: 174. Run date: 2026-11-12. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Kelly & Jiang 2014, OpenAP #121 BetaTailRisk |
| Data and construction inputs | QC US Equities daily bars of SPY's constituents (adjusted closes, raw closes); SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 2730 |
| Full IC / return / alpha t | 0.374 / 0.973 / -0.966 |
| Best-six-month IC / return / alpha t | -3.689 / 3.166 / 3.152 |
| Largest correlation | 0.718 (volatility_21d) |
| Sharpe / target buy-and-hold Sharpe | 0.300 / 0.810 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. BetaTailRisk, Kelly and Jiang (2014), OpenAP #121: the slope of a rolling 120-month regression (at least 72) of the monthly return on; the tail risk factor tailex, as OpenAP's BetaTailRisk.py. tailex from daily returns pooled over each month's SPY constituents (OpenAP:; all CRSP stocks), so it starts with the listing in 2009 and the first betas come 72 months later. Monthly returns from QC adjusted; month-end closes. SignalDoc filter abs(prc) > 5 on QC raw month-end closes; shrcd <= 11 holds [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-12, batch 10 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 12, sign +1. Adaptations (code comments): tailex from daily returns pooled over each month's constituents (OpenAP: all CRSP stocks), so it starts with the listing in 2009-08 and the first betas come 72 months later (first formation 2016-01; 2730 sessions). The comment's OpenAP number was corrected (#33 to #121) after the run; code otherwise as run. Run: daily bars for 907 symbols, 4418 sessions, in 39 s. tailex for 207 months, from 2009-08. 11 formations with values, from 2016-01-01; constituents with a value per formation: median 478, min 465; total time 53 s. Look-ahead check passed with the template's Nov 12 check (window ending 2025-11-12, a year before the factor's last value), copied into 38962264 on Ringo's ask. 3/4: IC through its best 6-month window (-3.689); return through its best 6-month window (3.166); alpha through its best 6-month window (3.152); copy check failed (0.718 with volatility_21d). IC 0.374 (best -3.689), return 0.973 (best 3.166), alpha -0.966 (best 3.152). Windows: IC: 2016-11-02 to 2017-06-08, best t-stat -3.69; 2021-11-22 to 2022-07-06, best t-stat 3.64; 2022-07-22 to 2023-03-15, best t-stat 3.45 | Return series: 2020-08-21 to 2021-02-24, best t-stat 3.17 | Alpha: 2020-10-27 to 2021-04-28, best t-stat 3.15; 2024-09-27 to 2025-04-01, best t-stat -3.10; 2026-02-10 to 2026-08-12, best t-stat -3.08. Sub-period return t -0.173, 1.159, 0.535. Balance: long 10.0%, short 9.9%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Positive raw-return evidence does not translate into positive incremental alpha. Do not describe this as demonstrated alpha.

## Appendix B — Stock factors and stock-selection implementations #98: price_industry_momentum

Meaning / matched source labels. IndMom — Industry Momentum. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [IndMom]. Weighted average of firm-level 6 month buy-and-hold return. Average is taken over two digit industries each month and weights are based on market value of equity.

Ranking evidence. Tier C; latest ledger row 139; all recorded rows for this name: 139. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Grinblatt & Moskowitz 1999, OpenAP #53 IndMom |
| Data and construction inputs | QC US Equities daily bars (adjusted closes) for SPY's constituents from one month before 2009-01; Morningstar snapshot: SIC code, market cap (month-end, from 2009-06); SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4238 |
| Full IC / return / alpha t | -0.022 / 0.569 / -1.181 |
| Best-six-month IC / return / alpha t | 2.629 / -2.809 / -3.281 |
| Largest correlation | 0.541 (mom_12m_off_season) |
| Sharpe / target buy-and-hold Sharpe | 0.140 / 0.820 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. IndMom, Grinblatt and Moskowitz (1999), OpenAP #53: the market-value-weighted mean Mom6m (returns t-5 to t-1) of the stock's; two-digit SIC industry that month, as OpenAP's IndMom.py; industries formed from that month's SPY constituents (OpenAP: all CRSP; stocks), weights by Morningstar market cap, SIC from Morningstar (OpenAP: CRSP's). QC adjusted daily closes from 2008-12.; Common construction (batch 9, price signals): SPY's constituents from the ETF-constituents listing (members from the [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 6, start month 6, sign +1. Run: 34 semiannual formations with values (months 6 and 12), from 2010-01-01, median 502 constituents with a value (min 496); the copy check covered 2,973 sessions. Look-ahead check passed (window ending 2012-06-06). 2/4: alpha row through 6-month windows (both negative) and the copy check (0.541 with mom_12m_off_season); IC and return rows failed (full -0.022 and 0.569, best windows 2.629 and -2.809). IC -0.022 (best 2.629), return 0.569 (best -2.809), alpha -1.181 (best -3.281); copy check 0.541 (mom_12m_off_season). Windows: IC none; return none; alpha 2021-10-04 to 2022-04-18 (-3.23) and 2023-03-08 to 2023-10-30 (-3.28). Sub-period return t -0.066, -0.316, 0.803. Balance: long 9.8%, short 9.9%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Positive raw-return evidence does not translate into positive incremental alpha. Do not describe this as demonstrated alpha.

## Appendix B — Stock factors and stock-selection implementations #99: MomSeasonShort

Meaning / matched source labels. MomSeasonShort — Return seasonality last year. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [MomSeasonShort]. Average return in the same monthin the previous year.

Ranking evidence. Tier C; latest ledger row 204; all recorded rows for this name: 204. Run date: 2026-12-01. Author: Barbara Bai. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | Historical GP/coverage universe |
| Reference / project | https://github.com/OpenSourceAP/CrossSection |
| Data and construction inputs | QC adjusted returns; VolumeTrend uses raw share volume |
| Requested period / constructor arguments | 2023–2025; source sign and holding schedule fixed |
| Signal-to-position rule | Source quantile long-short V3 adaptation |
| Recorded sessions | 752 |
| Full IC / return / alpha t | -0.262 / 0.530 / -1.267 |
| Best-six-month IC / return / alpha t | -1.819 / 1.765 / -2.595 |
| Largest correlation | 0.517 |
| Sharpe / target buy-and-hold Sharpe | 0.307 / Not recorded |
| Recorded V3 screens passed | 1/4 |
| Backtest link | https://www.quantconnect.com/project/40272767/d30c01fc8a154c67414dce3547848fdb |

Source test notes and limitations. Research completed. Native transaction backtest queued; not a completed CAGR. Annualized arithmetic daily mean 2.100% before costs. Temporal truncation PASS. Historical GP/coverage universe; QC adjusted returns; no exact CRSP replication. IntMom uses EW instead of source VW. Exchange filters unavailable. VolumeTrend uses causal cross-sectional trimming. Official factor_research.py unchanged; main.py adds positions-key parameter. Negative best-window alpha is not positive alpha.

Interpretation. Positive raw-return evidence does not translate into positive incremental alpha. Do not describe this as demonstrated alpha.

## Appendix B — Stock factors and stock-selection implementations #100: price_beta_equal_weighted_market_60m

Meaning / matched source labels. Beta — CAPM beta. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [Beta]. Coefficient of a 60-month rolling window regression of monthly stock returns minus the riskfree rate on market return minus the risk free rate (ewretd - rf). Exclude if estimate based on less than 20 months of returns.

Ranking evidence. Tier C; latest ledger row 173; all recorded rows for this name: 173. Run date: 2026-11-12. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Fama & MacBeth 1973, OpenAP #114 Beta |
| Data and construction inputs | QC US Equities daily bars of SPY's constituents (adjusted closes from 2004-04); RSP daily bars (stand-in for CRSP's equal-weighted market); QC FamaFrench daily factors (marketexcessreturn, smb, hml, riskfreerate), compounded to months; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4346 |
| Full IC / return / alpha t | -0.178 / 0.905 / -1.403 |
| Best-six-month IC / return / alpha t | 4.140 / -2.830 / -3.323 |
| Largest correlation | 0.813 (volatility_21d) |
| Sharpe / target buy-and-hold Sharpe | 0.220 / 0.870 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Beta, Fama and MacBeth (1973), OpenAP #114: the slope of the monthly excess return on the excess equal-weighted market return over; the last 60 months (at least 20), as OpenAP's Beta.py. CRSP's equal-weighted market (ewretd) is not in QC: the S&P 500 Equal Weight; ETF (RSP, from 2003) stands in. Monthly returns from QC adjusted month-end closes; monthly rf compounded from QC's FamaFrench daily; factors. Data from 2004-04.; Common construction (batch 10, daily signals): SPY's constituents from [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-12, batch 10 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 1, start month 6, sign +1. Adaptations (code comments): the S&P 500 Equal Weight ETF (RSP) stands in for CRSP's ewretd. Run: daily bars for 907 symbols, 5698 sessions, in 38 s. 208 formations with values, from 2009-08-01; constituents with a value per formation: median 496, min 486; total time 38 s. Look-ahead check passed with the template's Nov 12 check (window ending 2025-11-12, a year before the factor's last value), copied into 38962264 on Ringo's ask. 2/4: IC through its best 6-month window (4.14); return failed; alpha through its best 6-month window (-3.323); copy check failed (0.813 with volatility_21d). IC -0.178 (best 4.14), return 0.905 (best -2.83), alpha -1.403 (best -3.323). Windows: IC: 2010-08-25 to 2011-03-08, best t-stat -3.58; 2021-11-19 to 2022-10-07, best t-stat 4.14 | Return series: none | Alpha: 2026-02-05 to 2026-08-13, best t-stat -3.32. Sub-period return t 0.690, 0.223, 0.750. Balance: long 10.1%, short 9.9%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Positive raw-return evidence does not translate into positive incremental alpha. Do not describe this as demonstrated alpha.

## Appendix B — Stock factors and stock-selection implementations #101: price_coskewness_daily_12m

Meaning / matched source labels. CoskewACX — Coskewness using daily returns. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [CoskewACX]. Signal is the sample counterpart of $E[\tilde{r}_{it} \tilde{r}_{mt}^2]/( SD[\tilde{r}_{it} ] SD[\tilde{r}_{mt}]^2$ where $\tilde{r}_{it}$ is the de-meaned stock return and $\tilde{r}_{mt}$ is the de-meaned market excess return.  Signal is computed using the past year of daily data, and using the NYSE CRSP VW index for the market (dsia), with returns continuously compounded.  See code for details.

Ranking evidence. Tier C; latest ledger row 170; all recorded rows for this name: 170. Run date: 2026-11-12. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Ang, Chen & Xing 2006, OpenAP #109 CoskewACX |
| Data and construction inputs | QC US Equities daily bars of SPY's constituents (adjusted closes from 2008-04); QC FamaFrench daily factors (marketexcessreturn, smb, hml, riskfreerate); Morningstar snapshot: security exchange id; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4346 |
| Full IC / return / alpha t | -1.136 / 0.411 / -2.012 |
| Best-six-month IC / return / alpha t | -3.781 / -2.450 / -3.072 |
| Largest correlation | 0.223 (volatility_21d) |
| Sharpe / target buy-and-hold Sharpe | 0.100 / 0.820 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. CoskewACX, Ang, Chen and Xing (2006), OpenAP #109: the coskewness of daily log excess returns with the log excess market return; over the 12 months ending with month t, keeping stocks within 5 days of the month's largest day count, as OpenAP's CoskewACX.py; (mkt = log(1 + mktrf + rf) - log(1 + rf)). SignalDoc filter exchcd == 1 (NYSE), from Morningstar's security exchange id; shrcd <= 11; holds for SPY's constituents. QC adjusted daily closes from 2008-04 and QC's FamaFrench daily factors.; [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-12, batch 10 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 1, start month 12, sign -1. Run: daily bars for 907 symbols, 4691 sessions, in 34 s. first full 12-month window stamped 2009-05-01. 208 formations with values, from 2009-08-01; constituents with a value per formation: median 342, min 332; total time 44 s. Look-ahead check passed with the template's Nov 12 check (window ending 2025-11-12, a year before the factor's last value), copied into 38962264 on Ringo's ask. 3/4: IC through its best 6-month window (-3.781); return failed; alpha through its best 6-month window (-3.072); copy check passed (0.223 with volatility_21d). IC -1.136 (best -3.781), return 0.411 (best -2.45), alpha -2.012 (best -3.072). Windows: IC: 2010-07-29 to 2011-03-31, best t-stat -3.78 | Return series: none | Alpha: 2019-07-26 to 2020-01-30, best t-stat -3.07. Sub-period return t -0.064, 0.816, -0.183. Balance: long 10.1%, short 9.9%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Positive raw-return evidence does not translate into positive incremental alpha. Do not describe this as demonstrated alpha.

## Appendix B — Stock factors and stock-selection implementations #102: Mom12mOffSeason

Meaning / matched source labels. Mom12mOffSeason — Momentum without the seasonal part. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [Mom12mOffSeason]. Average return in  other months over the previous year.

Ranking evidence. Tier C; latest ledger row 203; all recorded rows for this name: 203. Run date: 2026-12-01. Author: Barbara Bai. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | Historical GP/coverage universe |
| Reference / project | https://github.com/OpenSourceAP/CrossSection |
| Data and construction inputs | QC adjusted returns; VolumeTrend uses raw share volume |
| Requested period / constructor arguments | 2023–2025; source sign and holding schedule fixed |
| Signal-to-position rule | Source quantile long-short V3 adaptation |
| Recorded sessions | 752 |
| Full IC / return / alpha t | -2.440 / 0.467 / -2.319 |
| Best-six-month IC / return / alpha t | -2.384 / 1.613 / -2.365 |
| Largest correlation | 0.917 |
| Sharpe / target buy-and-hold Sharpe | 0.271 / Not recorded |
| Recorded V3 screens passed | 0/4 |
| Backtest link | https://www.quantconnect.com/project/40272767/e5c6b4cc5f259681d32099e784a597d2 |

Source test notes and limitations. Research completed. Native transaction backtest queued; not a completed CAGR. Annualized arithmetic daily mean 2.984% before costs. Temporal truncation PASS. Historical GP/coverage universe; QC adjusted returns; no exact CRSP replication. IntMom uses EW instead of source VW. Exchange filters unavailable. VolumeTrend uses causal cross-sectional trimming. Official factor_research.py unchanged; main.py adds positions-key parameter. Negative best-window alpha is not positive alpha.

Interpretation. Positive raw-return evidence does not translate into positive incremental alpha. Do not describe this as demonstrated alpha.

## Appendix B — Stock factors and stock-selection implementations #103: IntMom

Meaning / matched source labels. IntMom — Intermediate Momentum. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [IntMom]. Stock return between months t-12 and t-6

Ranking evidence. Tier C; latest ledger row 202; all recorded rows for this name: 202. Run date: 2026-12-01. Author: Barbara Bai. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | Historical GP/coverage universe |
| Reference / project | https://github.com/OpenSourceAP/CrossSection |
| Data and construction inputs | QC adjusted returns; VolumeTrend uses raw share volume |
| Requested period / constructor arguments | 2023–2025; source sign and holding schedule fixed |
| Signal-to-position rule | Source quantile long-short V3 adaptation |
| Recorded sessions | 752 |
| Full IC / return / alpha t | -1.505 / 0.107 / -2.493 |
| Best-six-month IC / return / alpha t | -2.087 / 2.470 / -2.480 |
| Largest correlation | -0.877 |
| Sharpe / target buy-and-hold Sharpe | 0.062 / Not recorded |
| Recorded V3 screens passed | 0/4 |
| Backtest link | https://www.quantconnect.com/project/40272767/6d677df15f01eaad60cc901dba05ba6d |

Source test notes and limitations. Research completed. Native transaction backtest queued; not a completed CAGR. Annualized arithmetic daily mean 0.538% before costs. Temporal truncation PASS. Historical GP/coverage universe; QC adjusted returns; no exact CRSP replication. IntMom uses EW instead of source VW. Exchange filters unavailable. VolumeTrend uses causal cross-sectional trimming. Official factor_research.py unchanged; main.py adds positions-key parameter. Negative best-window alpha is not positive alpha.

Interpretation. Positive raw-return evidence does not translate into positive incremental alpha. Do not describe this as demonstrated alpha.

## Appendix B — Stock factors and stock-selection implementations #104: Mom12m

Meaning / matched source labels. Mom12m — Momentum (12 month). The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [Mom12m]. Stock return between months t-12 and t-1

Ranking evidence. Tier C; latest ledger row 201; all recorded rows for this name: 201. Run date: 2026-12-01. Author: Barbara Bai. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | Historical GP/coverage universe |
| Reference / project | https://github.com/OpenSourceAP/CrossSection |
| Data and construction inputs | QC adjusted returns; VolumeTrend uses raw share volume |
| Requested period / constructor arguments | 2023–2025; source sign and holding schedule fixed |
| Signal-to-position rule | Source quantile long-short V3 adaptation |
| Recorded sessions | 752 |
| Full IC / return / alpha t | -2.937 / 0.297 / -3.042 |
| Best-six-month IC / return / alpha t | -3.077 / 2.008 / -2.783 |
| Largest correlation | -0.846 |
| Sharpe / target buy-and-hold Sharpe | 0.172 / Not recorded |
| Recorded V3 screens passed | 1/4 |
| Backtest link | https://www.quantconnect.com/project/40272767/10dd4544157b62ca0f1e5615a7bb36db |

Source test notes and limitations. Research completed. Native transaction backtest queued; not a completed CAGR. Annualized arithmetic daily mean 1.843% before costs. Temporal truncation PASS. Historical GP/coverage universe; QC adjusted returns; no exact CRSP replication. IntMom uses EW instead of source VW. Exchange filters unavailable. VolumeTrend uses causal cross-sectional trimming. Official factor_research.py unchanged; main.py adds positions-key parameter. Negative best-window alpha is not positive alpha.

Interpretation. Positive raw-return evidence does not translate into positive incremental alpha. Do not describe this as demonstrated alpha.

## Appendix B — Stock factors and stock-selection implementations #105: fundamental_inventory_change_to_assets

Meaning / matched source labels. ChInv — Inventory Growth. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [ChInv]. 12 month change in inventory (invt) divided by average total assets.

Ranking evidence. Tier D; latest ledger row 56; all recorded rows for this name: 31, 56. Run date: 2026-11-05. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Thomas & Zhang 2002, OpenAP #137 ChInv |
| Data and construction inputs | SPY ETF-constituents universe history; Morningstar Fundamental month-end universe snapshots (latest daily snapshot at or before each formation): financial_statements.period_ending_date, balance_sheet.inventory and balance_sheet.total_assets (twelve_months, with balance_sheet.period_ending_date); SPY daily bars for the session calendar |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4341 |
| Full IC / return / alpha t | 0.158 / -0.030 / 0.591 |
| Best-six-month IC / return / alpha t | -3.307 / -2.964 / -2.928 |
| Largest correlation | 0.353 (investment_ppe_inventory) |
| Sharpe / target buy-and-hold Sharpe | 0.010 / 0.860 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. ChInv, Thomas and Zhang (2002), OpenAP #137: the 12-month change in inventory over the average of total assets now and; 12 months earlier, (invt - l12.invt) / ((at + l12.at) / 2), as OpenAP's ChInv.py builds it on its monthly panel of; annual accounts. CORRECTION of Sheet1 #30: OpenAP's DL_CompustatAnnual.py sets a missing invt to 0 before ChInv.py runs,; so a fiscal year without inventory counts as 0 here too (#30 left those firms out). As in OpenAP's m_aCompustat, a fiscal; year's accounts [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-05. CORRECTION of #30 (code mistake, Ringo's yes Nov 5): missing Morningstar inventory now counts as 0, as OpenAP's DL_CompustatAnnual.py does before ChInv.py (24.7% of 14,616 fiscal years); everything else as #30, in V3 form (project 38962264: universe stamps kept, fill_forward=False, requests end at research.end). Look-ahead check passed (window ending 2012-06-03). Rule: the list's decile rule; OpenAP sign -1; formed monthly as #30. Held 474 targets a session; balance long 10.1%, short 9.9%, no session without a leg. 2/4: the IC row passed only through its best 6-month window (-3.307, 2021-03-04 to 2021-09-03); return (-0.03, best -2.964) and alpha (0.591, best -2.928) failed; copy check passed (0.353 with investment_ppe_inventory). Sharpe ratios before costs. Turnover 0.5% a session. Not 4/4, so no backtest.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #106: fundamental_book_to_december_market

Meaning / matched source labels. BMdec — Book to market using December ME. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [BMdec]. BM using most recent December value of market equity.

Ranking evidence. Tier D; latest ledger row 99; all recorded rows for this name: 99. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Fama & French 1992, OpenAP #36 BMdec |
| Data and construction inputs | Morningstar annual (twelve_months): stockholders_equity, common_stock_equity, preferred_stock, total_assets, total_liabilities_net_minority_interest, non_current_deferred_taxes_liabilities, net_income; Morningstar snapshot: market cap; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | 1.266 / -0.076 / 0.234 |
| Best-six-month IC / return / alpha t | -3.447 / -3.267 / -2.986 |
| Largest correlation | -0.607 (intangible_return_bm) |
| Sharpe / target buy-and-hold Sharpe | 0.020 / 0.860 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. BMdec, Fama and French (1992), OpenAP #36: book equity over December market value, as OpenAP's BMdec.py: book equity is; shareholder equity (seq; else ceq + preferred; else at - lt) + txditc - preferred, preferred being pstk (OpenAP falls back to; pstkrv, then pstkl, which Morningstar lacks); from June on the December market value of the previous calendar year (for the June; formation, the market value six months earlier). Morningstar (twelve_months): stockholders_equity, common_stock_equity,; [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign +1. Run: 17 June formations with values, from 2010-07-01, median 384 constituents with a value (min 316); fewer than other entries, as book equity is missing where Morningstar has no preferred_stock. Look-ahead check passed (window ending 2012-06-06). 3/4: IC and return rows through 6-month windows (mixed directions), copy check; alpha row failed (best -2.986). IC 1.266 (best -3.447), return -0.076 (best -3.267), alpha 0.234 (best -2.986); copy check -0.607 (intangible_return_bm). Windows: IC 2015-01-16 to 2015-08-05 (-3.45); return 2015-02-04 to 2015-08-05 (-3.27) and 2016-07-06 to 2017-01-05 (3.24); alpha none. Sub-period return t -0.628, -0.123, 0.493. Balance: long 10.1%, short 10.0%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #107: fundamental_assets_to_market

Meaning / matched source labels. AM — Total assets to market. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [AM]. Total assets (at) divided by market value of equity.

Ranking evidence. Tier D; latest ledger row 101; all recorded rows for this name: 101. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Fama & French 1992, OpenAP #38 AM |
| Data and construction inputs | Morningstar annual (twelve_months): total_assets, net_income; Morningstar snapshot: market cap; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | 2.814 / -0.103 / 0.429 |
| Best-six-month IC / return / alpha t | 3.797 / 4.010 / 3.360 |
| Largest correlation | 0.649 (sales_to_price) |
| Sharpe / target buy-and-hold Sharpe | 0.030 / 0.860 |
| Recorded V3 screens passed | 4 |
| Backtest link | https://www.quantconnect.cloud/backtest/f1194a9c3b3ce21619a81662ed5669ff/?theme=chrome |

Recorded compute annotations. AM, Fama and French (1992), OpenAP #38: total assets over market value, as OpenAP's AM.py (market value of the month).; Morningstar: total_assets (twelve_months), market cap.; Common construction (batch 9): SPY's constituents from the ETF-constituents listing (stamps kept; members from the listing, as; some rows lack weights); Morningstar month-end snapshots, each fiscal year or quarter used as first seen and only from then;; annual figures as OpenAP's m_aCompustat (from six months after the [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign +1. Run: 17 June formations with values, from 2010-07-01, median 488 constituents with a value (min 436). Look-ahead check passed (window ending 2012-06-06). 4/4: every row only through best 6-month windows (no full-period t reached 3; full IC 2.814, return -0.103, alpha 0.429): IC windows positive, return windows mixed (4.01 and 3.06; -3.30), alpha windows positive; copy check 0.649 with sales_to_price. Pass-gate diagnostics in cell 6 (not retests): plain daily t -0.103 reproduced, -0.296 without the top 0.1% of days (5 days); t positive in 8 of 17 calendar [Middle narrative abridged; full source notes in CSV.] 20-03-23 (-3.30); alpha 2023-08-18 to 2024-03-26 (3.36) and 2025-06-13 to 2025-12-11 (3.02). Sub-period return t -0.563, -0.120, 0.331. Balance: long 10.1%, short 10.0%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. All four rows passed: pass-gate diagnostics in the report; saved and backtested on Ringo's ask (Nov 11), from a rerun with data through Nov 10 and the shared dataset regenerated Nov 11 (39 factors). Saved as 20261111-193842 (traded the other way). Backtest f1194a9c3b3ce21619a81662ed5669ff in project 38962264, save 20261111-193842 (named in its first log line): Sharpe ratio after costs -0.008 vs buy-and-hold of the targets 0.839 over the same 4053 sessions (reported only: V3 no longer requires beating buy-and-hold). LEAN statistics: net profit -0.317%, drawdown 5.4%, 37164 trades. Public link in column W (made public Nov 12).

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #108: hiring_rate_spy

Meaning / matched source labels. hire — Employment growth; Investment — Investment to revenue. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [hire]. Change in number of employees (emp) between t -1 and t, scaled by average number of employees in t-1 and t. Replace hire with 0 if emp or lagged emp is missing.

Original source definition [Investment]. Ratio of capital investment (capx) to revenue (revt) divided by the firm-specific 36-month rolling mean of that ratio. Exclude if revenue less than \$10m.

Ranking evidence. Tier D; latest ledger row 74; all recorded rows for this name: 74. Run date: 2026-11-09. Author: Zifan Zhang. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Belo, Lin and Bazdresch (2014), Labor Hiring, Investment, and Stock Return Predictability in the Cross Section, Journal of Political Economy 122(1), 129-177 |
| Data and construction inputs | SPY's ETF-constituents universe history; point-in-time Morningstar Fundamental month-end snapshots, company profile total employee number |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The value's sign: long the low-hiring half, short the high-hiring half
    return np.sign(values) |
| Recorded sessions | 4344 |
| Full IC / return / alpha t | -0.452 / -0.111 / 1.742 |
| Best-six-month IC / return / alpha t | 2.791 / -3.272 / -3.458 |
| Largest correlation | -0.451 (composite_equity_issuance_5y) |
| Sharpe / target buy-and-hold Sharpe | 0.030 / 0.870 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. The targets: SPY's constituents on each date. Each universe row lists the members of the; session before its stamp, which is when they're known; stamp it at that session itself.; Formations: each month's last SPY session, except the latest, whose month isn't over.; A formation is known at its session's close: stamp it at the midnight after.; The latest Morningstar snapshot at or before each formation stamp, for the constituents; Belo, Lin and Bazdresch's (2014) hiring rate: the annual change in [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude Code run 3. zifan-list-2 #2. Belo, Lin and Bazdresch's (2014) hiring rate: the negative of (N_t - N_{t-1}) / (0.5*(N_t + N_{t-1})), N the employees at the end of fiscal years t and t-1 from f.company_profile.total_employee_number (verified point-in-time by inspection), each fiscal year as first seen, used from four months after the fiscal year's end month for twelve months, the latest fiscal year winning; value ranked among that session's constituents minus 0.5; rule: zifan-list-2's rank-sign rule. No look-ahead. The IC fails; the return and alpha rows pass only in their best 6-month windows and the copy check passes, so the factor does not pass.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #109: fundamental_earnings_increase_streak

Meaning / matched source labels. NumEarnIncrease — Earnings streak length. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [NumEarnIncrease]. Number if consecutive 4-quarter increases in ibq, up to 8.

Ranking evidence. Tier D; latest ledger row 58; all recorded rows for this name: 38, 58. Run date: 2026-11-05. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Loh & Warachka 2012, OpenAP #149 NumEarnIncrease |
| Data and construction inputs | SPY ETF-constituents universe history; Morningstar Fundamental month-end universe snapshots (latest daily snapshot at or before each formation) from 2004: income_statement.net_income, net_income_discontinuous_operations and period_ending_date (three_months), price (raw); SPY daily bars for the session calendar |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | rule = None |
| Recorded sessions | 4341 |
| Full IC / return / alpha t | 1.058 / -0.116 / -0.106 |
| Best-six-month IC / return / alpha t | 3.125 / 3.801 / 2.883 |
| Largest correlation | -0.432 (int_mom) |
| Sharpe / target buy-and-hold Sharpe | 0.030 / 0.850 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. NumEarnIncrease, Loh and Warachka (2012), OpenAP #149: the number of consecutive quarters, up to 8, whose income before; extraordinary items (ibq) rose from the same quarter a year earlier, as OpenAP's NumEarnIncrease.py builds it on its; monthly panel of quarterly accounts: chearn = ibq - l12.ibq; the value is k when chearn and its lags 3, ..., 3(k-1) months; are positive or missing and its lag 3k is not positive (0 otherwise; a missing change counts as positive), for every month a; quarter is [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-05. CORRECTION of #37 (two code mistakes, Ringo's yes Nov 5): (1) ibq = net_income less net_income_discontinuous_operations; #37 also subtracted net_income_extraordinary, which isn't extraordinary items. (2) Tied values: OpenAP's single_sort with deciles (a tied group reaching a tenth belongs to it; a session where one group reaches both tenths gets no positions; none did) and equally weighted legs, so compute returns the positions (+N/long count, -N/short count) and rule = None; the IC row is therefore computed on positions. SignalDoc: continuous, sign +1, period 1, filter abs(prc) > 5. V3 form (project 38962264: universe stamps kept, fill_forward=False, requests end at research.end). Look-ahead check passed (window ending 2012-06-03). Streak shares 0: 45.9%, 1: 17.7%, ..., 8: 1.5%. Held 476 targets a session; balance long 14.0%, short 45.9%, no session without a leg. 3/4: IC (1.058; best 3.125, 2026-01-22 to 2026-07-24) and return (-0.116; best 3.801, 2016-07-06 to 2017-07-26, also 3.52 in 2014-12-31 to 2015-10-01) passed only through best 6-month windows; alpha failed (-0.106, best 2.883); copy check passed (-0.432 with int_mom, over 2,973 shared sessions). With both legs the full-period return t is -0.116, against 3.485 for #37's long-only book, so #37's pass was market exposure. Sharpe ratios before costs. Turnover 0.9% a session. Not 4/4, so no backtest.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #110: dNoa

Meaning / matched source labels. dNoa — change in net operating assets. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [dNoa]. 12-month growth in Net Operating Assets scaled by lagged total assets (at). Net Operating assets are operating assets minus operating liabilities. Operating assets are total assets (at) minus cash- and short-term investments (che), operating liabilities are total assets minus long-term debt (dltt), minority interest (mib), deferred charges (dlc), book equity (ceq) and preferred stock (pstk), all items (except at and ceq) replaced with 0 if missing.

Ranking evidence. Tier D; latest ledger row 185; all recorded rows for this name: 7, 180, 185. Run date: 2026-11-19. Author: Ruiming Li. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | all applicable historical SPY constituents; no values before PIT membership |
| Reference / project | Hirshleifer, Hou, Teoh and Zhang (2004); OpenSourceAP dNoa.py and CompustatAnnual.py; Excel row11 |
| Data and construction inputs | historical SPY ETF constituents; PIT Morningstar annual balance-sheet assets,cash/short investments,common equity,long/current debt,minority,preferred; annual FS/BS filing/period metadata |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # Preset approved own-history expanding z-score; source orientation is in compute.
    # 126 finite daily own-target observations; no full-sample fit or cross-target statistic.
    average = values.expanding(min_periods=126).mean()
    deviation = values.expanding(min_periods=126).std(ddof=1)
    positions = ((values - average) / deviation.where(deviation > 0)).clip(-2.0, 2.0)
    return positions.where(values.notna()) |
| Recorded sessions | 4226 |
| Full IC / return / alpha t | 0.458 / -0.194 / 0.432 |
| Best-six-month IC / return / alpha t | -2.309 / 3.160 / 2.494 |
| Largest correlation | 0.456 (investment_ppe_inventory) |
| Sharpe / target buy-and-hold Sharpe | 0.050 / 0.830 |
| Recorded V3 screens passed | 2/4 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Hirshleifer, Hou, Teoh & Zhang (2004), OpenSourceAP dNoa.py.; Annual preprocessing uses a 6-month fiscal-period embargo and 12-month carry.; Source-negative orientation is fixed before testing; monthly availability lag12.; Membership is inclusion in the supplied listing; a missing weight is not an exit.; Each row describes the preceding session but is known only at its supplied stamp.; V3: keep original next-midnight membership availability stamps.; 31 calendar months cover source 6-month [Abridged; full specification in companion CSV.]

Source test notes and limitations. Run 3. V3 retest of historical Run 2; original factor definition, parameters and rule preserved. Membership timing, callable API, non-fill-forward history and documented snapshot availability corrected for V3. Original: /Users/liruiming/Documents/ChatGPT/4511/factor-finder/runs/run-2-dnoa-factor-cell.py Membership coverage correction: use actual constituent listings even where weight is missing, as documented in team ledger #89 (10,948 rows on 22 stamps). Known-at timestamps, original formula, targets, parameters and rule retained. Coverage diagnostics are printed for each compute window. Entirely empty factor timestamps are dropped by V3 and do not clear its prior held row. Corrects Run 3 attempt 1 membership coverage; prior result /Users/liruiming/Documents/ChatGPT/4511/factor-finder/runs/run-3-dnoa-result.json; prior ledger receipt: Added as row 179 of the ledger; complete 21-column readback verified. V3; look-ahead=passed (cutoff 2025-11-19). Prior record: {"ledger_number": "7", "local_result": "/Users/liruiming/Documents/ChatGPT/4511/factor-finder/runs/run-2-dnoa-result.json", "run": 2, "sheet": "Sheet1", "sheet_row": 7, "spreadsheet_id": "14d5DtGH_zGNoRmdJDzRYuLM-0WTnOoAJ91GGHK0H4kU", "template_version": "v2"}. ic passing-window stretches: none. return passing-window stretches: 2017-07-17 to 2018-01-23 (best t=3.16). alpha passing-window stretches: none.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #111: fundamental_change_current_operating_liabilities

Meaning / matched source labels. DelCOL — Change in current operating liabilities. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [DelCOL]. Difference in current operating liabilities (total current liabilities (lct) minus debt in current liabilities (dlc)) between years t-1 and t, scaled by average total assets (at) in years t-1 and t.

Ranking evidence. Tier D; latest ledger row 110; all recorded rows for this name: 110. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Richardson et al. 2005, OpenAP #60 DelCOL |
| Data and construction inputs | Morningstar annual (twelve_months): current_liabilities, current_debt_and_capital_lease_obligation, total_assets, net_income; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | -0.004 / -0.201 / 1.069 |
| Best-six-month IC / return / alpha t | -2.699 / -2.801 / 2.720 |
| Largest correlation | -0.448 (operating_profitability_rd_adjusted) |
| Sharpe / target buy-and-hold Sharpe | 0.050 / 0.860 |
| Recorded V3 screens passed | 1 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. DelCOL, Richardson, Sloan, Soliman and Tuna (2005), OpenAP #60: 12-month change in current operating liabilities (lct - dlc) over; the average of total assets now and 12 months earlier, as OpenAP's DelCOL.py. Morningstar (twelve_months): current_liabilities,; current_debt_and_capital_lease_obligation, total_assets.; Common construction (batch 9): SPY's constituents from the ETF-constituents listing (stamps kept; members from the listing, as; some rows lack weights); Morningstar month-end [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign -1. Run: 17 June formations with values, from 2010-07-01, median 476 constituents with a value (min 420). Look-ahead check passed (window ending 2012-06-06). 1/4: none of the first three rows. IC -0.004 (best -2.699), return -0.201 (best -2.801), alpha 1.069 (best 2.72); copy check -0.448 (operating_profitability_rd_adjusted). Windows: none. Sub-period return t -0.590, -0.104, 0.138. Balance: long 10.1%, short 10.0%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #112: technical_return_skew_1m

Meaning / matched source labels. ReturnSkew — Return skewness. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [ReturnSkew]. Skewness of daily returns (ret) over previous month.

Ranking evidence. Tier D; latest ledger row 26; all recorded rows for this name: 22, 26. Run date: 2026-10-23. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Bali, Engle & Murray 2016, OpenAP #71 ReturnSkew |
| Data and construction inputs | SPY ETF-constituents universe history; adjusted daily closes (qb.history, daily) |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4332 |
| Full IC / return / alpha t | 1.046 / -0.361 / -0.008 |
| Best-six-month IC / return / alpha t | -2.840 / 2.772 / 2.456 |
| Largest correlation | 0.025 (technical_illiquidity) |
| Sharpe / target buy-and-hold Sharpe | 0.090 / 0.860 |
| Recorded V3 screens passed | 1 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. ReturnSkew, Bali, Engle and Murray (2016), OpenAP #71: the skewness of each stock's daily returns within each; calendar month, kept when the month has at least 15 sessions with a close. OpenAP's ReturnSkew.py takes polars'; skew, the population skewness m3 / m2^1.5. Formed at the close of each month's last session and carried forward;; the current month isn't over, so it isn't formed. Value: the signal times OpenAP's sign (-1), ranked among that; session's SPY constituents with a value, minus [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-10-23. Retest of #21 with the decile rule, at Ringo's request (deciles for every entry, replacing OpenAP's quintile cut): long the top tenth, short the bottom tenth; compute unchanged from #21. Results from 2009-08. Only the copy check passed; no best 6-month window reached 3. The positions lost money, so the Sharpe ratio is for the reversed direction, before costs. Turnover 4.3% a session.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #113: fundamental_real_estate_share_industry_adjusted

Meaning / matched source labels. realestate — Real estate holdings. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [realestate]. Industry-adjusted value of real estate holdings. Real estate holdings are (fatb+fatl)/ppegt if available, and (ppenb+ppenl)/ppent otherwise.  Drop firms in 2 digit sics with < 5 firm or missing at or missing both ppent and ppegt. Subtract monthly industry-mean at the 2 digit SIC level.

Ranking evidence. Tier D; latest ledger row 143; all recorded rows for this name: 143. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Tuzel 2010, OpenAP #134 realestate |
| Data and construction inputs | Morningstar annual (twelve_months): buildings_and_improvements, leases, gross_ppe, net_ppe, total_assets, net_income; Morningstar snapshot: SIC code; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | 0.320 / -0.230 / -0.375 |
| Best-six-month IC / return / alpha t | 2.970 / -2.873 / -4.302 |
| Largest correlation | 0.112 (gross_profits_to_assets) |
| Sharpe / target buy-and-hold Sharpe | 0.060 / 0.870 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. realestate, Tuzel (2010), OpenAP #134: real estate share (fatb + fatl) / ppegt minus its two-digit SIC industry mean that month,; industries with at least five firms with at, firms with at and with ppent or ppegt, as OpenAP's realestate.py; industries among; that month's SPY constituents (OpenAP: all firms). OpenAP falls back to (ppenb + ppenls) / ppent when the first is missing;; Morningstar has no net buildings or net leases, so there is no fallback here. Morningstar (twelve_months): [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign +1. Run: 17 June formations with values, from 2010-07-01, median 132 constituents with a value (min 84; most constituents lack Morningstar buildings or leases, and industries need five firms with at); the copy check covered 4,108 sessions. Look-ahead check passed (window ending 2012-06-06). 2/4: alpha row through 6-month windows (mixed directions) and the copy check (0.112 with gross_profits_to_assets); IC and return rows failed (full 0.32 and -0.23, best windows 2.97 and -2.873). IC 0.32 (best 2.97), return -0.23 (best -2.873), alpha -0.375 (best -4.302); copy check 0.112 (gross_profits_to_assets). Windows: IC none; return none; alpha 2019-11-07 to 2020-07-20 (-4.30), 2020-12-31 to 2021-07-26 (-3.29) and 2024-12-23 to 2025-07-03 (3.16). Sub-period return t 0.850, -2.128, 0.965. Balance: long 10.4%, short 9.7%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #114: price_momentum_off_season_16y_20y

Meaning / matched source labels. MomOffSeason16YrPlus — Off season reversal years 16 to 20. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [MomOffSeason16YrPlus]. Average return in other months over the preceding 16-20 years.

Ranking evidence. Tier D; latest ledger row 162; all recorded rows for this name: 162. Run date: 2026-11-12. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Heston & Sadka 2008, OpenAP #92 MomOffSeason16YrPlus |
| Data and construction inputs | QC US Equities daily bars of SPY's constituents (adjusted closes from 1998-01); Morningstar snapshot: security exchange id; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 3465 |
| Full IC / return / alpha t | 1.086 / -0.384 / 0.540 |
| Best-six-month IC / return / alpha t | 2.443 / -2.414 / -2.953 |
| Largest correlation | -0.227 (volatility_21d) |
| Sharpe / target buy-and-hold Sharpe | 0.100 / 0.790 |
| Recorded V3 screens passed | 1 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. MomOffSeason16YrPlus, Heston and Sadka (2008), OpenAP #92: the mean monthly return over lags 180 to 239 months, leaving out; the same-calendar-month lags ((lag + 1) divisible by 12), over the lags available, as OpenAP's MomOffSeason16YrPlus.py, with a listed month's; missing return as 0. SignalDoc filter NYSE or AMEX (exchcd 1, 2), from Morningstar's security exchange id. QC adjusted daily closes; from 1998-01 (OpenAP: CRSP from 1926), so early values average fewer lags.; Common construction [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-12, batch 10 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 1, start month 6, sign -1. Adaptations (code comments): QC data from 1998, so values start late and early ones average fewer lags; NYSE/AMEX filter from Morningstar's exchange id. Run: daily bars for 907 symbols, 346 months, in 41 s. 146826 snapshot rows, total 48 s. 166 formations with values, from 2013-02-01; constituents with a value per formation: median 292, min 271; total time 48 s. Look-ahead check passed with the template's Nov 12 check (window ending 2025-11-12, a year before the factor's last value), copied into 38962264 on Ringo's ask. 1/4: IC failed; return failed; alpha failed; copy check passed (-0.227 with volatility_21d). IC 1.086 (best 2.443), return -0.384 (best -2.414), alpha 0.54 (best -2.953). Windows: IC: none | Return series: none | Alpha: none. Sub-period return t -0.510, -0.954, 0.679. Balance: long 10.1%, short 9.8%; sessions with no long 19, with no short 19. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #115: chtax_spy_quarterly_deciles

Meaning / matched source labels. ChTax — Change in Taxes. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [ChTax]. 4-quarter change in quarterly total taxes (txtq), scaled by lagged total assets (at).

Ranking evidence. Tier D; latest ledger row 49; all recorded rows for this name: 49. Run date: 2026-10-26. Author: Xiafei Zeng. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's historical constituents |
| Reference / project | Quantconnect catalog-151.md entry3 ChTax; Thomas and Zhang (2011) Table2 column1; OpenSourceAP ChTax.py, CompustatAnnual.py, CompustatQuarterly.py, SignalDoc.csv and 01_PortfolioFunction.R |
| Data and construction inputs | PIT Morningstar tax_provision.three_months, total_assets.twelve_months, filing/period metadata; SPY historical ETF membership; SPY calendar |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | rule = None |
| Recorded sessions | 4291 |
| Full IC / return / alpha t | 0.043 / -0.211 / -0.391 |
| Best-six-month IC / return / alpha t | -3.011 / -2.952 / -3.302 |
| Largest correlation | 0.024 (technical_mom_season_short) |
| Sharpe / target buy-and-hold Sharpe | 0.050 / 0.820 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Source portfolio function removes degenerate extreme breakpoints.

Source test notes and limitations. Codex run 4. Catalog entry3. Source positive tax-change formula with calendar lag12 and annual denominator, quarterly3month/annual6month embargo, 3/12month carry; first-seen historical reports, no future revisions. Source EW decile quantile thresholds, formations Mar/Jun/Sep/Dec, known nextmonth; fixed portfolio classification -1/0/+1 encoded in compute, rule=None, so IC tests classification. SPY subset adaptation, not original CRSP full sample. 69formations;annual firstseen12117,quarterly52023;730targets with values;average434/session;first2009-10-01,last2026-10-23;alpha/correlation4286sessions. 3/4: return fails (t-0.211,best-2.952); IC and alpha pass only best windows. Beforecost Sharpe0.05 vs0.82;turnover1.2%/session. Execution1,no retuning. No save/backtest. WHO Xiafei Zeng matches project.json.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #116: fundamental_efficient_frontier

Meaning / matched source labels. Frontier — Efficient frontier index. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [Frontier]. Frontier is the residual of a regression of log(BM) on log(book equity (ceq)), long-term debt (dltt) to assets (at), capital expenditures (capx) to revenue (sale), R&D expense (xrd) to revenue, advertising expense (xad) to revenue, property plant and equipment (ppent) to assets, EBIT (ebitda) to assets, and dummies for Fama-French's 48 industry definitions. Regression is updated each month with a rolling window of 60 months.

Ranking evidence. Tier D; latest ledger row 154; all recorded rows for this name: 154. Run date: 2026-11-12. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Nguyen & Swanson 2009, OpenAP #50 Frontier |
| Data and construction inputs | Morningstar annual (twelve_months): common_stock_equity, long_term_debt_and_capital_lease_obligation, capital_expenditure, total_revenue, research_and_development, net_ppe, ebitda, total_assets, net_income; Morningstar snapshot: market cap, SIC code; Fama-French 48 industries from OpenAP's utils/sicff.py; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4116 |
| Full IC / return / alpha t | 0.834 / -0.387 / -0.420 |
| Best-six-month IC / return / alpha t | -3.332 / 3.567 / 2.711 |
| Largest correlation | -0.525 (intangible_return_bm) |
| Sharpe / target buy-and-hold Sharpe | 0.100 / 0.940 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Frontier, Nguyen and Swanson (2009), OpenAP #50: minus the residual of log market value on log ceq, dltt/at, capx/sale, xrd/sale,; xad/sale, ppent/at, ebitda/at and Fama-French 48 industry dummies, fitted over the last 60 months, as OpenAP's Frontier.py; kept; where ceq > 0. Fitted at each June formation over that month's and the previous 59 months' SPY constituents (OpenAP: every month,; all CRSP-Compustat stocks); the listing starts in 2009, so the window is shorter before mid-2014. [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-12, batch 10 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign +1. Adaptations (code comments): fitted at each June over the last 60 months of constituents (OpenAP: monthly, all CRSP-Compustat stocks), so windows are shorter before mid-2014; xad = 0 (Morningstar has no advertising expense); firms without R&D drop out, as in OpenAP's code, so about 146 constituents have a value. Run: 268 month-end snapshots, 187050 rows, in 40 s. 15282 fiscal years. 2010-06: fitted on 1450 stock-months, 123 values. 2011-06: fitted on 2960 stock-months, 126 values. 2012-06: fitted on 4485 stock-months, 134 values. 2013-06: fitted on 6126 [Middle narrative abridged; full source notes in CSV.]  formations with values, from 2010-07-01; constituents with a value per formation: median 147, min 122; total time 41 s. Look-ahead check passed with the template's Nov 12 check (window ending 2025-11-12, a year before the factor's last value), copied into 38962264 on Ringo's ask. 3/4: IC through its best 6-month window (-3.332); return through its best 6-month window (3.567); alpha failed; copy check passed (-0.525 with intangible_return_bm). IC 0.834 (best -3.332), return -0.387 (best 3.567), alpha -0.42 (best 2.711). Windows: IC: 2015-02-04 to 2015-10-02, best t-stat -3.33; 2016-05-17 to 2016-11-11, best t-stat 3.00 | Return series: 2012-11-16 to 2013-07-10, best t-stat 3.57 | Alpha: none. Sub-period return t 0.635, -0.089, -0.959. Balance: long 10.1%, short 9.8%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #117: fundamental_sales_growth_minus_overhead_growth

Meaning / matched source labels. GrSaleToGrOverhead — Sales growth over overhead growth. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [GrSaleToGrOverhead]. GrSaleToGrOverHead = Percentage growth in sales (sale) relative to average sales of t-1 and t-2, minus percentage growth in administrative expenses (xsga) relative to average administrative expenses of t-1 and t-2. Both growth terms are calculated relative to t-1 only if t-2 is missing.

Ranking evidence. Tier D; latest ledger row 41; all recorded rows for this name: 41. Run date: 2026-10-26. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Abarbanell & Bushee 1998, OpenAP #128 GrSaleToGrOverhead |
| Data and construction inputs | SPY ETF-constituents universe history; Morningstar Fundamental month-end universe snapshots (latest daily snapshot at or before each formation): financial_statements.period_ending_date, income_statement.total_revenue, selling_general_and_administration, research_and_development (twelve_months, with income_statement.period_ending_date); SPY daily bars for the session calendar |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4334 |
| Full IC / return / alpha t | -0.287 / -0.343 / -0.428 |
| Best-six-month IC / return / alpha t | 2.512 / -3.627 / 3.389 |
| Largest correlation | -0.019 (technical_mom_season_short) |
| Sharpe / target buy-and-hold Sharpe | 0.080 / 0.840 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. GrSaleToGrOverhead, Abarbanell and Bushee (1998), OpenAP #128: sales growth minus overhead (xsga) growth, each relative; to the average of the values 12 and 24 months earlier on the monthly panel of annual accounts; where that is missing; (or its base is 0), the same growths relative to the value 12 months earlier, as OpenAP's GrSaleToGrOverhead.py builds; it. Compustat's xsga includes R&D and Morningstar's SG&A doesn't, so xsga is SG&A plus R&D (missing R&D as 0). As in; OpenAP's m_aCompustat, [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-10-26. Rule: the list's decile rule (long the top tenth, short the bottom tenth of the signed percentile rank among the session's SPY constituents); OpenAP sign +1. Overhead is Morningstar SG&A plus R&D (Compustat's xsga includes R&D; Morningstar's SG&A doesn't; stored negative, so sizes are used); missing for 4.1% of 14,597 fiscal years. Timing as OpenAP's m_aCompustat (lags are the panel's values 12 and 24 months earlier); point in time from Morningstar month-end snapshots, each fiscal year as first seen. Held 450 targets a session; results from 2009-07. 3/4: the IC row failed (full-period -0.287, best 6-month 2.512); return and alpha passed only through best 6-month windows of opposite signs (-3.627, 3.389); full-period -0.343, -0.428. The positions lost money, so the Sharpe ratio is for the reversed direction, before costs. Turnover 0.4% a session. Not 4/4, so no backtest.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #118: price_idiosyncratic_skewness_ff3_1m

Meaning / matched source labels. ReturnSkew3F — Idiosyncratic skewness (3F model). The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [ReturnSkew3F]. Skewness of idiosyncratic returns computed as residuals from regression of daily excess returns (ret - rf) on Fama-French factors (mktrf, smb, hml) over the previous month. We require at least 15 non-missing observations.

Ranking evidence. Tier D; latest ledger row 158; all recorded rows for this name: 158. Run date: 2026-11-12. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Bali, Engle & Murray 2015, OpenAP #65 ReturnSkew3F |
| Data and construction inputs | QC US Equities daily bars of SPY's constituents (adjusted closes); QC FamaFrench daily factors (marketexcessreturn, smb, hml, riskfreerate); SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4346 |
| Full IC / return / alpha t | 1.723 / -0.448 / -0.053 |
| Best-six-month IC / return / alpha t | 3.284 / -3.142 / 3.293 |
| Largest correlation | -0.157 (earning_yield) |
| Sharpe / target buy-and-hold Sharpe | 0.110 / 0.870 |
| Recorded V3 screens passed | 4 |
| Backtest link | https://www.quantconnect.cloud/backtest/3c749a6c28364c5ecb9031872dd96491/?theme=chrome |

Recorded compute annotations. ReturnSkew3F, Ang et al. (2006) / Bali, Engle and Murray (2015), OpenAP #65: the skewness of the daily residuals of a Fama-French three-factor regression in month t, with at least; 15 days, as OpenAP's ZZ0_RealizedVol_IdioVol3F_ReturnSkew3F.py (daily CRSP return minus rf, on mktrf, smb and hml with an intercept;; std with one degree of freedom, skewness as polars'). QC adjusted daily closes from 2009-04 and QC's FamaFrench daily factors.; Common construction (batch 10, daily signals): SPY's [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-12, batch 10 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 1, start month 6, sign -1. Run: daily bars for 907 symbols, 4439 sessions, in 34 s. 150920 stock-months with 15 or more days. 208 formations with values, from 2009-08-01; constituents with a value per formation: median 502, min 495; total time 49 s. Look-ahead check passed with the template's Nov 12 check (window ending 2025-11-12, a year before the factor's last value), copied into 38962264 on Ringo's ask. 4/4: IC through its best 6-month window (3.284); return through its best 6-month window (-3.142); alpha through its best 6-month window (3.293); copy check passed (-0.157 with [Middle narrative abridged; full source notes in CSV.] .592 without the top 0.1% of days (5 days); positive in 6 of 18 calendar years; long leg t 3.449, short leg t -3.526; t without Paramount (VIAC) rows -0.471 (1366 rows); largest annual contribution by target +0.0002 (CCL), smallest -0.0004 (NVDA). Sharpe ratios before costs. All four rows passed: saved and backtested on Ringo's ask (Nov 12), from a rerun on Nov 12; the rerun printed the same tests table as this row. Saved as 20261112-215035 (traded the other way, as the full-period mean return was negative). Backtest 3c749a6c28364c5ecb9031872dd96491 in project 38962264, save 20261112-215035 (named in its first log line): Sharpe ratio after costs -0.011 vs buy-and-hold of the targets 0.842 over the same 4284 sessions (reported only: V3 no longer requires beating buy-and-hold). LEAN statistics: net profit -0.105%, drawdown 2.1%, 72603 trades. Public link in column W once it is made public.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #119: fundamental_operating_profits_to_equity

Meaning / matched source labels. OperProf — operating profits / book equity. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [OperProf]. Revenue (revt) minus cost (cogs) - administrative expenses (xsga) - interest expenses (xint), scaled by book value of equity (ceq). Exclude smallest size tercile.

Ranking evidence. Tier D; latest ledger row 32; all recorded rows for this name: 32. Run date: 2026-10-26. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Fama & French 2006, OpenAP #115 OperProf |
| Data and construction inputs | SPY ETF-constituents universe history; Morningstar Fundamental month-end universe snapshots (latest daily snapshot at or before each formation): financial_statements.period_ending_date, income_statement.total_revenue, cost_of_revenue, selling_general_and_administration, research_and_development, interest_expense, balance_sheet.common_stock_equity (all twelve_months, with the statements' period_ending_date); SPY daily bars for the session calendar |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4334 |
| Full IC / return / alpha t | -0.076 / -0.454 / 0.567 |
| Best-six-month IC / return / alpha t | 2.374 / -3.022 / 3.197 |
| Largest correlation | -0.023 (technical_int_mom) |
| Sharpe / target buy-and-hold Sharpe | 0.110 / 0.860 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. OperProf, Fama and French (2006), OpenAP #115: operating profits over book equity, (revt - cogs - xsga - xint) / ceq,; from annual accounts, as OpenAP's OperProf.py builds it (a missing term leaves the value missing). Its size-tercile; filter is on the whole CRSP cross-section and removes no S&P 500 stock, so it isn't re-applied (list rule). As in; OpenAP's m_aCompustat, a fiscal year's accounts are used from six months after its end month, for twelve months, the; latest fiscal year winning. [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-10-26. Rule: the list's decile rule (long the top tenth, short the bottom tenth of the signed percentile rank among the session's SPY constituents); OpenAP sign +1. Timing as OpenAP's m_aCompustat; point in time from Morningstar month-end snapshots, each fiscal year as first seen. xsga is Morningstar SG&A plus R&D (Compustat's xsga includes R&D; Morningstar's SG&A doesn't). Expense lines are stored negative (cost of revenue 88.7%, SG&A 95.2% of 14,572 fiscal years), so their sizes are used. A missing term leaves the value missing, as in OperProf.py (cost of revenue missing 10.4%, SG&A 4.1%, interest expense 14.5%); 77.2% of fiscal years have a value. The size-tercile filter removes no S&P 500 stock, so it isn't re-applied. Held 400 targets a session; results from 2009-07. 3/4: the IC row failed (full-period -0.076, best 6-month 2.374); return and alpha passed only through best 6-month windows of opposite signs (-3.022, 3.197). The positions lost money, so the Sharpe ratio is for the reversed direction, before costs. Turnover 0.3% a session. Not 4/4, so no backtest.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #120: technical_mom_6m

Meaning / matched source labels. Mom6m — Momentum (6 month). The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [Mom6m]. Stock return between months t-6 and t-1

Ranking evidence. Tier D; latest ledger row 20; all recorded rows for this name: 20. Run date: 2026-10-23. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Jegadeesh & Titman 1993, OpenAP #122 Mom6m |
| Data and construction inputs | SPY ETF-constituents universe history; adjusted daily closes (qb.history, daily) |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # OpenAP's decile sort for Mom6m (LS quantile 0.1): long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4333 |
| Full IC / return / alpha t | 0.615 / -0.474 / 0.239 |
| Best-six-month IC / return / alpha t | 2.445 / 2.437 / 2.844 |
| Largest correlation | 0.026 (market_m2_growth_1m) |
| Sharpe / target buy-and-hold Sharpe | 0.110 / 0.870 |
| Recorded V3 screens passed | 1 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Mom6m, Jegadeesh and Titman (1993), OpenAP #122: each stock's compounded return over months t-5 to t-1, skipping; the formation month t, as OpenAP's Mom6m.py builds it (a month with a close but no return counts as 0; a month; without a close leaves the value missing). Formed at the close of each month's last session and carried forward;; the current month isn't over, so it isn't formed. Value: the signal times OpenAP's sign (+1), ranked among that; session's SPY constituents with a value, minus [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-10-23. Rule: the list's source sort with OpenAP's decile cut (SignalDoc LS quantile 0.1, sign +1): value = Mom6m's percentile rank among the session's SPY constituents with a value, minus 0.5; long the top tenth, short the bottom tenth, 0 otherwise. Formed at each month's last session per the list (OpenAP's portfolio period is 3 months). Results from 2009-07, when ETF-constituents data begins. Only the copy check passed; no best 6-month window reached 3. The positions lost money, so the Sharpe ratio is for the reversed direction, before costs. Turnover 2.1% of the portfolio a session.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #121: operating_leverage_spy

Meaning / matched source labels. Leverage — Market leverage; OPLeverage — Operating leverage. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [Leverage]. Total liabilities (lt) divided by market value of equity.

Original source definition [OPLeverage]. Sum of administrative expenses (xsga) and cost of goods sold (cogs), scaled by total assets (at).  Use xsga = 0 if xsga is missing.

Ranking evidence. Tier D; latest ledger row 73; all recorded rows for this name: 73. Run date: 2026-11-09. Author: Zifan Zhang. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Novy-Marx (2011), Operating Leverage, Review of Finance 15(1), 103-134 |
| Data and construction inputs | SPY's ETF-constituents universe history; point-in-time Morningstar Fundamental month-end snapshots, annual income statement (cost of revenue, SG&A) and balance sheet (total assets) |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The value's sign: long the high-operating-leverage half, short the low half
    return np.sign(values) |
| Recorded sessions | 4344 |
| Full IC / return / alpha t | -0.063 / -0.547 / 0.788 |
| Best-six-month IC / return / alpha t | -2.174 / -2.762 / -2.288 |
| Largest correlation | -0.430 (sales_to_price) |
| Sharpe / target buy-and-hold Sharpe | 0.130 / 0.850 |
| Recorded V3 screens passed | 1 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. The targets: SPY's constituents on each date. Each universe row lists the members of the; session before its stamp, which is when they're known; stamp it at that session itself.; Formations: each month's last SPY session, except the latest, whose month isn't over.; A formation is known at its session's close: stamp it at the midnight after.; The latest Morningstar snapshot at or before each formation stamp, for the constituents; Each fiscal year as first seen, with the income statement's and [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude Code run 3. zifan-list-2 #1. Novy-Marx's (2011) operating leverage: (cost of revenue + selling, general and administrative expense) / total assets from the same annual statement, as first seen, used from four months after the fiscal year's end month for twelve months, the latest fiscal year winning; value ranked among that session's constituents minus 0.5; rule: zifan-list-2's rank-sign rule. No look-ahead. Only the copy check passes: the operating leverage premium does not show in SPY's constituents over 2009-2026.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #122: fundamental_cash_flow_to_price_variance

Meaning / matched source labels. VarCF — Cash-flow  to price variance. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [VarCF]. Rolling variance of (ib+dp)/mve\_c over the past 60 months (minimum 24 months data required).

Ranking evidence. Tier D; latest ledger row 124; all recorded rows for this name: 124. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Haugen & Baker 1996, OpenAP #118 VarCF |
| Data and construction inputs | Morningstar annual (twelve_months): net_income, net_income_discontinuous_operations, depreciation_and_amortization, total_assets; Morningstar snapshot: market cap; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | -1.277 / -0.586 / 0.956 |
| Best-six-month IC / return / alpha t | -2.367 / -3.373 / -3.141 |
| Largest correlation | -0.675 (volume_sd_36m) |
| Sharpe / target buy-and-hold Sharpe | 0.150 / 0.860 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. VarCF, Haugen and Baker (1996), OpenAP #118: the variance of monthly (ib + dp) / market value over the past 60 months, at least 24; observations, as OpenAP's VarCF.py. Morningstar (twelve_months): net_income less discontinued operations,; depreciation_and_amortization (cash flow); market cap; snapshots from 2004-06 for the 60-month window.; Common construction (batch 9): SPY's constituents from the ETF-constituents listing (stamps kept; members from the listing, as; some rows lack weights); [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign -1. Run: 17 June formations with values, from 2010-07-01, median 487 constituents with a value (min 430); snapshots from 2004-06 for the 60-month window. Look-ahead check passed (window ending 2012-06-06). 3/4: return and alpha rows through 6-month windows (return windows mixed), copy check; IC row failed (best -2.367). IC -1.277 (best -2.367), return -0.586 (best -3.373), alpha 0.956 (best -3.141); copy check -0.675 (volume_sd_36m). Windows: IC none; return 2011-02-18 to 2011-08-22 (3.17) and 2025-04-15 to 2026-02-24 (-3.37); alpha 2025-07-08 to 2026-01-13 (-3.14). Sub-period return t 0.209, 0.108, -1.249. Balance: long 10.2%, short 9.6%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #123: technical_volume_sd_36m

Meaning / matched source labels. VolSD — Volume Variance. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [VolSD]. Rolling standard deviation of monthly trading volume (vol) over the past 36 months (require at least 24 observations). Include only NYSE stocks.

Ranking evidence. Tier D; latest ledger row 27; all recorded rows for this name: 23, 27. Run date: 2026-10-23. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents (NYSE-listed only) |
| Reference / project | Chordia, Subrahmanyam & Anshuman 2001, OpenAP #82 VolSD |
| Data and construction inputs | SPY ETF-constituents universe history; raw daily volumes (qb.history, daily, DataNormalizationMode.RAW); Morningstar Fundamental security_reference.exchange_id (daily universe snapshots at each formation) |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4333 |
| Full IC / return / alpha t | 0.426 / -0.600 / 0.759 |
| Best-six-month IC / return / alpha t | 3.678 / -3.129 / 3.223 |
| Largest correlation | 0.018 (technical_mom_12m_off_season) |
| Sharpe / target buy-and-hold Sharpe | 0.140 / 0.820 |
| Recorded V3 screens passed | 4 |
| Backtest link | https://www.quantconnect.cloud/backtest/92b15b729ca85c03c2fe96677037ca6a/?theme=chrome |

Recorded compute annotations. VolSD, Chordia, Subrahmanyam and Anshuman (2001), OpenAP #82: the standard deviation (n - 1) of each stock's monthly; share volume over the 36 months up to and including month t, with at least 24, as OpenAP's VolSD.py computes it from; CRSP's unadjusted monthly volume; NYSE-listed stocks only (OpenAP's filter exchcd == 1). A month's volume is the sum; of its raw daily volumes. The exchange is Morningstar's security_reference.exchange_id in the latest daily snapshot; known at the formation; a [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-10-23. Retest of #22 with the decile rule, at Ringo's request (deciles for every entry, replacing the default quintile cut): long the top tenth, short the bottom tenth; compute unchanged from #22. Held 341 targets a session (NYSE-listed constituents with a Morningstar exchange_id). Results from 2009-07. 4/4 but exploratory: the first three rows passed only through best 6-month windows, with mixed signs (IC +3.678, return -3.129, alpha +3.223); full-period t-stats 0.426, -0.6, 0.759. Pass gate re-read: no look-ahead (Morningstar snapshots stamped at or before each formation), NY stamps, session's own members, own-values rule, only research.spy/start/end, NYSE filter from the source. The positions lost money, so the Sharpe ratio is for the reversed direction, before costs. Turnover 0.2% a session. Backtest 92b15b729ca85c03c2fe96677037ca6a in project 38344225, save 20261023-233046 (named in its first log line): Sharpe ratio after costs 0.113 vs buy-and-hold of the targets 0.790 over the same 4270 sessions, so the fifth test FAILS. LEAN statistics: net profit 1.795%, drawdown 3.9%, 33526 trades. Public link in column W (made public Oct 29).

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #124: liquidity_turnover_volatility_36m

Meaning / matched source labels. std_turn — Share turnover volatility. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [std_turn]. Standard deviation of turnover (vol/shrout) over the past 36 months.

Ranking evidence. Tier D; latest ledger row 160; all recorded rows for this name: 160. Run date: 2026-11-12. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Chordia, Subrahmanyam & Anshuman 2001, OpenAP #79 std_turn |
| Data and construction inputs | QC US Equities daily bars of SPY's constituents (raw closes and volumes); Morningstar snapshot: market cap, raw price, security exchange id; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4346 |
| Full IC / return / alpha t | 0.243 / -0.722 / -0.208 |
| Best-six-month IC / return / alpha t | -3.265 / -2.568 / -3.279 |
| Largest correlation | -0.750 (bid_ask_spread_cs) |
| Sharpe / target buy-and-hold Sharpe | 0.170 / 0.800 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. std_turn, Chordia, Subrahmanyam and Anshuman (2001), OpenAP #79: the standard deviation of monthly turnover (volume / shares; outstanding) over the past 36 months (at least 24), set missing for the top two size quintiles (mve_c = shares x abs(prc)), as; OpenAP's std_turn.py; size quintiles among that month's SPY constituents (OpenAP: all CRSP stocks). SignalDoc filter exchcd == 1:; NYSE, from Morningstar's security exchange id. QC raw daily bars (month volume summed, month-end close). Shares [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-12, batch 10 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 1, start month 6, sign -1. Adaptations (code comments): size quintiles over each month's constituents; shares outstanding = Morningstar market cap / price at the same snapshot. The first run used Morningstar shares_outstanding, which is restated for later splits (AAPL's June 2013 snapshot shows 26.3 billion shares), so turnover was wrong for stocks that split later; that run printed IC 0.76 (best -2.923), return -0.162 (best 3.236), alpha 1.097 (best -3.41), copy -0.746, 2/4. This row is the rerun. Run: daily bars for 907 symbols, 245 months, in 42 s. 171855 snapshot rows, total 52 s. 208 formations with values, from 2009-08-01; constituents with a value per formation: median 200, min 170; total time 52 s. Look-ahead check passed with the template's Nov 12 check (window ending 2025-11-12, a year before the factor's last value), copied into 38962264 on Ringo's ask. 2/4: IC through its best 6-month window (-3.265); return failed; alpha through its best 6-month window (-3.279); copy check failed (-0.750 with bid_ask_spread_cs). IC 0.243 (best -3.265), return -0.722 (best -2.568), alpha -0.208 (best -3.279). Windows: IC: 2018-04-16 to 2018-10-23, best t-stat -3.26 | Return series: none | Alpha: 2021-01-25 to 2021-07-26, best t-stat -3.28. Sub-period return t -0.403, -0.104, -0.849. Balance: long 10.3%, short 9.7%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #125: IndRetBig_SPY_FF48_monthly

Meaning / matched source labels. IndRetBig — Industry return of big firms. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [IndRetBig]. Average monthly return (ret) of the 30% largest companies by market value of equity in the same Fama-French 48 industry. Exclude the largest 30% of companies for IndRetBig (not to compute the anomaly!)

Ranking evidence. Tier D; latest ledger row 183; all recorded rows for this name: 4, 178, 183. Run date: 2026-11-19. Author: Ruiming Li. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | historical SPY constituents with within-FF48 size rank <0.7; all eligible targets, average307held |
| Reference / project | Hou (2007); OpenSourceAP IndRetBig.py; Excel row5; Ken French Siccodes48.zip |
| Data and construction inputs | historical SPY ETF membership; adjusted daily stock closes; PIT Morningstar market_cap and SIC; Ken French FF48 static mapping |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # Preset sign fallback (Moskowitz, Ooi and Pedersen, 2012); high values are long.
    return np.sign(values) |
| Recorded sessions | 4330 |
| Full IC / return / alpha t | -2.375 / -0.866 / -0.297 |
| Best-six-month IC / return / alpha t | -2.922 / -2.958 / -3.297 |
| Largest correlation | 0.316 (faber_10_month_sma_sector_etfs) |
| Sharpe / target buy-and-hold Sharpe | 0.210 / 0.810 |
| Recorded V3 screens passed | 2/4 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Hou (2007), Table 6; OpenSourceAP IndRetBig: calendar-month big-peer returns.; Fixed PIT SPY target/peer adaptation; original source uses CRSP's broader universe.; Static FF48 SIC ranges from Ken French; unknown SIC stays missing.; Membership is inclusion in the supplied listing; a missing weight is not an exit.; V3: preserve original next-midnight membership availability stamps.; Exact last SPY session's close, not each stock's last stale observation.; Fully completed calendar month; next [Abridged; full specification in companion CSV.]

Source test notes and limitations. Run 3. V3 retest of historical Run 2; original factor definition, parameters and rule preserved. Membership timing, callable API, non-fill-forward history and documented snapshot availability corrected for V3. Original: /Users/liruiming/Documents/ChatGPT/4511/factor-finder/runs/run-2-indretbig-cell.py Membership coverage correction: use actual constituent listings even where weight is missing, as documented in team ledger #89 (10,948 rows on 22 stamps). Known-at timestamps, original formula, targets, parameters and rule retained. Coverage diagnostics are printed for each compute window. Entirely empty factor timestamps are dropped by V3 and do not clear its prior held row. Corrects Run 3 attempt 1 membership coverage; prior result /Users/liruiming/Documents/ChatGPT/4511/factor-finder/runs/run-3-indretbig-result.json; prior ledger receipt: Added as row 177 of the ledger; unique readback verified. V3; look-ahead=passed (cutoff 2025-11-19). Prior record: {"ledger_number": "3", "local_result": "/Users/liruiming/Documents/ChatGPT/4511/factor-finder/runs/run-2-indretbig-result.json", "run": 2, "sheet": "Sheet1", "sheet_row": 4, "spreadsheet_id": "14d5DtGH_zGNoRmdJDzRYuLM-0WTnOoAJ91GGHK0H4kU", "template_version": "v2"}. ic passing-window stretches: none. return passing-window stretches: none. alpha passing-window stretches: 2021-07-23 to 2022-01-31 (best t=-3.3); 2023-08-25 to 2024-03-07 (best t=3.09).

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #126: fundamental_capex_change_industry_adjusted

Meaning / matched source labels. CF — Cash flow to market; ChInvIA — Change in capital inv (ind adj). The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [CF]. Net income (ib) plus depreciation (dp) divided by market equity. Exclude NASDAQ stocks.

Original source definition [ChInvIA]. Growth in capital expenditure (capx) minus average growth in capital expenditure in the same industry (two-digit SIC). If capx is missing, capital expenditure is defined as the annual change in property, plant and equipment (ppent). Capital expenditure growth is defined as the percentage growth of capx today relative to the average capx over the previous two years (.5*(capx$_{t-1}$ + capx$_{t-2}$), or as percentage growth relative to the previous year only if t-2 is missing.

Ranking evidence. Tier D; latest ledger row 142; all recorded rows for this name: 142. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Abarbanell & Bushee 1998, OpenAP #100 ChInvIA |
| Data and construction inputs | Morningstar annual (twelve_months): capital_expenditure, net_ppe, total_assets, net_income; Morningstar snapshot: SIC code; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | -0.195 / -0.162 / -0.874 |
| Best-six-month IC / return / alpha t | 3.001 / -3.323 / -3.252 |
| Largest correlation | 0.326 (investment_to_revenue_vs_own_mean) |
| Sharpe / target buy-and-hold Sharpe | 0.040 / 0.860 |
| Recorded V3 screens passed | 4 |
| Backtest link | https://www.quantconnect.cloud/backtest/9a2aadb9f06ed7a74e930051129b10d6/?theme=chrome |

Recorded compute annotations. ChInvIA, Abarbanell and Bushee (1998), OpenAP #100: pchcapx minus its two-digit SIC industry mean that month, pchcapx = (capx - the; mean of capx 12 and 24 months earlier) / that mean, or (capx - capx 12 months earlier) / capx 12 months earlier when the first is; missing, capx replaced by the 12-month change in ppent when missing, as OpenAP's ChInvIA.py; industry means among that month's SPY; constituents (OpenAP: all firms). Morningstar (twelve_months): capital_expenditure, net_ppe; SIC from [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign -1. Run: 17 June formations with values, from 2010-07-01, median 479 constituents with a value (min 431); the copy check covered 4,108 sessions. Look-ahead check passed (window ending 2012-06-06). 4/4: all four rows, the IC, return and alpha rows only through best 6-month windows and in mixed directions (IC 3.00 in 2014-15, return -3.32 and alpha -3.25 in 2019-20; full-period t -0.195, -0.162, -0.874), copy check 0.326 with investment_to_revenue_vs_own_mean. Code re-read against OpenAP ChInvIA.py: same construction (industry means among SPY constituents); the [Middle narrative abridged; full source notes in CSV.] -28 (3.00); return 2019-09-13 to 2020-03-18 (-3.32); alpha 2020-01-06 to 2020-09-02 (-3.25). Sub-period return t 0.355, -0.793, 0.209. Balance: long 10.0%, short 9.9%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. All four rows passed: pass-gate diagnostics in the report; saved and backtested on Ringo's ask (Nov 11), from a rerun with data one session longer and the shared dataset regenerated Nov 11 (39 factors). Saved as 20261111-180912 (traded the other way). Backtest 9a2aadb9f06ed7a74e930051129b10d6 in project 38962264, save 20261111-180912 (named in its first log line): Sharpe ratio after costs 0.141 vs buy-and-hold of the targets 0.842 over the same 4053 sessions (reported only: V3 no longer requires beating buy-and-hold). LEAN statistics: net profit 1.045%, drawdown 1.5%, 33374 trades. Public link in column W (made public Nov 11).

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #127: price_momentum_seasonality

Meaning / matched source labels. MomSeason — Return seasonality years 2 to 5. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [MomSeason]. Average return in the same month over the preceding 2-5 years.

Ranking evidence. Tier D; latest ledger row 132; all recorded rows for this name: 132. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Heston & Sadka 2008, OpenAP #44 MomSeason |
| Data and construction inputs | QC US Equities daily bars (adjusted closes) for SPY's constituents from one month before 2004-06; Morningstar snapshot: security exchange id (month-end, from 2009-06); SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4344 |
| Full IC / return / alpha t | -1.189 / -0.590 / -0.896 |
| Best-six-month IC / return / alpha t | -3.181 / -2.856 / -2.611 |
| Largest correlation | 0.195 (composite_equity_issuance_5y) |
| Sharpe / target buy-and-hold Sharpe | 0.140 / 0.810 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. MomSeason, Heston and Sadka (2008), OpenAP #44: the average monthly return in the same calendar month over the preceding years 2; to 5 (returns 23, 35, 47 and 59 months before the signal month, over those available), as OpenAP's MomSeason.py. SignalDoc filter; NYSE or AMEX (exchcd 1, 2), from Morningstar's security exchange id. QC adjusted daily closes from 2004-05 for the lags.; Common construction (batch 9, price signals): SPY's constituents from the ETF-constituents listing (members from the [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 1, start month 6, sign +1. Run: 208 monthly formations with values, from 2009-08-01, median 341 constituents with a value (min 331) after the NYSE/AMEX filter. Look-ahead check passed (window ending 2012-06-06). 2/4: IC row through 6-month windows (both negative), copy check. IC -1.189 (best -3.181), return -0.59 (best -2.856), alpha -0.896 (best -2.611); copy check 0.195 (composite_equity_issuance_5y). Windows: IC 2013-03-08 to 2013-09-12 (-3.18) and 2017-07-17 to 2018-01-30 (-3.18); return none; alpha none. Sub-period return t -0.146, -0.235, -0.576. Balance: long 10.1%, short 9.9%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #128: price_momentum_volume

Meaning / matched source labels. MomVol — Momentum in high volume stocks. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [MomVol]. Define momentum as Mom6m, and volume as the rolling average of the past 6 months of monthly turnover (minimum 5 months).  Independent sort stocks into 10 momentum ports and 3 volume ports. Keep if volume is in the top port, and assign signal = momentum port.  Drop if less than 2 years on CRSP.

Ranking evidence. Tier D; latest ledger row 138; all recorded rows for this name: 138. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Lee & Swaminathan 2000, OpenAP #35 MomVol |
| Data and construction inputs | QC US Equities daily bars (adjusted closes and raw closes and volumes) for SPY's constituents from one month before 2006-06; Morningstar snapshot: security exchange id (month-end, from 2009-06); SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | # Discrete signal: OpenAP's sort is long the largest category and short the smallest, equally weighted legs; the positions are
# set in compute, so the values are the positions
rule = None |
| Recorded sessions | 4302 |
| Full IC / return / alpha t | 0.431 / -0.202 / -0.962 |
| Best-six-month IC / return / alpha t | -2.485 / 2.214 / -3.214 |
| Largest correlation | 0.687 (mom_12m_off_season) |
| Sharpe / target buy-and-hold Sharpe | 0.050 / 0.730 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. MomVol, Lee and Swaminathan (2000), OpenAP #35: the Mom6m decile (1 to 10) of stocks in the top tercile of the six-month mean; monthly volume (at least five months), at least 24 months of data, as OpenAP's MomVol.py; deciles and terciles among that month's; SPY constituents (OpenAP: all CRSP stocks). SignalDoc filters abs(prc) > 1 and NYSE or AMEX (Morningstar security exchange id). QC; adjusted closes for returns and raw daily volume, from 2006-05. Discrete: long the top decile, short the [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: OpenAP's discrete sort (long the largest category, short the smallest, equal-weighted legs; positions set in compute, rule = None). Formation: SignalDoc portfolio period 3, start month 6, sign +1. Discrete signal. Run: 69 quarterly formations with both legs (months 3, 6, 9, 12), from 2009-10-01, median 111 constituents with a value (long 10.4%, short 12.4% of them on average; some formations hold four longs, at position 24.75); the copy check covered 2,973 sessions. Look-ahead check passed (window ending 2012-06-06). 2/4: alpha row through 6-month windows (mixed directions) and the copy check (0.687 with mom_12m_off_season); IC and return rows failed (full 0.431 and -0.202, best windows -2.485 and 2.214). IC 0.431 (best -2.485), return -0.202 (best 2.214), alpha -0.962 (best -3.214); copy check 0.687 (mom_12m_off_season). Windows: IC none; return none; alpha 2018-12-10 to 2019-06-11 (-3.01), 2022-01-27 to 2022-08-01 (-3.21) and 2024-07-26 to 2025-01-27 (3.04). Sub-period return t -1.716, -0.034, 0.887. Balance: long 10.4%, short 12.3%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #129: fundamental_change_asset_turnover

Meaning / matched source labels. ChAssetTurnover — Change in Asset Turnover. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [ChAssetTurnover]. Annual change in AssetTurnover (defined above). Exclude if price less than 5.

Ranking evidence. Tier D; latest ledger row 105; all recorded rows for this name: 105. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Soliman 2008, OpenAP #47 ChAssetTurnover |
| Data and construction inputs | Morningstar annual (twelve_months): receivables, inventory, other_current_assets, net_ppe, goodwill_and_other_intangible_assets, accounts_payable, other_current_liabilities, other_non_current_liabilities, total_revenue, total_assets, net_income; Morningstar snapshot: raw price; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | -0.454 / -0.340 / -0.977 |
| Best-six-month IC / return / alpha t | -2.771 / -3.483 / 3.572 |
| Largest correlation | -0.162 (earning_yield) |
| Sharpe / target buy-and-hold Sharpe | 0.080 / 0.860 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. ChAssetTurnover, Soliman (2008), OpenAP #47: 12-month change in asset turnover, sale / average of net operating assets now and 12; months earlier, net operating assets being rect + invt + aco + ppent + intan - ap - lco - lo (ppent filled forward), negative; turnover left out, as OpenAP's ChAssetTurnover.py. SignalDoc filter abs(prc) > 5. Morningstar (twelve_months): receivables,; inventory, other_current_assets, net_ppe, goodwill_and_other_intangible_assets, accounts_payable, [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign +1. Run: 17 June formations with values, from 2010-07-01, median 459 constituents with a value (min 413); the copy check covered 2,973 sessions. Look-ahead check passed (window ending 2012-06-06). 3/4: return and alpha rows through 6-month windows (opposite directions), copy check; IC row failed (best -2.771). IC -0.454 (best -2.771), return -0.34 (best -3.483), alpha -0.977 (best 3.572); copy check -0.162 (earning_yield). Windows: IC none; return 2015-06-09 to 2015-12-30 (-3.48); alpha 2024-11-01 to 2025-06-02 (3.57). Sub-period return t -2.492, 0.436, 0.985. Balance: long 10.1%, short 9.9%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #130: fundamental_unexpected_rd_increase

Meaning / matched source labels. SurpriseRD — Unexpected R&D increase. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [SurpriseRD]. Binary variable equal to 1 if: R&D (xrd) scaled by revenue (revt) is positive, R&D scaled by total assets (at) is positive, annual R&D growth is greater than 5%, annual growth in R&D over total assets is greater than 5%. SurpriseRD is 0 otherwise.

Ranking evidence. Tier D; latest ledger row 93; all recorded rows for this name: 93. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Eberhart, Maxwell & Siddique 2004, OpenAP #83 SurpriseRD |
| Data and construction inputs | Morningstar annual (twelve_months): research_and_development, total_revenue, total_assets, net_income; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | # Discrete signal: OpenAP's sort is long the largest category and short the smallest, equally weighted legs; the positions are
# set in compute, so the values are the positions
rule = None |
| Recorded sessions | 4344 |
| Full IC / return / alpha t | 0.763 / -0.054 / -1.044 |
| Best-six-month IC / return / alpha t | 2.117 / -2.484 / -2.430 |
| Largest correlation | 0.230 (rd_to_market_value) |
| Sharpe / target buy-and-hold Sharpe | 0.010 / 0.920 |
| Recorded V3 screens passed | 1 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. SurpriseRD, Eberhart, Maxwell and Siddique (2004), OpenAP #83: 1 when R&D over revenue and over total assets are positive, R&D; grew more than 5% from 12 months earlier, and R&D over assets grew more than 5%; 0 otherwise when R&D and its 12-month lag are; both present, as OpenAP's SurpriseRD.py. Morningstar (twelve_months, sizes): research_and_development, total_revenue for revt,; total_assets. Discrete: long the 1s, short the 0s.; Common construction (batch 9): SPY's constituents from the [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: OpenAP's discrete sort (long the largest category, short the smallest, equal-weighted legs; positions set in compute, rule = None). Formation: SignalDoc portfolio period 1, start month 6, sign +1. Discrete (1/0) signal. Run: 208 formations from 2009-08-01, median 152 constituents with a value (R&D reporters with a lag). Look-ahead check passed (window ending 2012-06-06). 1/4: none of the first three rows. IC 0.763 (best 2.117), return -0.054 (best -2.484), alpha -1.044 (best -2.43); copy check 0.230 (rd_to_market_value). Windows: none. Sub-period return t 0.504, -0.322, -0.259. Balance: long 22.6%, short 77.4% of valued constituents, equal-weighted legs. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #131: price_idiosyncratic_volatility_capm_252d

Meaning / matched source labels. IdioVolAHT — Idiosyncratic risk (AHT). The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [IdioVolAHT]. Standard deviation of residuals from CAPM regressions using the past year of daily data. Require at least 100 non-missing observations.

Ranking evidence. Tier D; latest ledger row 171; all recorded rows for this name: 171. Run date: 2026-11-12. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Ali, Hwang & Trombley 2003, OpenAP #110 IdioVolAHT |
| Data and construction inputs | QC US Equities daily bars of SPY's constituents (adjusted closes from 2008-02); QC FamaFrench daily factors (marketexcessreturn, smb, hml, riskfreerate); SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4116 |
| Full IC / return / alpha t | -1.394 / -1.093 / 0.044 |
| Best-six-month IC / return / alpha t | -3.827 / 3.486 / 3.780 |
| Largest correlation | -0.806 (bid_ask_spread_cs) |
| Sharpe / target buy-and-hold Sharpe | 0.270 / 0.870 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. IdioVolAHT, Ali, Hwang and Trombley (2003), OpenAP #110: the root mean squared error of a CAPM regression of the daily excess; return on mktrf over the stock's last 252 days with a return (at least 100), the month's last value, as OpenAP's ZZ2_IdioVolAHT.py.; SignalDoc portfolio period 36 months, which OpenAP's portfolio code turns into a June update each year (start month 6 + k x 36).; QC adjusted daily closes from 2008-02 and QC's FamaFrench daily factors.; Common construction (batch 10, [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-12, batch 10 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 36, start month 6, sign -1. SignalDoc period 36: OpenAP's portfolio code turns it into a June update each year. Run: daily bars for 907 symbols, 4733 sessions, in 35 s. 158797 stock-months. 17 formations with values, from 2010-07-01; constituents with a value per formation: median 501, min 496; total time 44 s. Look-ahead check passed with the template's Nov 12 check (window ending 2025-11-12, a year before the factor's last value), copied into 38962264 on Ringo's ask. 3/4: IC through its best 6-month window (-3.827); return through its best 6-month window (3.486); alpha through its best 6-month window (3.78); copy check failed (-0.806 with bid_ask_spread_cs). IC -1.394 (best -3.827), return -1.093 (best 3.486), alpha 0.044 (best 3.78). Windows: IC: 2014-06-20 to 2015-01-30, best t-stat -3.83; 2018-04-23 to 2018-10-24, best t-stat -3.19 | Return series: 2019-02-12 to 2019-08-29, best t-stat 3.49 | Alpha: 2025-01-13 to 2025-07-28, best t-stat 3.78. Sub-period return t 0.275, -0.030, -1.331. Balance: long 10.2%, short 9.4%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #132: rd_capital_to_assets_small_us

Meaning / matched source labels. RDcap — R&D capital-to-assets. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [RDcap]. R&D capital to assets is the weighted sum of lagged R&D expenditures scaled by the assets (at). We replace xrd with 0 if xrd is missing and compute the numerator as $xrd_t + .8 xrd_{t-1}+ .6xrd_{t-2} + .4 xrd_{t-3} + .2 xrd_{t-4}$. Replace RDcap with missing before  1980 or if firm is in upper two thirds of market cap (shrout*abs(prc)) distribution in a month.

Ranking evidence. Tier D; latest ledger row 177; all recorded rows for this name: 177. Run date: 2026-11-16. Author: Xiafei Zeng. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | Historical QuantConnect US Fundamental universe, bottom market-cap tertile among eligible annual-report stocks |
| Reference / project | Li (2011), Table 7, Quantconnect factor catalog entry 112 RDcap, OpenAP RDcap.py and SignalDoc.csv |
| Data and construction inputs | Morningstar US Fundamental Data, point-in-time financial statement snapshots and market cap, QuantConnect US Equity daily bars for test returns |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | rule = None |
| Recorded sessions | 1097 |
| Full IC / return / alpha t | 0.977 / -1.134 / 0.362 |
| Best-six-month IC / return / alpha t | 2.293 / -3.145 / -2.839 |
| Largest correlation | -0.423 (volatility_21d) |
| Sharpe / target buy-and-hold Sharpe | 0.540 / 0.870 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Li (2011), Table 7, and OpenAP RDcap. Use the historical QuantConnect US; fundamental universe and Morningstar reported financial statements.; The universe snapshot is known at its own timestamp. At the start; of the month, use the latest snapshot at or before that time.; FactorResearch assigns an equal capital unit per held symbol. Scale; each leg to half that aggregate so the exposures are cap weighted.

Source test notes and limitations. Codex run 6. V3 project 39013515. Five annual formations from July 2022 to July 2026. Morningstar historical-universe adaptation. Original attempt stopped before testing because the default early window had no formations, then corrected the empty-window return. The default look-ahead comparison had no overlapping signals. IC and alpha did not pass. No cost backtest. Sharpe is the template's direction-adjusted, before-cost figure.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #133: ShareVol

Meaning / matched source labels. ShareVol — Share Volume. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [ShareVol]. Let tempvol = sum of monthly share trading volume (vol) over the previous three months, scaled by 3 times common shares outstanding (shrout).  Let ShareVol = 1 if tempvol > 10%, and ShareVol = 0 if tempvol < 5%.

Ranking evidence. Tier D; latest ledger row 184; all recorded rows for this name: 6, 179, 184. Run date: 2026-11-19. Author: Ruiming Li. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | Historical SPY constituents; NYSE listing at monthly formation (NYS/NYSE); current PIT membership mask |
| Reference / project | Datar, Naik and Radcliffe (1998), Table 2A; https://raw.githubusercontent.com/OpenSourceAP/CrossSection/master/Signals/pyCode/Predictors/ShareVol.py ; units: https://raw.githubusercontent.com/OpenSourceAP/CrossSection/master/Signals/pyCode/DataDownloads/CRSPMonthly.py |
| Data and construction inputs | QC US Equity daily RAW TradeBar volume (fill_forward=False), historical SPY ETF constituents, point-in-time Fundamental company_profile.share_class_level_shares_outstanding, split_factor, security_reference.exchange_id. Raw shares=split-restated class shares*split_factor; mapping checked in run-2-split-inspect-output.json. |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | rule = None |
| Recorded sessions | 4309 |
| Full IC / return / alpha t | -0.560 / -1.200 / 0.549 |
| Best-six-month IC / return / alpha t | Not recorded / -2.760 / -2.637 |
| Largest correlation | -0.58 (faber_10_month_sma_sector_etfs) |
| Sharpe / target buy-and-hold Sharpe | 0.290 / 0.290 |
| Recorded V3 screens passed | 1/4 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Datar, Naik and Radcliffe (1998), Table 2A; OpenSourceAP ShareVol thresholds.; Fixed universe adaptation: historical SPY constituents listed on NYSE at formation.; Membership is inclusion in the supplied listing; a missing weight is not an exit.; V3: preserve original next-midnight membership availability stamps.; Current plus 3 prior monthly shares are needed for the three no-change checks.; An absent daily observation is unknown, not a zero-volume day.; Current-feed split probe confirmed [Abridged; full specification in companion CSV.]

Source test notes and limitations. Run 3. V3 retest of historical Run 2; original factor definition, parameters and rule preserved. Membership timing, callable API, non-fill-forward history and documented snapshot availability corrected for V3. Original: /Users/liruiming/Documents/ChatGPT/4511/factor-finder/runs/run-2-sharevol-factor-cell.py Membership coverage correction: use actual constituent listings even where weight is missing, as documented in team ledger #89 (10,948 rows on 22 stamps). Known-at timestamps, original formula, targets, parameters and rule retained. Coverage diagnostics are printed for each compute window. Entirely empty factor timestamps are dropped by V3 and do not clear its prior held row. Corrects Run 3 attempt 1 membership coverage; prior result /Users/liruiming/Documents/ChatGPT/4511/factor-finder/runs/run-3-sharevol-result.json; prior ledger receipt: Added as row 178 of the ledger; complete21columnreadback verified. V3; look-ahead=passed (cutoff 2025-11-19). Prior record: {"ledger_number": "6", "local_result": "/Users/liruiming/Documents/ChatGPT/4511/factor-finder/runs/run-2-sharevol-result.json", "run": 2, "sheet": "Sheet1", "sheet_row": 6, "spreadsheet_id": "14d5DtGH_zGNoRmdJDzRYuLM-0WTnOoAJ91GGHK0H4kU", "template_version": "v2"}. ic passing-window stretches: none. return passing-window stretches: none. alpha passing-window stretches: none.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #134: price_idiosyncratic_volatility_ff3_1m

Meaning / matched source labels. IdioVol3F — Idiosyncratic risk (3 factor). The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [IdioVol3F]. Standard deviation of residuals from Fama-French three factor regressions using the past month of daily data.  Value weighted

Ranking evidence. Tier D; latest ledger row 164; all recorded rows for this name: 164. Run date: 2026-11-12. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Ang et al. 2006, OpenAP #97 IdioVol3F |
| Data and construction inputs | QC US Equities daily bars of SPY's constituents (adjusted closes); QC FamaFrench daily factors (marketexcessreturn, smb, hml, riskfreerate); SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4346 |
| Full IC / return / alpha t | 0.978 / -1.209 / 0.360 |
| Best-six-month IC / return / alpha t | 2.626 / 2.811 / 2.949 |
| Largest correlation | -0.858 (volatility_21d) |
| Sharpe / target buy-and-hold Sharpe | 0.290 / 0.870 |
| Recorded V3 screens passed | 0 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. IdioVol3F, Ang et al. (2006) / Bali, Engle and Murray (2015), OpenAP #97: the standard deviation of the daily residuals of a Fama-French three-factor regression in month t, with at least; 15 days, as OpenAP's ZZ0_RealizedVol_IdioVol3F_ReturnSkew3F.py (daily CRSP return minus rf, on mktrf, smb and hml with an intercept;; std with one degree of freedom, skewness as polars'). QC adjusted daily closes from 2009-04 and QC's FamaFrench daily factors.; Common construction (batch 10, daily signals): [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-12, batch 10 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 1, start month 6, sign -1. Run: daily bars for 907 symbols, 4439 sessions, in 34 s. 150920 stock-months with 15 or more days. 208 formations with values, from 2009-08-01; constituents with a value per formation: median 502, min 495; total time 51 s. Look-ahead check passed with the template's Nov 12 check (window ending 2025-11-12, a year before the factor's last value), copied into 38962264 on Ringo's ask. 0/4: IC failed; return failed; alpha failed; copy check failed (-0.858 with volatility_21d). IC 0.978 (best 2.626), return -1.209 (best 2.811), alpha 0.36 (best 2.949). Windows: IC: none | Return series: none | Alpha: none. Sub-period return t -0.948, -0.172, -0.999. Balance: long 10.1%, short 9.9%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #135: PriceDelaySlope

Meaning / matched source labels. PriceDelayRsq — Price delay r square; PriceDelaySlope — Price delay coeff; PriceDelayTstat — Price delay SE adjusted. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [PriceDelayRsq]. Each July regress stock return on day $t$ on market return in $t, t-1, \ldots, t-4$ using observations from July 1 of the previous year to June 30 of the current year.  Then regress again with no market return lags.  PriceDelay Rsq = 1 - [Rsq from second regression]/[Rsq from first regression]

Original source definition [PriceDelaySlope]. Each July regress daily stock return (ret) on market return (mktrf) in $t, t-1, \ldots, t-4$ with observations over the previous year. Define PriceDelaySlope as the ratio of ]1*beta on mktrf$_t-1$ + 2*beta on mktrf$_t-2$ + 3*beta on mktrf$_t-3$ + 4*beta on mktrf$_t-4$], and [beta on mktrf$_t$ + beta on mktrf$_t-1$ + beta on mktrf$_t-2$ + beta on mktrf$_t-3$ + beta on mktrf$_t-4$].

Original source definition [PriceDelayTstat]. Each July regress daily stock return (ret) on market return (mktrf) in $t, t-1, \ldots, t-4$ using observations from July 1 of the previous year to June 30 of the current year.  Trim the highest and lowest 1% of estimated coefficients, standard errors, and t-stats. Define PriceDelayTstat as the ratio of [1*tstat on mktrf$_t-1$ + 2*tstat on mktrf$_t-2$ + 3*tstat on mktrf$_t-3$ + 4*tstat on mktrf$_t-4$], and [tstat on mktrf$_t$ + tstat on mktrf$_t-1$ + tstat on mktrf$_t-2$ + tstat on mktrf$_t-3$ + tstat on mktrf$_t-4$].   Finally winsor the extreme 10 and 90 percentiles each month.

Ranking evidence. Tier D; latest ledger row 192; all recorded rows for this name: 15, 192. Run date: 2026-11-19. Author: Ruiming Li. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | all applicable historical SPY constituents; point-in-time membership |
| Reference / project | Hou and Moskowitz (2005), Tables2A/2B; currentPython source https://raw.githubusercontent.com/OpenSourceAP/CrossSection/master/Signals/pyCode/Predictors/ZZ2_PriceDelaySlope_PriceDelayRsq_PriceDelayTstat.py ; originalExcelopenap-row-0019 |
| Data and construction inputs | Historical SPY membership; native adjusted USstock dailyclose returns; QuantConnect FamaFrench daily market_excess_return/risk_free_rate, observedTime and actual nextdayEndTime; NewYork clock |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # Source-positive direction fixed before outputs. Sign timing can be almost always long.
    return np.sign(values) |
| Recorded sessions | 4351 |
| Full IC / return / alpha t | -0.872 / -1.247 / -1.213 |
| Best-six-month IC / return / alpha t | -2.592 / -3.168 / -3.142 |
| Largest correlation | -0.232 (earning_yield) |
| Sharpe / target buy-and-hold Sharpe | 0.300 / 0.860 |
| Recorded V3 screens passed | 3/4 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Hou & Moskowitz (2005); frozen OpenSourceAP CURRENT PYTHON daily annual specification.; Membership is inclusion in the supplied listing; a missing weight is not an exit.; V3: the supplied membership timestamp is when the preceding session is known.; Fixed documented provider-history boundary. No future-dependent last-valid-date filter.; Official inspector: EndTime is observation date + one calendar day, Eastern.; Fail explicitly on a contract mismatch instead of guessing a timestamp shift.; [Abridged; full specification in companion CSV.]

Source test notes and limitations. Run 3. V3 retest of historical Run 2; original factor definition, parameters and rule preserved. Membership timing, callable API, non-fill-forward history and documented snapshot availability corrected for V3. Original: /Users/liruiming/Documents/ChatGPT/4511/factor-finder/runs/run-2-pricedelayslope-factor-cell.py Membership coverage correction: use actual constituent listings even where weight is missing, as documented in team ledger #89 (10,948 rows on 22 stamps). Known-at timestamps, original formula, targets, parameters and rule retained. Coverage diagnostics are printed for each compute window. Entirely empty factor timestamps are dropped by V3 and do not clear its prior held row. V3; look-ahead=passed (cutoff 2025-11-19). Prior record: {"ledger_number": "14", "local_result": "/Users/liruiming/Documents/ChatGPT/4511/factor-finder/runs/run-2-pricedelayslope-result.json", "run": 2, "sheet": "Sheet1", "sheet_row": 15, "spreadsheet_id": "14d5DtGH_zGNoRmdJDzRYuLM-0WTnOoAJ91GGHK0H4kU", "template_version": "v2"}. ic passing-window stretches: none. return passing-window stretches: 2012-11-15 to 2013-05-21 (best t=-3.17). alpha passing-window stretches: 2026-02-04 to 2026-08-05 (best t=-3.14).

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #136: PriceDelayTstat

Meaning / matched source labels. PriceDelayRsq — Price delay r square; PriceDelaySlope — Price delay coeff; PriceDelayTstat — Price delay SE adjusted. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [PriceDelayRsq]. Each July regress stock return on day $t$ on market return in $t, t-1, \ldots, t-4$ using observations from July 1 of the previous year to June 30 of the current year.  Then regress again with no market return lags.  PriceDelay Rsq = 1 - [Rsq from second regression]/[Rsq from first regression]

Original source definition [PriceDelaySlope]. Each July regress daily stock return (ret) on market return (mktrf) in $t, t-1, \ldots, t-4$ with observations over the previous year. Define PriceDelaySlope as the ratio of ]1*beta on mktrf$_t-1$ + 2*beta on mktrf$_t-2$ + 3*beta on mktrf$_t-3$ + 4*beta on mktrf$_t-4$], and [beta on mktrf$_t$ + beta on mktrf$_t-1$ + beta on mktrf$_t-2$ + beta on mktrf$_t-3$ + beta on mktrf$_t-4$].

Original source definition [PriceDelayTstat]. Each July regress daily stock return (ret) on market return (mktrf) in $t, t-1, \ldots, t-4$ using observations from July 1 of the previous year to June 30 of the current year.  Trim the highest and lowest 1% of estimated coefficients, standard errors, and t-stats. Define PriceDelayTstat as the ratio of [1*tstat on mktrf$_t-1$ + 2*tstat on mktrf$_t-2$ + 3*tstat on mktrf$_t-3$ + 4*tstat on mktrf$_t-4$], and [tstat on mktrf$_t$ + tstat on mktrf$_t-1$ + tstat on mktrf$_t-2$ + tstat on mktrf$_t-3$ + tstat on mktrf$_t-4$].   Finally winsor the extreme 10 and 90 percentiles each month.

Ranking evidence. Tier D; latest ledger row 193; all recorded rows for this name: 16, 193. Run date: 2026-11-19. Author: Ruiming Li. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | all applicable historical SPY constituents; point-in-time membership |
| Reference / project | Hou and Moskowitz (2005), Tables2A/2B; currentPython source https://raw.githubusercontent.com/OpenSourceAP/CrossSection/master/Signals/pyCode/Predictors/ZZ2_PriceDelaySlope_PriceDelayRsq_PriceDelayTstat.py ; originalExcelopenap-row-0020 |
| Data and construction inputs | Historical SPY membership; native adjusted USstock dailyclose returns; QuantConnect FamaFrench daily market_excess_return/risk_free_rate, observedTime and actual nextdayEndTime; NewYork clock |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # Source-positive direction fixed before outputs. Sign timing can be almost always long.
    return np.sign(values) |
| Recorded sessions | 4351 |
| Full IC / return / alpha t | -0.900 / -1.258 / -1.217 |
| Best-six-month IC / return / alpha t | -2.621 / -3.168 / -3.149 |
| Largest correlation | -0.232 (earning_yield) |
| Sharpe / target buy-and-hold Sharpe | 0.300 / 0.860 |
| Recorded V3 screens passed | 3/4 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Hou & Moskowitz (2005); frozen OpenSourceAP CURRENT PYTHON daily annual specification.; Membership is inclusion in the supplied listing; a missing weight is not an exit.; V3: the supplied membership timestamp is when the preceding session is known.; Fixed documented provider-history boundary. No future-dependent last-valid-date filter.; Official inspector: EndTime is observation date + one calendar day, Eastern.; Fail explicitly on a contract mismatch instead of guessing a timestamp shift.; [Abridged; full specification in companion CSV.]

Source test notes and limitations. Run 3. V3 retest of historical Run 2; original factor definition, parameters and rule preserved. Membership timing, callable API, non-fill-forward history and documented snapshot availability corrected for V3. Original: /Users/liruiming/Documents/ChatGPT/4511/factor-finder/runs/run-2-pricedelaytstat-factor-cell.py Membership coverage correction: use actual constituent listings even where weight is missing, as documented in team ledger #89 (10,948 rows on 22 stamps). Known-at timestamps, original formula, targets, parameters and rule retained. Coverage diagnostics are printed for each compute window. Entirely empty factor timestamps are dropped by V3 and do not clear its prior held row. V3; look-ahead=passed (cutoff 2025-11-19). Prior record: {"ledger_number": "15", "local_result": "/Users/liruiming/Documents/ChatGPT/4511/factor-finder/runs/run-2-pricedelaytstat-result.json", "run": 2, "sheet": "Sheet1", "sheet_row": 16, "spreadsheet_id": "14d5DtGH_zGNoRmdJDzRYuLM-0WTnOoAJ91GGHK0H4kU", "template_version": "v2"}. ic passing-window stretches: none. return passing-window stretches: 2012-11-15 to 2013-05-21 (best t=-3.17). alpha passing-window stretches: 2026-02-04 to 2026-08-05 (best t=-3.15).

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #137: MaxRet

Meaning / matched source labels. MaxRet — Maximum return over month. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [MaxRet]. Maximum of daily returns (ret) over the previous month

Ranking evidence. Tier D; latest ledger row 19; all recorded rows for this name: 19. Run date: 2026-10-23. Author: Chenyang Sheng. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | Historical SPY constituents |
| Reference / project | Bali, Cakici and Whitelaw (2011), Maximum Daily Return |
| Data and construction inputs | Daily adjusted equity close prices; historical SPY ETF constituent membership |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    avg = values.expanding(min_periods=126).mean()
    sd = values.expanding(min_periods=126).std()
    positions = ((values - avg) / sd.where(sd > 0)).clip(-2, 2)
    return positions.where(values.notna()) |
| Recorded sessions | 4207 |
| Full IC / return / alpha t | -1.063 / -1.264 / -0.208 |
| Best-six-month IC / return / alpha t | -2.677 / 2.690 / -3.230 |
| Largest correlation | -0.028 (technical_mom_season_short) |
| Sharpe / target buy-and-hold Sharpe | 0.310 / 0.840 |
| Recorded V3 screens passed | 46057 [unparsed source value; verify cell formatting] |
| Backtest link | No completed backtest link recorded |

Recorded compute return expression. return signal.reindex(membership.index, method="ffill").where(membership)

Source test notes and limitations. v2 time-series adaptation. Monthly maximum daily stock return, negative orientation, historical point-in-time SPY membership. Own-history expanding z-score positions, minimum 126 observations, clipped to [-2, 2]. IC and return tests failed; alpha and copy tests passed. IC sessions=4332; return sessions=4207; alpha/copy sessions=4203. No backtest required; Sharpe ratios are before costs.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #138: fundamental_sales_growth_minus_inventory_growth

Meaning / matched source labels. GrSaleToGrInv — Sales growth over inventory growth. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [GrSaleToGrInv]. Percentage growth in sales (sale) relative to average sales of t-1 and t-2, minus percentage growth in inventory (invt) relative to average inventory of t-1 and t-2. Both growth terms are calculated relative to t-1 only if t-2 is missing.

Ranking evidence. Tier D; latest ledger row 42; all recorded rows for this name: 42. Run date: 2026-10-26. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Abarbanell & Bushee 1998, OpenAP #124 GrSaleToGrInv |
| Data and construction inputs | SPY ETF-constituents universe history; Morningstar Fundamental month-end universe snapshots (latest daily snapshot at or before each formation): financial_statements.period_ending_date, income_statement.total_revenue, balance_sheet.inventory (twelve_months, with the statements' period_ending_date); SPY daily bars for the session calendar |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4334 |
| Full IC / return / alpha t | -0.476 / -1.301 / -1.071 |
| Best-six-month IC / return / alpha t | -2.511 / 3.416 / 3.071 |
| Largest correlation | -0.016 (technical_illiquidity) |
| Sharpe / target buy-and-hold Sharpe | 0.310 / 0.870 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. GrSaleToGrInv, Abarbanell and Bushee (1998), OpenAP #124: sales growth minus inventory growth, each relative to the; average of the values 12 and 24 months earlier on the monthly panel of annual accounts; where that is missing (or its; base is 0), the same growths relative to the value 12 months earlier, as OpenAP's GrSaleToGrInv.py builds it (missing; inventory is not replaced). As in OpenAP's m_aCompustat, a fiscal year's accounts are used from six months after its; end month, for twelve [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-10-26. Rule: the list's decile rule (long the top tenth, short the bottom tenth of the signed percentile rank among the session's SPY constituents); OpenAP sign +1. Morningstar has no inventory for 24.7% of 14,572 fiscal years; missing inventory is not replaced, as in GrSaleToGrInv.py, so those firms are left out. Timing as OpenAP's m_aCompustat (lags are the panel's values 12 and 24 months earlier); point in time from Morningstar month-end snapshots, each fiscal year as first seen. Held 363 targets a session; results from 2009-07. 3/4: the IC row failed (full-period -0.476, best 6-month -2.511); return and alpha passed only through best 6-month windows (3.416, 3.071), opposite to their full-period signs (-1.301, -1.071). The positions lost money, so the Sharpe ratio is for the reversed direction, before costs. Turnover 0.4% a session. Not 4/4, so no backtest.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #139: fundamental_equity_duration

Meaning / matched source labels. EquityDuration — Equity Duration. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [EquityDuration]. see code

Ranking evidence. Tier D; latest ledger row 146; all recorded rows for this name: 146. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Dechow, Sloan & Soliman 2004, OpenAP #64 EquityDuration |
| Data and construction inputs | Morningstar annual (twelve_months): common_stock_equity, net_income, net_income_discontinuous_operations, total_revenue, total_assets; Morningstar snapshot: market cap; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | 1.876 / -0.360 / -1.325 |
| Best-six-month IC / return / alpha t | 3.113 / 4.145 / 3.068 |
| Largest correlation | 0.534 (sales_to_price) |
| Sharpe / target buy-and-hold Sharpe | 0.090 / 0.860 |
| Recorded V3 screens passed | 4 |
| Backtest link | https://www.quantconnect.cloud/backtest/a7362177229ebf902d69e12f256b14ec/?theme=chrome |

Recorded compute annotations. EquityDuration, Dechow, Sloan and Soliman (2004), OpenAP #64: Macaulay duration of equity from a 10-year forecast of cash; distributions (ROE autocorrelation 0.57, cost of equity 0.12, sales-growth autocorrelation 0.24, long-run growth 0.06) plus a; terminal term, over market value at the fiscal year's end, as OpenAP's EquityDuration.py. The previous fiscal year is the value 12; months earlier on the monthly panel (OpenAP: the previous annual row). Morningstar (twelve_months): [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign -1. Run: 17 June formations with values, from 2010-07-01, median 484 constituents with a value (min 429); the copy check covered 4,108 sessions. Look-ahead check passed (window ending 2012-06-06). 4/4: all four rows, the IC, return and alpha rows only through best 6-month windows and in mixed directions (IC 3.11 in 2011, return 4.14 in 2016-17 and -3.36 in 2019-20, alpha 3.07 in 2023-24; full-period t 1.876, -0.36, -1.325), copy check 0.534 with sales_to_price. Code re-read against OpenAP EquityDuration.py: same parameters and steps, the previous fiscal year [Middle narrative abridged; full source notes in CSV.] -03-08 (4.14) and 2019-09-13 to 2020-03-18 (-3.36); alpha 2023-08-14 to 2024-02-22 (3.07). Sub-period return t -0.098, -0.420, -0.021. Balance: long 10.1%, short 9.9%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. All four rows passed: pass-gate diagnostics in the report; saved and backtested on Ringo's ask (Nov 11), from a rerun with data one session longer and the shared dataset regenerated Nov 11 (39 factors). Saved as 20261111-173556 (traded the other way). Backtest a7362177229ebf902d69e12f256b14ec in project 38962264, save 20261111-173556 (named in its first log line): Sharpe ratio after costs 0.056 vs buy-and-hold of the targets 0.841 over the same 4053 sessions (reported only: V3 no longer requires beating buy-and-hold). LEAN statistics: net profit 0.788%, drawdown 3.3%, 33438 trades. Public link in column W (made public Nov 11).

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #140: price_realized_volatility_1m

Meaning / matched source labels. RealizedVol — Realized (Total) Volatility. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [RealizedVol]. Standard deviation of residuals from CAPM regressions using the past month of daily data.  Value weighted

Ranking evidence. Tier D; latest ledger row 168; all recorded rows for this name: 168. Run date: 2026-11-12. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Ang et al. 2006, OpenAP #104 RealizedVol |
| Data and construction inputs | QC US Equities daily bars of SPY's constituents (adjusted closes); QC FamaFrench daily factors (marketexcessreturn, smb, hml, riskfreerate); SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4346 |
| Full IC / return / alpha t | 0.124 / -1.379 / 0.772 |
| Best-six-month IC / return / alpha t | 2.465 / 3.122 / 2.649 |
| Largest correlation | -0.953 (volatility_21d) |
| Sharpe / target buy-and-hold Sharpe | 0.330 / 0.870 |
| Recorded V3 screens passed | 1 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. RealizedVol, Ang et al. (2006) / Bali, Engle and Murray (2015), OpenAP #104: the standard deviation of daily excess returns in month t, with at least; 15 days, as OpenAP's ZZ0_RealizedVol_IdioVol3F_ReturnSkew3F.py (daily CRSP return minus rf, on mktrf, smb and hml with an intercept;; std with one degree of freedom, skewness as polars'). QC adjusted daily closes from 2009-04 and QC's FamaFrench daily factors.; Common construction (batch 10, daily signals): SPY's constituents from the [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-12, batch 10 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 1, start month 6, sign -1. Run: daily bars for 907 symbols, 4439 sessions, in 39 s. 150920 stock-months with 15 or more days. 208 formations with values, from 2009-08-01; constituents with a value per formation: median 502, min 495; total time 56 s. Look-ahead check passed with the template's Nov 12 check (window ending 2025-11-12, a year before the factor's last value), copied into 38962264 on Ringo's ask. 1/4: IC failed; return through its best 6-month window (3.122); alpha failed; copy check failed (-0.953 with volatility_21d). IC 0.124 (best 2.465), return -1.379 (best 3.122), alpha 0.772 (best 2.649). Windows: IC: none | Return series: 2015-02-24 to 2015-08-21, best t-stat 3.12 | Alpha: none. Sub-period return t -0.649, -0.264, -1.290. Balance: long 10.1%, short 9.9%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #141: technical_52_week_high_ratio

Meaning / matched source labels. High52 — 52 week high. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [High52]. Price (abs(prc)/cfacpr) divided by the maximum price over the previous 12 months.

Ranking evidence. Tier D; latest ledger row 30; all recorded rows for this name: 30. Run date: 2026-10-26. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | George & Hwang 2004, OpenAP #130 High52 |
| Data and construction inputs | SPY ETF-constituents universe history; split-adjusted daily closes (qb.history, daily, DataNormalizationMode.SPLIT_ADJUSTED) |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4334 |
| Full IC / return / alpha t | -0.447 / -1.388 / 0.384 |
| Best-six-month IC / return / alpha t | -2.808 / -2.972 / -3.469 |
| Largest correlation | 0.023 (technical_mom_12m) |
| Sharpe / target buy-and-hold Sharpe | 0.330 / 0.870 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. High52, George and Hwang (2004), OpenAP #130: each stock's month-end price over its highest daily price in the 12 months; ending with the current month, as OpenAP's High52.py builds it: prices split-adjusted only (prc/cfacpr), the month's; last price over the largest of the monthly maximum prices of months t-11 to t (months without a price are skipped).; Formed at the close of each month's last session and carried forward; the current month isn't over, so it isn't; formed. Value: the signal [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-10-26. Rule: the list's decile rule (long the top tenth, short the bottom tenth of the signed percentile rank among the session's SPY constituents); OpenAP sign +1. Prices split-adjusted only, as OpenAP's prc/cfacpr. Held 501 targets a session; results from 2009-07. 2/4: only the alpha row (through its best 6-month window, -3.469) and the copy check passed; full-period t-stats -0.447, -1.388, 0.384. The positions lost money, so the Sharpe ratio is for the reversed direction, before costs. Turnover 2.4% a session. Not 4/4, so no backtest.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #142: earnings_announcement_premium_spy

Meaning. Exposure around corporate earnings announcement dates, testing an event-timing premium rather than the earnings-surprise magnitude.

Ranking evidence. Tier D; latest ledger row 78; all recorded rows for this name: 77, 78. Run date: 2026-11-09. Author: Zifan Zhang. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Frazzini, A. and Lamont, O. (2007), The Earnings Announcement Premium and Trading Volume, NBER Working Paper 13090 |
| Data and construction inputs | SPY's ETF-constituents universe history; point-in-time Morningstar Fundamental month-end snapshots (earning report file dates) |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The value's sign: long the expected announcers, short the rest
    return np.sign(values) |
| Recorded sessions | 4344 |
| Full IC / return / alpha t | -1.955 / -1.403 / 0.846 |
| Best-six-month IC / return / alpha t | -2.899 / -3.846 / -3.757 |
| Largest correlation | -0.408 (faber_10_month_sma_sector_etfs) |
| Sharpe / target buy-and-hold Sharpe | 0.340 / 0.850 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. The targets: SPY's constituents on each date. Each universe row lists the members of the; session before its stamp, which is when they're known; stamp it at that session itself.; Formations: each month's last SPY session, except the latest, whose month isn't over.; A formation is known at its session's close: stamp it at the midnight after.; The latest Morningstar snapshot at or before each formation stamp, for the constituents; The calendar months in which each symbol filed an earnings report, [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude Code run 5. CORRECTION of #76: off-by-one, held the month after the expected announcement month instead of the announcement month

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #143: fundamental_convertible_debt

Meaning / matched source labels. ConvDebt — Convertible debt indicator. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [ConvDebt]. Binary variable equal to 1 if deferred charges (dc) greater than 0 or common shares reserved for convertible debt (cshrc) greater than 0.

Ranking evidence. Tier D; latest ledger row 157; all recorded rows for this name: 157. Run date: 2026-11-12. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Valta 2016, OpenAP #58 ConvDebt |
| Data and construction inputs | Morningstar annual (twelve_months): convertible_loans_total, total_assets, net_income; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | # Discrete signal: OpenAP's sort is long the largest category and short the smallest, equally weighted legs; the positions are
# set in compute, so the values are the positions
rule = None |
| Recorded sessions | 4346 |
| Full IC / return / alpha t | -1.204 / -1.519 / -1.203 |
| Best-six-month IC / return / alpha t | -3.329 / -3.066 / 3.221 |
| Largest correlation | 0.401 (sales_to_price) |
| Sharpe / target buy-and-hold Sharpe | 0.370 / 0.860 |
| Recorded V3 screens passed | 4 |
| Backtest link | https://www.quantconnect.cloud/backtest/70182e1a7b9e50bf03a37d2e9a0c5ddb/?theme=chrome |

Recorded compute annotations. ConvDebt, Valta (2016), OpenAP #58: 1 if the firm has convertible debt (dc not zero), else 0, as OpenAP's ConvDebt.py. dc from; Morningstar's convertible_loans_total, zero-filled as in OpenAP's m_aCompustat. OpenAP also sets 1 when common shares reserved for; conversion (cshrc) are not zero; Morningstar has no such field. Discrete, sign -1: long the stocks without convertible debt, short; those with it, equal weight within each leg.; Common construction (batches 9-10): SPY's constituents from [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-12, batch 10 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: OpenAP's discrete sort (long the largest category, short the smallest, equal-weighted legs; positions set in compute, rule = None). Formation: SignalDoc portfolio period 1, start month 6, sign -1. Adaptations (code comments): dc from Morningstar's convertible_loans_total, zero-filled; no cshrc in Morningstar. The short leg (stocks with convertible debt) is small: 4.3% of names on average, and in 2010 IP carried -219 position units (about -20 for short names in later years), so single names drive the result. Run: 221 month-end snapshots, 155304 rows, in 33 s. 12808 fiscal years. 208 formations with both legs, from 2009-08-01; constituents with a value per [Middle narrative abridged; full source notes in CSV.] 9, -1.431 without the top 0.1% of days (5 days); positive in 4 of 18 calendar years; long leg t 3.536, short leg t -3.58; t without Paramount (VIAC) rows -1.519 (0 rows); largest annual contribution by target +0.0022 (FTI), smallest -0.0198 (IP). Sharpe ratios before costs. All four rows passed: saved and backtested on Ringo's ask (Nov 12), from a rerun on Nov 12; the rerun printed the same tests table as this row. Saved as 20261112-213500 (traded the other way, as the full-period mean return was negative). Backtest 70182e1a7b9e50bf03a37d2e9a0c5ddb in project 38962264, save 20261112-213500 (named in its first log line): Sharpe ratio after costs 0.436 vs buy-and-hold of the targets 0.832 over the same 4284 sessions (reported only: V3 no longer requires beating buy-and-hold). LEAN statistics: net profit 75.529%, drawdown 14.4%, 255303 trades. Public link in column W once it is made public.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #144: fundamental_return_on_equity

Meaning / matched source labels. RoE — net income / book equity. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [RoE]. Net income (ni) over book value of equity (ceq). Exclude if price less than 5.

Ranking evidence. Tier D; latest ledger row 109; all recorded rows for this name: 109. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Haugen & Baker 1996, OpenAP #59 RoE |
| Data and construction inputs | Morningstar annual (twelve_months): net_income, common_stock_equity, total_assets; Morningstar snapshot: raw price; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | -0.508 / -0.052 / -1.542 |
| Best-six-month IC / return / alpha t | -2.426 / -3.440 / -3.289 |
| Largest correlation | 0.600 (operating_profitability_rd_adjusted) |
| Sharpe / target buy-and-hold Sharpe | 0.010 / 0.860 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. RoE, Haugen and Baker (1996), OpenAP #59: net income over book equity, as OpenAP's RoE.py. SignalDoc filter abs(prc) > 5.; Morningstar (twelve_months): net_income, common_stock_equity.; Common construction (batch 9): SPY's constituents from the ETF-constituents listing (stamps kept; members from the listing, as; some rows lack weights); Morningstar month-end snapshots, each fiscal year or quarter used as first seen and only from then;; annual figures as OpenAP's m_aCompustat (from six months [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: deciles (top tenth long, bottom tenth short). Formation: SignalDoc portfolio period 12, start month 6, sign +1. Run: 17 June formations with values, from 2010-07-01, median 488 constituents with a value (min 434). Look-ahead check passed (window ending 2012-06-06). 3/4: return and alpha rows through 6-month windows (return windows mixed), copy check; IC row failed (best -2.426). IC -0.508 (best -2.426), return -0.052 (best -3.44), alpha -1.542 (best -3.289); copy check 0.600 (operating_profitability_rd_adjusted). Windows: IC none; return 2011-02-08 to 2011-08-23 (3.37) and 2025-06-16 to 2026-02-04 (-3.44); alpha 2024-10-31 to 2025-12-15 (-3.29). Sub-period return t 0.400, 0.396, -0.924. Balance: long 10.2%, short 9.7%. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #145: fundamental_accruals_book_to_market

Meaning / matched source labels. AccrualsBM — Book-to-market and accruals. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [AccrualsBM]. Binary variable equal to 1 if stock is in the highest Accrual quintile and the lowest BM quintile, and equal to 0 if stock is in the lowest Accrual quintile and the highest BM quintile. Exclude if book equity (ceq) is negative.

Ranking evidence. Tier D; latest ledger row 129; all recorded rows for this name: 129. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Bartov & Kim 2004, OpenAP #42 AccrualsBM |
| Data and construction inputs | Morningstar annual (twelve_months): common_stock_equity, current_assets, cash_cash_equivalents_and_marketable_securities, current_liabilities, current_debt_and_capital_lease_obligation, income_tax_payable, total_assets, net_income; Morningstar snapshot: market cap; month-end snapshots through qb.add_universe; SPY's ETF-constituents listing; SPY's daily bars for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | # Discrete signal: OpenAP's sort is long the largest category and short the smallest, equally weighted legs; the positions are
# set in compute, so the values are the positions
rule = None |
| Recorded sessions | 4114 |
| Full IC / return / alpha t | -0.778 / -1.390 / -1.706 |
| Best-six-month IC / return / alpha t | 2.705 / -3.658 / -2.880 |
| Largest correlation | -0.455 (intangible_return_bm) |
| Sharpe / target buy-and-hold Sharpe | 0.340 / 0.770 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. AccrualsBM, Bartov and Kim (2004), OpenAP #42: 1 for the top quintile of log(ceq / market value) and bottom quintile of accruals,; 0 for the bottom book-to-market quintile and top accruals quintile, missing otherwise and when ceq < 0, accruals = ((act -; l12.act) - (che - l12.che) - ((lct - l12.lct) - (dlc - l12.dlc) - (txp - l12.txp))) / average at, as OpenAP's AccrualsBM.py; (quintiles among each month's SPY constituents). Morningstar (twelve_months): common_stock_equity, current_assets,; [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 9 (V3, project 38962264; OpenAP list, SignalDoc.csv formation per Ringo's Nov 10 choice). Rule: OpenAP's discrete sort (long the largest category, short the smallest, equal-weighted legs; positions set in compute, rule = None). Formation: SignalDoc portfolio period 12, start month 6, sign +1. Discrete (1/0) signal: the corner intersections of book-to-market and accrual quintiles among each month's constituents, so a formation holds about 19 stocks. Run: 17 June formations with both legs, from 2010-07-01, median 19 constituents with a value (long 26.6%, short 73.4% of them on average); 17 targets held a session on average. Look-ahead check passed (window ending 2012-06-06). 2/4: return row through 6-month windows (mixed directions), copy check. IC -0.778 (best 2.705), return -1.39 (best -3.658), alpha -1.706 (best -2.88); copy check -0.455 (intangible_return_bm). Windows: IC none; return 2014-06-16 to 2015-01-28 (-3.66), 2019-09-13 to 2020-03-18 (-3.61), 2023-12-15 to 2024-07-15 (-3.42) and 2025-07-29 to 2026-03-30 (3.33); alpha none. Sub-period return t -0.887, -0.977, -0.527. Balance: long 25.6%, short 74.4% of positions. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #146: basu_earnings_yield_spy

Meaning / matched source labels. EP — Earnings-to-Price Ratio; Investment — Investment to revenue; Price — Price. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [EP]. ib / lag(market value of equity, 6 months).  NYSE stocks only.  Exclude if EP < 0.  Lag simulates the Dec 31 market equity used in original paper

Original source definition [Investment]. Ratio of capital investment (capx) to revenue (revt) divided by the firm-specific 36-month rolling mean of that ratio. Exclude if revenue less than \$10m.

Original source definition [Price]. Log of absolute value of price (prc).

Ranking evidence. Tier D; latest ledger row 71; all recorded rows for this name: 71. Run date: 2026-11-08. Author: Zifan Zhang. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Basu (1977), Investment Performance of Common Stocks in Relation to Their Price-Earnings Ratios: A Test of the Efficient Market Hypothesis, Journal of Finance 32(3), 663-682 |
| Data and construction inputs | SPY's ETF-constituents universe history; point-in-time Morningstar Fundamental month-end snapshots (annual income and share count); the constituents' daily raw closes |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The value's sign: long the high earnings-yield half, short the low half
    return np.sign(values) |
| Recorded sessions | 4344 |
| Full IC / return / alpha t | 0.400 / -0.209 / -2.001 |
| Best-six-month IC / return / alpha t | 2.754 / -3.363 / -2.838 |
| Largest correlation | 0.714 (sales_to_price) |
| Sharpe / target buy-and-hold Sharpe | 0.050 / 0.860 |
| Recorded V3 screens passed | 1 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. The targets: SPY's constituents on each date. Each universe row lists the members of the; session before its stamp, which is when they're known; stamp it at that session itself.; Formations: each month's last SPY session, except the latest, whose month isn't over.; A formation is known at its session's close: stamp it at the midnight after.; The latest Morningstar snapshot at or before each formation stamp, for the constituents; Each fiscal year as first seen, with the income statement's and [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude Code run 1. Basu's earnings yield: annual income to common stockholders over market capitalization at the fiscal year's end (the fiscal year's share count times its last close), as first seen, used from four months after the fiscal year's end month for twelve months, the latest fiscal year winning; negative income gets no value, as in the source's sample; value ranked among that session's constituents minus 0.5, rule the value's sign. No look-ahead on the first run. The copy check fails (0.714 with the dataset's sales_to_price); only the return series passes, through its best 6-month window (-3.363); the IC and alpha rows do not.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #147: fundamental_intangible_return_bm

Meaning / matched source labels. BM — Book to market, original (Stattman 1980); IntanBM — Intangible return using BM; IntanCFP — Intangible return using CFtoP; IntanEP — Intangible return using EP; IntanSP — Intangible return using Sale2P. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [BM]. Log of tangible book equity (ceqt) over market equity matched at FYE

Original source definition [IntanBM]. In each month, run a cross-sectional regression of a firm's five-year stock return on 5 year lagged log BM (book equity (ceq)/market value of equity) and a constructed regressor that is the change in log BM from 5 years ago to today plus the five-year stock return. The residual from that regression is IntanBM.

Original source definition [IntanCFP]. In each month, run a cross-sectional regression of a firm's five-year stock return on the 5 year lagged log CFP, where CFP = (income before extraordinary items (ib) plus depreciation (dp))/market value of equity, and a constructed regressor that is the change in log CFP from 5 years ago to today plus the five-year stock return. The residual from that regression is IntanCFP.

Original source definition [IntanEP]. In each month, run a cross-sectional regression of a firm's five-year stock return on the 5 year lagged log EP, where EP = income before extraordinary items (ib)/market value of equity, and a constructed regressor that is the change in log EP from 5 years ago to today plus the five-year stock return. The residual from that regression is IntanEP.

Original source definition [IntanSP]. In each month, run a cross-sectional regression of a firm's five-year stock return on 5 year lagged log SP (sales (sale)/market value of equity) and a constructed regressor that is the change in log SP from 5 years ago to today plus the five-year stock return. The residual from that regression is IntanSP.

Ranking evidence. Tier D; latest ledger row 52; all recorded rows for this name: 52. Run date: 2026-10-28. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Daniel & Titman 2006, OpenAP #73 IntanBM |
| Data and construction inputs | SPY ETF-constituents universe; Morningstar Fundamental month-end snapshots: balance_sheet.common_stock_equity (twelve_months), period_ending_date, market_cap, price; adjusted daily closes of the constituents from 2003-12; SPY daily bars for the formation dates |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The list's rule, deciles for every entry: long the top tenth, short the bottom tenth
    return pd.DataFrame(np.select([values > 0.4, values <= -0.4], [1.0, -1.0], 0.0), index=values.index, columns=values.columns).where(values.notna()) |
| Recorded sessions | 4335 |
| Full IC / return / alpha t | 1.965 / -1.016 / -2.147 |
| Best-six-month IC / return / alpha t | 3.533 / -3.698 / -3.979 |
| Largest correlation | -0.026 (technical_mom_12m_off_season) |
| Sharpe / target buy-and-hold Sharpe | 0.250 / 0.850 |
| Recorded V3 screens passed | 4 |
| Backtest link | https://www.quantconnect.cloud/backtest/088f18676505180866956653cedcf89d/?theme=chrome |

Recorded compute annotations. IntanBM, Daniel and Titman (2006), OpenAP #73: the intangible return using book-to-market. Each month, regress the; stocks' 60-month return on their log book-to-market 60 months earlier and on the 60-month change in log book-to-market; plus the 60-month return; the residual is IntanBM, as OpenAP's ZZ1_IntanBM_IntanSP_IntanCFP_IntanEP.py builds it. Log; book-to-market is log(ceq / mve), missing where the ratio isn't positive, and both 60-month-old values must exist.; Adaptations: the [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-10-27/28. Rule: the list's decile rule (long the top tenth, short the bottom tenth of the signed percentile rank among the session's SPY constituents); OpenAP sign -1. Monthly cross-sectional OLS (with intercept) of the 60-month return on lagged log BM and (log BM change + 60-month return), as ZZ1_IntanBM_IntanSP_IntanCFP_IntanEP.py; adaptations: the cross-section is the formation session's SPY constituents (OpenAP: every CRSP stock), and the 60-month return is trimmed at that month's 1st/99th percentiles instead of over the whole panel (which would use later data). 206 monthly regressions, median 428 stocks; average slopes 0.212 (lagged log BM) and 0.775 (change plus return). Book equity from Morningstar common_stock_equity (15,755 fiscal years, at or below 0 in 4.0%: no [Middle narrative abridged; full source notes in CSV.] h sides on every session. Pass gate re-read: no look-ahead (snapshots stamped at or before each formation, closes through the formation session, per-month trimming), NY stamps, session's own members, own-values rule, only research.spy/start/end, no filtering beyond the source. The positions lost money, so the Sharpe ratio is for the reversed direction, before costs (0.25 vs 0.85: behind buy-and-hold, so the backtest is expected to fail; see claude/test-checks.md section 3). Turnover 0.8% a session. Saved as 20261028-150828 (traded the other way). Backtest 088f18676505180866956653cedcf89d in project 38344225, save 20261028-150828 (named in its first log line): Sharpe ratio after costs 0.247 vs buy-and-hold of the targets 0.816 over the same 4273 sessions, so the fifth test FAILS. LEAN statistics: net profit 5.391%, drawdown 3.1%, 42595 trades. Public link in column W (made public Oct 29).

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #148: ohlson_oscore_spy

Meaning / matched source labels. OScore — O Score. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [OScore]. OScore = -1.32 - .407*log(at/GNP deflator) + 6.03*(lt/at) - 1.43*( (act - lct)/at) + .076*(lct/act) - 1.72*I(lt > at) - 2.37*(ib/at) - 1.83*(fopt/lt) + .285*(ib + ib$_{t-12}$ + ib$_{t-24}$ < 0) -  .521*( (ib - ib$_{t-12}$)/(abs(ib) + .abs(ib$_{t-12}$)) ). fopt = oancf if fopt is missing.  Exclude Exclude if SIC code between 3999 and 4999, or greater than 5999. Exclude if price less than 5.  Then exclude if OScore is in bottom quintile of OScore (original paper shows non-monotonic returns, as does our replication)

Ranking evidence. Tier D; latest ledger row 75; all recorded rows for this name: 75. Run date: 2026-11-09. Author: Zifan Zhang. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Dichev (1998), Is the Risk of Bankruptcy a Systematic Risk?, Journal of Finance 53(3), 1131-1147, with the O-score of Ohlson (1980), Financial Ratios and the Probabilistic Prediction of Bankruptcy, Journal of Accounting Research 18(1), 109-131 |
| Data and construction inputs | SPY's ETF-constituents universe history; point-in-time Morningstar Fundamental month-end snapshots, annual balance sheet (total assets, total liabilities, current assets, current liabilities) and income statement (net income, pretax income) |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The value's sign: long the low-O-score half, short the high-O-score half
    return np.sign(values) |
| Recorded sessions | 4344 |
| Full IC / return / alpha t | -1.618 / -0.969 / -2.576 |
| Best-six-month IC / return / alpha t | -3.228 / -2.499 / -3.534 |
| Largest correlation | 0.319 (volatility_21d) |
| Sharpe / target buy-and-hold Sharpe | 0.230 / 0.860 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. The targets: SPY's constituents on each date. Each universe row lists the members of the; session before its stamp, which is when they're known; stamp it at that session itself.; Formations: each month's last SPY session, except the latest, whose month isn't over.; A formation is known at its session's close: stamp it at the midnight after.; The latest Morningstar snapshot at or before each formation stamp, for the constituents; Each fiscal year as first seen, with the income statement's and [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude Code run 3. zifan-list-2 #3. Ohlson's (1980) O-score (as in Dichev 1998): -1.32 - 0.407*SIZE + 6.03*TLTA - 1.43*WCTA + 0.0757*CLCA - 2.37*NITA - 1.83*FUTL + 0.285*INTWO - 1.72*OENEG - 0.521*CHIN, value its negative (more bankruptcy risk earns less), ranked among that session's constituents minus 0.5; rule: zifan-list-2's rank-sign rule. Exception: FUTL uses pretax income for funds from operations. SIZE is log(total assets) undeflated, since the deflator is a constant on each date. Annual statements as first seen, used from four months after the fiscal year's end month for twelve months, the latest fiscal year winning. No look-ahead. The return series fails; the IC and alpha pass only in their best 6-month windows and the copy check passes, so the factor does not pass.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Stock factors and stock-selection implementations #Unranked: BetaFP

Meaning / matched source labels. BetaFP — Frazzini-Pedersen Beta. The recorded QC computation below is the actual test, which may differ from the source definition.

Original source definition [BetaFP]. Using daily data, call tempRi the sum of today's return and the past 2 days, call tempRm the sum of today's mkt return and the past 2 days mkt return.  Regress return on tempRi and tempRm using past 5 years of data, with a minimum of 3 years.  BetaFP is the square root of the r square from this regression times the ratio of the idiosyncratic stock vol and the market vol.

Ranking evidence. Tier U; latest ledger row 194; all recorded rows for this name: 17, 194. Run date: 2026-11-19. Author: Ruiming Li. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | all applicable historical SPY constituents; point-in-time membership |
| Reference / project | https://raw.githubusercontent.com/OpenSourceAP/CrossSection/master/Signals/pyCode/Predictors/ZZ2_BetaFP.py ; Frazzini and Pedersen(2014), currentPythonversion; Excelrow23 |
| Data and construction inputs | QC FamaFrench object market_excess_return/risk_free_rate decimal with actual time/end_time/is_estimate contract; daily ADJUSTED stock closes; no fill-forward; historical SPY membership and session calendar |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # Source-positive direction fixed before outputs. Sign timing can be almost always long.
    return np.sign(values) |
| Recorded sessions | 4351 |
| Full IC / return / alpha t | -0.431 / 3.565 / Not recorded |
| Best-six-month IC / return / alpha t | -2.705 / 3.275 / Not recorded |
| Largest correlation | 0.884 (faber_10_month_sma_sector_etfs) |
| Sharpe / target buy-and-hold Sharpe | 0.860 / 0.860 |
| Recorded V3 screens passed | 1/4 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Frazzini & Pedersen (2014), literal archived current Python; predeclared 1260/min500 version.; Membership is inclusion in the supplied listing; a missing weight is not an exit.; V3: the supplied membership timestamp is when the preceding session is known.; Fixed documented provider-history boundary. No future-dependent last-valid-date filter.; Official inspector: EndTime is observation date + one calendar day, Eastern.; Fail explicitly on a contract mismatch instead of guessing a timestamp [Abridged; full specification in companion CSV.]

Source test notes and limitations. Run 3. V3 retest of historical Run 2; original factor definition, parameters and rule preserved. Membership timing, callable API, non-fill-forward history and documented snapshot availability corrected for V3. Original: /Users/liruiming/Documents/ChatGPT/4511/factor-finder/runs/run-2-betafp-factor-cell.py Membership coverage correction: use actual constituent listings even where weight is missing, as documented in team ledger #89 (10,948 rows on 22 stamps). Known-at timestamps, original formula, targets, parameters and rule retained. Coverage diagnostics are printed for each compute window. Entirely empty factor timestamps are dropped by V3 and do not clear its prior held row. V3; look-ahead=passed (cutoff 2025-11-19). Prior record: {"ledger_number": "16", "local_result": "/Users/liruiming/Documents/ChatGPT/4511/factor-finder/runs/run-2-betafp-result.json", "run": 2, "sheet": "Sheet1", "sheet_row": 17, "spreadsheet_id": "14d5DtGH_zGNoRmdJDzRYuLM-0WTnOoAJ91GGHK0H4kU", "template_version": "v2"}. ic passing-window stretches: none. return passing-window stretches: 2010-08-27 to 2011-02-25 (best t=3.02); 2012-11-15 to 2013-05-21 (best t=3.28); 2017-07-27 to 2018-01-26 (best t=3.17); 2020-10-28 to 2021-05-04 (best t=3.21). alpha passing-window stretches: none.

Interpretation. Missing full-period return or alpha evidence prevents a comparable rank. Obtain the omitted statistics rather than inserting zeros.

## Appendix B — ETF, calendar and cross-asset strategies #1: speculative_pressure_commodity_etfs

Meaning. Commodity positioning signal: annual-average noncommercial net long share from released CFTC reports, standardized across commodities and traded through ETFs.

Original source definition [SP]. Ratio of annual sales (sale) to market value of equity.

Ranking evidence. Tier A; latest ledger row 67; all recorded rows for this name: 67. Run date: 2026-11-05. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | 12 commodity ETFs (GLD, SLV, USO, UNG, UGA, CPER, PPLT, PALL, CORN, WEAT, SOYB, CANE) |
| Reference / project | Fan, Fernandez-Perez, Fuertes & Miffre 2020, Speculative Pressure, Journal of Futures Markets 40(4) (commodity portfolio) |
| Data and construction inputs | CFTCLegacy noncommerciallong and noncommercialshort for markets 088691, 084691, 067651, 023651, 111659, 085692, 076651, 075651, 002602, 001602, 005602, 080732 (from 1997-12; QC stamps each report at its release, Friday 15:30 NY); daily closes of the 12 ETFs; SPY's exchange calendar for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | # The paper's weights are the values, so the values are the positions
rule = None |
| Recorded sessions | 5161 |
| Full IC / return / alpha t | 1.857 / 3.665 / 3.387 |
| Best-six-month IC / return / alpha t | 3.166 / 3.325 / 3.653 |
| Largest correlation | 0.116 (volume_sd_36m) |
| Sharpe / target buy-and-hold Sharpe | 0.810 / 0.100 |
| Recorded V3 screens passed | 4 |
| Backtest link | https://www.quantconnect.cloud/backtest/47de702210908aceb72a9a15d23bda6b/?theme=chrome |

Recorded compute annotations. Fan, Fernandez-Perez, Fuertes and Miffre (2020), "Speculative Pressure", Journal of Futures Markets 40(4), commodity portfolio:; SP = the average over the past 52 weeks of (L - S) / (L + S), with L and S the non-commercial (speculator) long and short open; interest in the CFTC's legacy Commitments of Traders report. Each month end the SP values are standardized across the commodities,; z = (SP - mean) / standard deviation, and weighted z / sum|z| (50% long, 50% short), held for a month. [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-05, batch 6 (V3, project 38962264). Rule: the source's: cross-sectional z-score of SP, weights z / sum|z| (50% long, 50% short), rebalanced monthly; the value is N x z / sum|z| and is the position (rule = None). SP = the mean of (L - S)/(L + S), non-commercial, over the reports released in the 364 days to the month's last close (at least 26). Adaptation: 12 commodity ETFs stand in for the source's 43 futures (CFTC codes in the compute comment); Brent (BNO) left out because its CFTC series starts in 2011 with gaps; QC's CFTCLegacy doesn't say whether it is the futures-only or the combined report. 3 ETFs from 2006-04, all 12 from 2011-11. Look-ahead check passed (window ending 2012-06-04). 247 months; held 10 targets a session. 4/4: return (3.665 full, best 3.325) and [Middle narrative abridged; full source notes in CSV.] March-April 2020 oil moves; raw bars not checked). Source, commodities 1993-2018: 4.12% a year, Newey-West t 2.62, Sharpe 0.61; here 10.7% a year, Sharpe 0.81 over 2006-2026. Balance: long 57.1%, short 42.9%; no session without both. Turnover 0.2% a session. Sharpe ratios before costs. Saved and backtested on Ringo's ask (Nov 11), from a rerun with data through Nov 10 and the shared dataset regenerated Nov 11 (39 factors). Saved as 20261111-182154 (positions traded as they are). Backtest 47de702210908aceb72a9a15d23bda6b in project 38962264, save 20261111-182154 (named in its first log line): Sharpe ratio after costs 0.825 vs buy-and-hold of the targets 0.118 over the same 5103 sessions: above buy-and-hold after costs (reported only: V3 no longer requires beating buy-and-hold). LEAN statistics: net profit 386.367%, drawdown 17.5%, 2492 trades. Public link in column W (made public Nov 11).

Interpretation. Positive full-period return and alpha evidence reaches the descriptive threshold. Review costs, dependence, sample provenance and reruns before retention.

## Appendix B — ETF, calendar and cross-asset strategies #2: faber_10_month_sma_sector_etfs

Meaning. Monthly trend following: sector ETFs are invested when their month-end price is above the ten-month moving average.

Ranking evidence. Tier A; latest ledger row 2; all recorded rows for this name: 2. Run date: 2026-10-21. Author: Derek. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | the 11 sector ETFs |
| Reference / project | Faber (2007), A Quantitative Approach to Tactical Asset Allocation, Journal of Wealth Management |
| Data and construction inputs | daily bars of XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY, XLRE, XLC |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # Long when the monthly price is above its 10-month moving average, in cash when below
    return (values > 0).astype(float).where(values.notna()) |
| Recorded sessions | 6803 |
| Full IC / return / alpha t | 0.151 / 3.653 / 2.255 |
| Best-six-month IC / return / alpha t | -3.150 / 3.327 / -3.584 |
| Largest correlation | 0.037 (market_m2_growth_1m) |
| Sharpe / target buy-and-hold Sharpe | 0.700 / 0.600 |
| Recorded V3 screens passed | 4 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. The last session of each month: the next session falls in another month; Each month-end close as a fraction above its 10-month simple moving average of month-end closes

Source test notes and limitations. Claude Code run 11. Faber's timing model on each sector ETF: long when the month-end close is above the 10-month SMA of month-end closes, in cash when below, set at the last session of each month (the source's rule).

Interpretation. Positive full-period return and alpha evidence reaches the descriptive threshold. Review costs, dependence, sample provenance and reruns before retention.

## Appendix B — ETF, calendar and cross-asset strategies #3: commodity_skewness_etfs

Meaning. Cross-sectional commodity strategy based on skewness of historical return distributions.

Ranking evidence. Tier B; latest ledger row 80; all recorded rows for this name: 80. Run date: 2026-11-09. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | 12 commodity ETFs (GLD, SLV, USO, UNG, UGA, CPER, PPLT, PALL, CORN, WEAT, SOYB, CANE) |
| Reference / project | Fernandez-Perez, Frijns, Fuertes & Miffre 2018, The Skewness of Commodity Futures Returns, Journal of Banking & Finance 86 |
| Data and construction inputs | Daily adjusted closes of the 12 ETFs; SPY's exchange calendar for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | # The source's quintile weights are the values, so the values are the positions
rule = None |
| Recorded sessions | 4932 |
| Full IC / return / alpha t | 0.540 / 2.018 / 1.887 |
| Best-six-month IC / return / alpha t | 3.762 / 2.667 / 3.472 |
| Largest correlation | 0.148 (faber_10_month_sma_sector_etfs) |
| Sharpe / target buy-and-hold Sharpe | 0.460 / 0.130 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Fernandez-Perez, Frijns, Fuertes and Miffre (2018), "The Skewness of Commodity Futures Returns", Journal of Banking & Finance 86:; at each month end, each commodity's Pearson moment coefficient of skewness of its daily log returns over the past 12 months; (months t-11 to t), the mean cubed deviation over the cubed standard deviation. The commodities are sorted into quintiles; the; strategy is long the lowest-skewness quintile (Q1) and short the highest (Q5), equally weighted, held one month (R [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-09, batch 7 (V3, project 38962264). Rule: the source's: quintiles on skewness, long the lowest (Q1) and short the highest (Q5), equally weighted, rebalanced monthly (R = 12, H = 1); the value is N x weight and is the position (rule = None). Skewness: Pearson's moment coefficient of daily log returns over months t-11 to t. Adaptations: 12 commodity ETFs stand in for the source's 27 futures; a quintile holds round(N / 5), at least one (2 per leg with 12); a commodity needs a close in each of the 12 months and at least 200 daily returns (my minimum; the source states none). From 2007-03, with 3 to 12 ETFs a month. Look-ahead check passed (window ending 2012-06-06). 236 months; held 10 targets a session. 3/4: IC passed only through its best 6-month window (3.762, 2024-10-24 to 2025-06-04; full 0.54); return failed (2.018, best 2.667); alpha passed only through best windows (3.472, 2024-10-24 to 2025-05-01; also 3.34, 2019-12-24 to 2020-07-22; full 1.887); copy check passed (0.148 with faber_10_month_sma_sector_etfs over 4,927 sessions). Source (27 futures, 1987-2014): 8.01% a year, Newey-West t 3.83, Sharpe 0.78; here 15.3% a year on a book $1 long and $1 short, Sharpe 0.46. Sub-period t 1.327, 1.206, 0.996. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — ETF, calendar and cross-asset strategies #4: vix_futures_roll_vixy

Meaning. VIX futures term-structure/roll signal represented through VIXY; futures versus ETF tracking and roll differ.

Ranking evidence. Tier B; latest ledger row 66; all recorded rows for this name: 66. Run date: 2026-11-05. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | VIXY |
| Reference / project | Simon & Campasano 2014, The VIX Futures Basis: Evidence and Trading Strategies, Journal of Derivatives 21(3) |
| Data and construction inputs | VIXCentralContango (VX) daily curve: f1, f2, frontmonth (from 2010-08-12); VIX index daily closes; SPY's exchange calendar for settlement and business days |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The source's base case: sell when the daily roll is above 0.10 (a value below -0.10), buy when it's below -0.10 (a value above
    # 0.10), hold each trade for 5 business days, and after an exit enter the next trade on a later day the condition holds. Each row's
    # position is held over the next session, so a trade entered at a session's close is held for the 5 sessions after it.
    positions = pd.DataFrame(np.nan, index=values.index, columns=values.columns)
    for column in values.columns:
        state, held, out = 0, 0, []
        for value in values[column].to_numpy():
            if state != 0 and held == 5:
                state, held = 0, 0
               [Abridged; full specification in companion CSV.] |
| Recorded sessions | 3982 |
| Full IC / return / alpha t | -1.476 / 1.654 / 1.834 |
| Best-six-month IC / return / alpha t | -3.129 / 2.664 / -2.557 |
| Largest correlation | 0.234 (faber_10_month_sma_sector_etfs) |
| Sharpe / target buy-and-hold Sharpe | 0.420 / -0.570 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Simon and Campasano (2014), "The VIX Futures Basis: Evidence and Trading Strategies", Journal of Derivatives 21(3). The daily roll; is the VIX futures price minus the VIX, divided by the business days until the contract settles, for the nearest contract that; settles in 10 or more business days. Futures prices: VIX Central's daily curve (F1 is the front contract, its month in; `frontmonth`; F2 the next). Settlement: the Wednesday 30 days before the third Friday of the following month (that [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-05, batch 6 (V3, project 38962264). Rule: the source's base case: short when the daily roll is above 0.10, long when below -0.10, each trade held 5 business days, the next entry from the day after an exit (one trade at a time); the value is minus the roll. Roll = (futures price - VIX close) / business days to settlement, for the nearest contract settling in 10 or more business days (VIX Central's F1, else F2; settlement dates from the CFE rule and SPY's calendar). Adaptation: VIXY stands in for the VIX futures and the unhedged version is tested (the source also reports a mini-S&P-hedged one); trades enter at the next open rather than at 3:00-3:15 pm CST. VIX Central from 2010-08-12, VIXY from 2011-01-04. Look-ahead check passed (window ending 2012-06-04). 4,042 roll days; roll above 0.10 on 33%, below -0.10 on 5%. 2/4: IC passed only through its best 6-month window (-3.129, 2025-08-27 to 2026-03-04; full -1.476); return (1.654, best 2.664) and alpha (1.834, best -2.557) failed; copy check passed (0.234 with faber_10_month_sma_sector_etfs over 3,979 sessions). Balance: long on 7.5%, short on 40.1% of sessions. Turnover 9.4% a session. Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — ETF, calendar and cross-asset strategies #5: stat_arb_sector_etf_residuals

Meaning. Cross-sector statistical arbitrage using residual relative performance after a common-factor adjustment.

Ranking evidence. Tier B; latest ledger row 68; all recorded rows for this name: 68. Run date: 2026-11-05. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | pairs: each Select Sector SPDR constituent (SPY's constituents) against its sector ETF |
| Reference / project | Avellaneda & Lee 2010, Statistical arbitrage in the U.S. equities market, Quantitative Finance 10(7) (ETF strategy) |
| Data and construction inputs | ETF constituents universes (weights) of XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY, XLRE and XLC (from 2009-08); daily closes of their members and of the 11 ETFs |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(pairs):
    # The paper's bands on s (the value is -s): buy to open when s < -1.25, sell to open when s > 1.25, close a long when s > -0.50,
    # close a short when s < 0.75. No new trade, and an open one closed, while kappa is at most 252/30, and a pair starts flat again
    # after a date it isn't listed on (its stock left the ETF).
    order = np.lexsort((pairs.index.get_level_values("time").values, pairs.index.get_level_values("b").map(str).values, pairs.index.get_level_values("a").map(str).values))
    ordered = pairs.iloc[order]
    session_numbers = pd.Index(np.sort(pairs.index.get_level_values("time").unique())).get_indexer(ordered.index.get_level_values("time"))
    keys [Abridged; full specification in companion CSV.] |
| Recorded sessions | 4341 |
| Full IC / return / alpha t | 2.029 / 1.708 / 1.561 |
| Best-six-month IC / return / alpha t | -3.310 / -3.327 / 3.346 |
| Largest correlation | 0.494 (mfi_21d) |
| Sharpe / target buy-and-hold Sharpe | 0.410 / 0.070 |
| Recorded V3 screens passed | 4 |
| Backtest link | https://www.quantconnect.cloud/backtest/05b0bf991dec0863899eda6438809d6f/?theme=chrome |

Recorded compute annotations. Avellaneda and Lee (2010), "Statistical arbitrage in the U.S. equities market", Quantitative Finance 10(7), the ETF strategy.; Pairs: each stock against its sector ETF, here the SPDR sector ETF that holds it on each date (the 11 Select Sector SPDRs'; constituents universes, from mid-2009; a stock in two is paired with the one where its weight is larger), standing in for the; paper's 15 sector ETFs. Each day, over the past 60 sessions of close-to-close returns: regress the stock's returns on the [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-05, batch 6 (V3, project 38962264). Rule: the source's bands on the s-score (the value is -s): buy to open below -1.25, sell to open above 1.25, close a long above -0.50, close a short below 0.75; no new trade, and an open one closed, while kappa is at most 252/30; a pair starts flat again after a date it isn't listed on. Each pair is long $1 of the stock against beta dollars of its ETF (hedge ratio = beta of the 60-session regression). Adaptation: the 11 Select Sector SPDRs' constituents (from 2009-08; a stock in two takes the ETF where its weight is larger) stand in for the source's 15 sector ETFs and its stocks above $1 billion; trades enter at the next open rather than the close; m is centered over the stocks whose fit has 0 < b < 1. The first run stopped before [Middle narrative abridged; full source notes in CSV.] of +8.106 was held long (1 of about 500 pairs), which lifts the full-period return; the 2024-09-18 +39.2 day was not held; neither falls in a passing window. Balance: long 19.9%, short 16.5% of listed pairs; 2 sessions with no short. Turnover 11.7% a session. Sharpe ratios before costs. Saved and backtested on Ringo's ask (Nov 11), from a rerun with data through Nov 10 and the shared dataset regenerated Nov 11 (39 factors). Saved as 20261111-183734 (positions traded as they are). Backtest 05b0bf991dec0863899eda6438809d6f in project 38962264, save 20261111-183734 (named in its first log line): Sharpe ratio after costs 0.238 vs buy-and-hold of the targets 0.068 over the same 4283 sessions: above buy-and-hold after costs (reported only: V3 no longer requires beating buy-and-hold). LEAN statistics: net profit 5.413%, drawdown 5.1%, 882222 trades. Public link in column W (made public Nov 11).

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — ETF, calendar and cross-asset strategies #6: lo_mackinlay_weekly_contrarian

Meaning. Weekly cross-sectional contrarian strategy: allocate against recent relative winners and toward recent relative losers under the recorded weighting rule.

Ranking evidence. Tier B; latest ledger row 55; all recorded rows for this name: 55. Run date: 2026-11-02. Author: Derek. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY's constituents |
| Reference / project | Lo and MacKinlay (1990), When Are Contrarian Profits Due to Stock Market Overreaction?, Review of Financial Studies 3(2) (NBER WP 2977), eq. 3.1 with k = 1; weekly returns as in Lo and MacKinlay (1988) |
| Data and construction inputs | SPY ETF-constituents universe history; daily closes of every stock that was ever a constituent (qb.history, daily, fill_forward=False) |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | rule = None |
| Recorded sessions | 4335 |
| Full IC / return / alpha t | 1.030 / 2.003 / 1.428 |
| Best-six-month IC / return / alpha t | 2.990 / 3.200 / 3.315 |
| Largest correlation | 0.183 (mfi_21d) |
| Sharpe / target buy-and-hold Sharpe | 0.480 / 0.860 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. The targets: SPY's constituents on each date. Each row lists the members of the session before its stamp, which is when they're known.; Lo and MacKinlay (1988) weekly returns: Wednesday to Wednesday, Thursday when Wednesday isn't a session, then Tuesday; Each week's returns are known at the midnight after its last session, the stamp of that session's members; Lo and MacKinlay (1990), eq. 3.1 with k = 1: minus the stock's return in excess of the equal-weighted return of the members

Source test notes and limitations. Claude Code run 13. Lo and MacKinlay's weekly contrarian portfolio: each week at the Wednesday close, each SPY constituent's value is minus its Wednesday-to-Wednesday return in excess of the equal-weighted return of that session's members; rule = None, so positions are the source's weights w_it = -(1/N)(R_i,t-1 - R_m,t-1) with the 1/N given by the equal shares. Values from the universe's first stamp, 2009-08-01. Weekly closes use the session on Wednesday, else Thursday, else Tuesday, chosen per week for the market; a stock without a close on that session has no return that week. IC row failed (t-stat 1.03, best 6-month 2.99).

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — ETF, calendar and cross-asset strategies #7: commodity_momentum_etfs

Meaning. Cross-sectional momentum across commodity ETFs.

Ranking evidence. Tier B; latest ledger row 82; all recorded rows for this name: 82. Run date: 2026-11-09. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | 12 commodity ETFs (GLD, SLV, USO, UNG, UGA, CPER, PPLT, PALL, CORN, WEAT, SOYB, CANE) |
| Reference / project | Miffre & Rallis 2007, Momentum Strategies in Commodity Futures Markets, Journal of Banking & Finance 31(6) (12-1 strategy) |
| Data and construction inputs | Daily adjusted closes of the 12 ETFs; SPY's exchange calendar for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | # The source's quintile weights are the values, so the values are the positions
rule = None |
| Recorded sessions | 4912 |
| Full IC / return / alpha t | 0.568 / 1.472 / 1.421 |
| Best-six-month IC / return / alpha t | 3.247 / 3.183 / 3.793 |
| Largest correlation | -0.200 (mom_12m) |
| Sharpe / target buy-and-hold Sharpe | 0.330 / 0.130 |
| Recorded V3 screens passed | 4 |
| Backtest link | https://www.quantconnect.cloud/backtest/e8f180fe2874b8aaf05fd9ff50632f92/?theme=chrome |

Recorded compute annotations. Miffre and Rallis (2007), "Momentum Strategies in Commodity Futures Markets", Journal of Banking & Finance 31(6): at each month; end the commodities are sorted into quintiles on their average return over the past R months, with returns the change in log; prices and no month skipped; long the top quintile (winners) and short the bottom (losers), equally weighted, held H months.; The source's 12-1 strategy (R = 12, H = 1), its best short-term momentum strategy (14.60% a year, t = 2.84), so no [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-09, batch 7 (V3, project 38962264). Spare A, run in place of media_coverage_spy (Fang & Peress 2009), which was skipped as instructed: the source's long group (stocks with no article in the month) was empty in 6 of 10 sampled months of TiingoNews counts for SPY's constituents (every sampled month from 2020-07 on), and held 2-11 stocks in the others, apparently Tiingo ticker-mapping gaps (BF.B, HRS, TMK, KORS among them). Rule: the source's: quintiles on the average monthly log return over the past 12 months, no skip, long the top quintile and short the bottom, equally weighted, held one month (R = 12, H = 1, the source's best short-term momentum strategy, 14.60% a year, t 2.84; 31 futures, 1979-2004); the value is N x weight and is the position (rule = None). [Middle narrative abridged; full source notes in CSV.] .0211, PALL 0.0174, down to UGA -0.0112 and WEAT -0.0198. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Saved and backtested on Ringo's ask (Nov 11), from a rerun with data through Nov 10 and the shared dataset regenerated Nov 11 (39 factors). Saved as 20261111-191400 (positions traded as they are). Backtest e8f180fe2874b8aaf05fd9ff50632f92 in project 38962264, save 20261111-191400 (named in its first log line): Sharpe ratio after costs 0.301 vs buy-and-hold of the targets 0.147 over the same 4852 sessions: above buy-and-hold after costs (reported only: V3 no longer requires beating buy-and-hold). LEAN statistics: net profit 132.385%, drawdown 45.9%, 798 trades; LEAN's report lists 24 margin calls (e.g. UGA 2020-04-06) and 51 orders rejected for insufficient buying power (cause not checked). Public link in column W (made public Nov 11).

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — ETF, calendar and cross-asset strategies #8: pre_holiday_spy

Meaning. SPY calendar exposure on trading sessions preceding holidays.

Ranking evidence. Tier B; latest ledger row 85; all recorded rows for this name: 85. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY |
| Reference / project | Ariel 1990, High Stock Returns before Holidays: Existence and Evidence on Possible Causes, Journal of Finance 45(5) |
| Data and construction inputs | SPY's exchange calendar (is_date_open) and the NYSE's published holiday rules (Good Friday from dateutil's easter); no dataset |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | # The source's condition is the value: hold SPY on pre-holiday sessions
rule = None |
| Recorded sessions | 7257 |
| Full IC / return / alpha t | 0.969 / 1.541 / 0.958 |
| Best-six-month IC / return / alpha t | -2.381 / 2.310 / -1.715 |
| Largest correlation | 0.128 (faber_10_month_sma_sector_etfs) |
| Sharpe / target buy-and-hold Sharpe | 0.290 / 0.540 |
| Recorded V3 screens passed | 1 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Ariel (1990), "High Stock Returns before Holidays: Existence and Evidence on Possible Causes", Journal of Finance 45(5): the stock; market's return on the trading day before a market holiday is many times its return on other days. Target: SPY (the paper uses; CRSP's value- and equal-weighted indices). Holidays: the NYSE's regular holidays from their published rules (New Year's Day, not; moved when it falls on a Saturday; Martin Luther King Jr. Day from 1998; Washington's Birthday; Good Friday; [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 8 (V3, project 38962264). Rule: the source's condition: long SPY on the last session before each NYSE holiday, flat otherwise; the value (1 or 0) is the position (rule = None). Holidays: the NYSE's regular holidays from their published rules (list in compute); no rule holiday is a session in SPY's calendar, and the calendar's other weekday closures (2001-09-11 to 14, 2004-06-11, 2007-01-02, 2012-10-29 and 30, 2018-12-05, 2025-01-09: unscheduled or days of mourning) are not holidays. The schedule is known in advance, so each value is stamped at the midnight that starts its session. Adaptation: SPY's open-to-open session (pre-holiday open to the next open) stands in for the paper's close-to-close CRSP index returns. Look-ahead check passed (window ending 2012-06-06). 259 pre-holiday sessions of 7,259. 1/4: IC (0.969, best -2.381), return (1.541, best 2.31) and alpha (0.958, best -1.715) failed, no passing window; copy check passed (0.128 with faber_10_month_sma_sector_etfs over 6,811 sessions). Sub-period t 1.791, 0.815, 0.193. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — ETF, calendar and cross-asset strategies #9: halloween_indicator_spy

Meaning. Seasonal SPY timing based on the November–April versus May–October calendar split; exact exposure is defined by the saved rule.

Ranking evidence. Tier B; latest ledger row 59; all recorded rows for this name: 59. Run date: 2026-11-05. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY |
| Reference / project | Bouman & Jacobsen 2002, The Halloween Indicator, 'Sell in May and Go Away': Another Puzzle, American Economic Review 92(5) |
| Data and construction inputs | Calendar months only (no dataset); SPY is the target |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | rule = None |
| Recorded sessions | 7254 |
| Full IC / return / alpha t | 1.383 / 2.717 / 0.888 |
| Best-six-month IC / return / alpha t | 3.215 / 3.742 / 2.750 |
| Largest correlation | 0.549 (faber_10_month_sma_sector_etfs) |
| Sharpe / target buy-and-hold Sharpe | 0.510 / 0.550 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Halloween indicator, Bouman and Jacobsen (2002), "The Halloween Indicator, 'Sell in May and Go Away': Another Puzzle",; American Economic Review 92(5): stock returns are higher from November through April than from May through October, and; the source's strategy holds the market from November to April and is out from May to October.; Target: SPY. Value: 1 for November-April, 0 for May-October, one row per calendar month stamped at the midnight that; starts it (the calendar fixes it in advance), [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-05, batch 5 (V3, project 38962264). Rule: the source's (invested in SPY November-April, out May-October); the value is the position. Look-ahead check passed (window ending 2012-06-03). 347 monthly rows, 173 invested. 3/4: IC (1.383; best 3.215, 2023-07-27 to 2024-03-20) and return (2.717 over the full period, positive in all three sub-periods: 1.588, 1.700, 1.423; best 3.742, 2023-06-15 to 2024-04-12) passed through best 6-month windows; alpha failed (0.888, best 2.75); copy check passed (0.549 with faber_10_month_sma_sector_etfs over 6,811 sessions). Sharpe ratios before costs. Turnover 0.4% a session. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — ETF, calendar and cross-asset strategies #10: treasury_forward_spread_etfs

Meaning. Treasury relative-value/timing strategy using forward-rate or term-spread information and Treasury ETF exposures.

Ranking evidence. Tier B; latest ledger row 79; all recorded rows for this name: 79. Run date: 2026-11-09. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SHY, IEI, IEF, TLT |
| Reference / project | Fama & Bliss 1987, The Information in Long-Maturity Forward Rates, American Economic Review 77(4) |
| Data and construction inputs | USTreasuryYieldCurveRate (USTYCR) daily par yields oneyear, twoyear, threeyear, fiveyear, sevenyear, tenyear, twentyyear, from 1990-01-02 (20-year from 1993-10); QC stamps each curve at 16:30 on its date; SPY's exchange calendar for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The source gives regressions, not a rule, so the position is AQR's expanding z-score of each ETF's own spread, capped at 2 in
    # size: (spread - its mean so far) / its standard deviation so far, from 36 months of values on.
    mean = values.expanding(min_periods=36).mean()
    deviation = values.expanding(min_periods=36).std()
    return ((values - mean) / deviation).clip(-2, 2) |
| Recorded sessions | 6110 |
| Full IC / return / alpha t | 1.337 / 0.834 / 0.798 |
| Best-six-month IC / return / alpha t | 3.420 / -3.486 / 3.714 |
| Largest correlation | -0.136 (wti_crude_oil) |
| Sharpe / target buy-and-hold Sharpe | 0.170 / 0.520 |
| Recorded V3 screens passed | 4 |
| Backtest link | https://www.quantconnect.cloud/backtest/61db8be349cad1d4492411e6c47a11bd/?theme=chrome |

Recorded compute annotations. Fama and Bliss (1987), "The Information in Long-Maturity Forward Rates", American Economic Review 77(4): the forward-spot spread,; the one-year forward rate from year n-1 to n minus the one-year spot rate, f(n) - y(1) with f(n) = n y(n) - (n-1) y(n-1),; forecasts the n-year bond's excess return over the next year. Targets: Treasury ETFs, each timed by its own maturity's spread:; SHY n = 2, IEI n = 5, IEF n = 10, TLT n = 20. Adaptation: Fama and Bliss use zero-coupon yields; here the Treasury's [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-09, batch 7 (V3, project 38962264). Rule: the source gives regressions, so AQR's expanding z-score of each ETF's own spread, capped at 2 in size, from 36 months of values (values from 1990, so z-scores from 1993; the tested sessions start in 2002-07, when the ETFs' returns start). Value: f(n) - y(1) with f(n) = n y(n) - (n-1) y(n-1), on each month's last curve date, stamped at the midnight after that date. Adaptations: the par curve stands in for Fama-Bliss zero-coupon yields; y(n-1) interpolated linearly where the curve has no point (y4, y9, y19); maturities SHY 2, IEI 5, IEF 10, TLT 20 (the source's are 2 to 5 years; the 30-year point has a 2002-2006 gap). Look-ahead check passed (window ending 2012-06-06). 442 months; median spreads SHY 0.44, IEI 1.15, IEF 1.54, TLT [Middle narrative abridged; full source notes in CSV.] .0111, IEF 0.0064, IEI -0.0003, SHY -0.0052. The 10 largest single-day contributions are all TLT (2023-03-10, March 2020, 2009, 2008, 2002), |return| at most 0.071: no bad bar. Balance: long 34.2%, short 65.8% of positions; 210 months with no long, 60 with no short. Turnover 0.5% a session. Sharpe ratios before costs. Saved and backtested on Ringo's ask (Nov 11), from a rerun with data through Nov 10 and the shared dataset regenerated Nov 11 (39 factors). Saved as 20261111-185055 (positions traded as they are). Backtest 61db8be349cad1d4492411e6c47a11bd in project 38962264, save 20261111-185055 (named in its first log line): Sharpe ratio after costs 0.140 vs buy-and-hold of the targets 0.457 over the same 7196 sessions (reported only: V3 no longer requires beating buy-and-hold). LEAN statistics: net profit 17.254%, drawdown 18.5%, 1098 trades. Public link in column W (made public Nov 11).

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — ETF, calendar and cross-asset strategies #11: turn_of_month_spy

Meaning. SPY timing around the turn of each month; exact selected trading days are specified in the saved implementation.

Ranking evidence. Tier B; latest ledger row 60; all recorded rows for this name: 60. Run date: 2026-11-05. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY |
| Reference / project | Lakonishok & Smidt 1988, Are Seasonal Anomalies Real? A Ninety-Year Perspective, Review of Financial Studies 1(4) |
| Data and construction inputs | SPY's exchange trading calendar (exchange hours, is_date_open); no price data in the value; SPY is the target |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | rule = None |
| Recorded sessions | 7254 |
| Full IC / return / alpha t | 1.155 / 1.918 / 0.770 |
| Best-six-month IC / return / alpha t | 3.330 / 3.674 / -2.219 |
| Largest correlation | 0.333 (faber_10_month_sma_sector_etfs) |
| Sharpe / target buy-and-hold Sharpe | 0.360 / 0.550 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Turn of the month, Lakonishok and Smidt (1988), "Are Seasonal Anomalies Real? A Ninety-Year Perspective", Review of; Financial Studies 1(4): returns concentrate in the turn-of-the-month window, the last trading day of a month and the first; three trading days of the next (days -1 to +3). Target: SPY. Value: 1 on those sessions, 0 on all others, the position.; Each session's value is stamped at the midnight that starts it: the window comes from the exchange's trading calendar,; which is fixed in [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-05, batch 5 (V3, project 38962264). Rule: the source's (invested on the last trading day of each month and the first three of the next, out otherwise); the value is the position. The window comes from the exchange calendar, so no price after a value's stamp is used; the source's returns are close to close, the tests' open to open. Look-ahead check passed (window ending 2012-06-03). Invested on 1,387 of 7,256 sessions. 3/4: IC (1.155; best 3.33, 2010-07-07 to 2011-04-15) and return (1.918 over the full period, positive in all three sub-periods: 1.468, 0.163, 1.718; best 3.674, 2010-07-01 to 2011-02-28) passed through best 6-month windows; alpha failed (0.77, best -2.219); copy check passed (0.333 with faber_10_month_sma_sector_etfs over 6,811 sessions). Sharpe ratios before costs. Turnover 4.8% a session. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — ETF, calendar and cross-asset strategies #12: treasury_auction_cycle_etfs

Meaning. Treasury ETF timing around scheduled Treasury auction events.

Ranking evidence. Tier B; latest ledger row 83; all recorded rows for this name: 83. Run date: 2026-11-09. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SHY, IEI, IEF, TLT |
| Reference / project | Lou, Yan & Zhang 2013, Anticipated and Repeated Shocks in Liquid Markets, Review of Financial Studies 26(8) |
| Data and construction inputs | EODHDEconomicEvents (Country.UNITED_STATES, from 2019): event_type, event_time and each row's end_time for 2_year_note_auction, 5_year_note_auction, 10_year_note_auction, 30_year_bond_auction; SPY's exchange calendar |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | # The source's direction is the value: short before auctions, long after
rule = None |
| Recorded sessions | 1973 |
| Full IC / return / alpha t | 1.910 / 0.884 / 0.610 |
| Best-six-month IC / return / alpha t | 3.279 / -3.028 / 3.252 |
| Largest correlation | 0.050 (vix) |
| Sharpe / target buy-and-hold Sharpe | 0.320 / 0.140 |
| Recorded V3 screens passed | 4 |
| Backtest link | https://www.quantconnect.cloud/backtest/89adc85caa215027c5d52e610d37c39f/?theme=chrome |

Recorded compute annotations. Lou, Yan and Zhang (2013), "Anticipated and Repeated Shocks in Liquid Markets", Review of Financial Studies 26(8): Treasury prices; fall in the 5 days before an auction and recover in the 5 days after (auction day 0 left out, since auctions are mid-day); the; source's strategy shorts before and goes long after. Targets: Treasury ETFs mapped to the auctioned maturity: SHY to the 2-year; note, IEI to the 5-year note, IEF to the 10-year note (the source's three) and TLT to the 30-year bond (an [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-09, batch 7 (V3, project 38962264). Rule: the source's direction: short in the 5 sessions before each auction, long in the 5 after, auction day out; the value (-1, +1 or 0) is the position (rule = None). Dataset check before use: EODHD lists each auction in rows stamped about 2 to 9 days before it (checked on the Jan-Feb 2019 auctions), so it lists auctions before they happen; in the run the first listing came 0.2 to 8.2 days ahead, and a pre-auction session is short only if the auction was listed by the midnight that starts it. Mapping: SHY 2-year, IEI 5-year, IEF 10-year (the source's three notes) and TLT 30-year bond (an extension); every listed auction counts, reopenings included (96 ten-year, 94 each of the others, from 2019-01-09). Adaptation: ETFs and [Middle narrative abridged; full source notes in CSV.] TLT -1.27 (post minus pre positive for SHY, IEI and TLT, negative for IEF). Largest single-day contributions are TLT moves in March 2020 and 2023-03-10, |return| at most 0.071: no bad bar. Balance: long 23.7%, short 23.2% of positions. Turnover 29.8% a session. Sharpe ratios before costs. Saved and backtested on Ringo's ask (Nov 11), from a rerun with data through Nov 10 and the shared dataset regenerated Nov 11 (39 factors). Saved as 20261111-192518 (positions traded as they are). Backtest 89adc85caa215027c5d52e610d37c39f in project 38962264, save 20261111-192518 (named in its first log line): Sharpe ratio after costs 0.232 vs buy-and-hold of the targets 0.135 over the same 1913 sessions: above buy-and-hold after costs (reported only: V3 no longer requires beating buy-and-hold). LEAN statistics: net profit 4.812%, drawdown 8.6%, 2613 trades. Public link in column W (made public Nov 11).

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — ETF, calendar and cross-asset strategies #13: lunar_phase_country_etfs

Meaning. Calendar timing in country ETFs around moon phases; an exploratory calendar hypothesis with substantial multiple-testing concerns.

Ranking evidence. Tier B; latest ledger row 81; all recorded rows for this name: 81. Run date: 2026-11-09. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | 42 iShares MSCI single-country ETFs and SPY |
| Reference / project | Yuan, Zheng & Zhu 2006, Are Investors Moonstruck? Lunar Phases and Stock Returns, Journal of Empirical Finance 13(1) |
| Data and construction inputs | Daily closes of EWA, EWO, EWK, EWC, EDEN, EFNL, EWQ, EWG, EWH, EIRL, EIS, EWI, EWJ, EWN, ENZL, ENOR, EWS, EWP, EWD, EWL, EWU, EWZ, ECH, MCHI, ICOL, INDA, EIDO, EWM, EWW, EPU, EPHE, EPOL, QAT, ERUS, KSA, EZA, EWY, EWT, THD, TUR, UAE, KWT and SPY (listing dates only); full moon times computed with Meeus's algorithm, no dataset |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | # The source's condition is the value: long (+1) in new moon periods, short (-1) in full moon periods
rule = None |
| Recorded sessions | 7255 |
| Full IC / return / alpha t | 1.130 / 1.202 / 0.582 |
| Best-six-month IC / return / alpha t | 4.386 / 3.985 / -3.347 |
| Largest correlation | -0.038 (ust_yield_1m) |
| Sharpe / target buy-and-hold Sharpe | 0.220 / 0.260 |
| Recorded V3 screens passed | 4 |
| Backtest link | https://www.quantconnect.cloud/backtest/77280393ed1a13b2931151c83ae8322c/?theme=chrome |

Recorded compute annotations. Yuan, Zheng and Zhu (2006), "Are Investors Moonstruck? Lunar Phases and Stock Returns", Journal of Empirical Finance 13(1): the; full moon period is the full moon day and the 7 days before and after it (15 days); the new moon period is the rest of the lunar; month. The source's trading strategy: long during new moon periods, short during full moon periods, equally weighted across; countries (its 15-day windows). Full moon days are the UTC dates of the full moons, as the source's U.S. Naval [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-09, batch 7 (V3, project 38962264). Rule: the source's condition: long in new moon periods, short in full moon periods, equally weighted across countries; the value (+1 or -1) is the position (rule = None). Windows: the source's 15-day version, full moon period = full moon day and the 7 days before and after, new moon period = the rest of the lunar month (the 7-day version is not tested). Full moon days: UTC dates (the source's USNO table is in GMT). Algorithm: Meeus, Astronomical Algorithms (2nd ed., 1998), chapter 49, full moon at k + 0.5 from the k = 0 new moon of 2000-01-06 (JDE 2451550.09766 + 29.530588861 k + ...), with the periodic and 14 planetary corrections; JDE in TT taken as UTC; checked within 1.5 minutes of six published new and full moons. Each phase is [Middle narrative abridged; full source notes in CSV.] tive in 16 of 29 years; sub-period t 1.715, 1.036, -0.424. Drafts in claude/data-issues-batch7.md. Balance: all ETFs take the same side each day (long on 49.3% of positions). Turnover 9.8% a session. Sharpe ratios before costs. Saved and backtested on Ringo's ask (Nov 11), from a rerun with data through Nov 10 and the shared dataset regenerated Nov 11 (39 factors). Saved as 20261111-190317 (positions traded as they are). Backtest 77280393ed1a13b2931151c83ae8322c in project 38962264, save 20261111-190317 (named in its first log line): Sharpe ratio after costs 0.165 vs buy-and-hold of the targets 0.487 over the same 7195 sessions (reported only: V3 no longer requires beating buy-and-hold). LEAN statistics: net profit 46.94%, drawdown 45.6%, 23407 trades; the bad country-ETF opens (Data Issues #21760-21765, #19228, #11304) are still in the bars. Public link in column W (made public Nov 11).

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — ETF, calendar and cross-asset strategies #14: volatility_managed_spy

Meaning. Scale SPY exposure inversely with an estimated past variance/volatility measure; this is risk scaling rather than a cross-sectional stock signal.

Ranking evidence. Tier B; latest ledger row 63; all recorded rows for this name: 63. Run date: 2026-11-05. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY |
| Reference / project | Moreira & Muir 2017, Volatility-Managed Portfolios, Journal of Finance 72(4) |
| Data and construction inputs | SPY daily closes (realized variance of each month's daily returns); SPY is the target |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | rule = None |
| Recorded sessions | 7215 |
| Full IC / return / alpha t | -0.866 / 2.909 / 0.312 |
| Best-six-month IC / return / alpha t | -3.023 / 3.623 / -4.464 |
| Largest correlation | 0.848 (faber_10_month_sma_sector_etfs) |
| Sharpe / target buy-and-hold Sharpe | 0.540 / 0.540 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Volatility-managed portfolios, Moreira and Muir (2017), "Volatility-Managed Portfolios", Journal of Finance 72(4): hold the; market next month in proportion to c / sigma^2_t, where sigma^2_t is last month's realized variance of daily returns, the; sum of squared deviations of the month's daily returns from their mean. Target: SPY, standing in for the market factor.; The source sets the constant c on the full sample so the managed and unmanaged portfolios have the same volatility; here c; is the [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-05, batch 5 (V3, project 38962264). Rule: the source's (the weight c / last month's realized variance is the position). Adaptation: c is the expanding average of past monthly realized variances instead of the source's full-sample constant (no look-ahead; scale changes no t-stat). Look-ahead check passed (window ending 2012-06-03). 345 months; weight median 1.98, 5th-95th percentile 0.44-7.77. 3/4, REJECTED BY THE COPY CHECK: 0.848 with faber_10_month_sma_sector_etfs over 6,811 sessions (an always-long SPY book). IC (-0.866; best -3.023, 2019-04-04 to 2019-10-02), return (2.909 over the full period, positive in all three sub-periods: 1.387, 1.570, 2.084; best 3.623, 2017-07-10 to 2018-01-30) and alpha (0.312; best -4.464, 2019-02-01 to 2019-11-18) passed through best 6-month windows. Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — ETF, calendar and cross-asset strategies #15: industry_momentum_sector_etfs

Meaning. Rank sector ETFs by past performance and take momentum exposure across sectors.

Ranking evidence. Tier B; latest ledger row 62; all recorded rows for this name: 62. Run date: 2026-11-05. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | the 11 sector ETFs |
| Reference / project | Moskowitz & Grinblatt 1999, Do Industries Explain Momentum?, Journal of Finance 54(4) (6/6 strategy: top three and bottom three industries) |
| Data and construction inputs | Daily closes of XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY (from 1998-12), XLRE (2015-10), XLC (2018-06) |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | rule = None |
| Recorded sessions | 6900 |
| Full IC / return / alpha t | 2.737 / 0.403 / 0.299 |
| Best-six-month IC / return / alpha t | 3.303 / 2.863 / -2.841 |
| Largest correlation | -0.660 (mom_12m) |
| Sharpe / target buy-and-hold Sharpe | 0.080 / 0.590 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Industry momentum, Moskowitz and Grinblatt (1999), "Do Industries Explain Momentum?", Journal of Finance 54(4): rank; industries by their past six-month return, buy the top three and sell the bottom three, equally weighted, and hold for six; months (the 6/6 strategy; 20 industries in the source). Here the industries are the SPDR sector ETFs, 9 from 1998-12,; XLRE from 2015-10 and XLC from 2018-06, so three per side is a larger share than in the source.; Each month's last session (stamped at the [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-05, batch 5 (V3, project 38962264). Rule: the source's 6/6 (top three long, bottom three short, equally weighted, six-month holding carried by overlapping monthly cohorts); the value is the position. Adaptation: 9-11 sector ETFs stand in for the source's 20 value-weighted industries, so three per side is about 27-33% rather than 15%. Look-ahead check passed (window ending 2012-06-03). 335 monthly formations; held 10 targets a session on average. 2/4: the IC row passed only through its best 6-month window (3.303, 2012-12-26 to 2013-07-23), full-period 2.737; return (0.403, best 2.863) and alpha (0.299, best -2.841) failed; copy check passed, but at -0.660 with mom_12m (and 0.658 with mom_12m_off_season) over 2,973 sessions, close to the 0.7 bar. Sharpe ratios before costs. Turnover 0.7% a session. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — ETF, calendar and cross-asset strategies #16: variance_risk_premium_spy

Meaning. SPY timing using an implied-versus-realized variance premium proxy; exact scaling is implementation-specific.

Ranking evidence. Tier B; latest ledger row 65; all recorded rows for this name: 65. Run date: 2026-11-05. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY |
| Reference / project | Bollerslev, Tauchen & Zhou 2009, Expected Stock Returns and Variance Risk Premia, Review of Financial Studies 22(11) |
| Data and construction inputs | VIX index daily closes (QC's start 2003-07-01); SPY minute bars (5-minute marks); SPY's exchange calendar for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | def rule(values):
    # The source gives no trading rule (it reports predictive regressions), so the position is AQR's expanding z-score of the value,
    # capped at 2 in size: (VRP - its mean so far) / its standard deviation so far, from 36 months of values on.
    mean = values.expanding(min_periods=36).mean()
    deviation = values.expanding(min_periods=36).std()
    return ((values - mean) / deviation).clip(-2, 2) |
| Recorded sessions | 5117 |
| Full IC / return / alpha t | 1.729 / 0.771 / 0.242 |
| Best-six-month IC / return / alpha t | -2.637 / -3.766 / -2.644 |
| Largest correlation | -0.328 (monetary_cycle) |
| Sharpe / target buy-and-hold Sharpe | 0.170 / 0.660 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Bollerslev, Tauchen and Zhou (2009), "Expected Stock Returns and Variance Risk Premia", Review of Financial Studies 22(11):; VRP_t = IV_t - RV_t. IV_t = VIX_t^2 / 12, the VIX at the close of the month's last session. RV_t = the month's realized variance,; the sum of the squared five-minute log returns of the S&P 500 (here SPY's minute bars) on each session of the month: the 77 returns; from 9:35 to 16:00 plus the return from the previous session's 16:00 close to 9:35, in percent squared. A [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-05, batch 6 (V3, project 38962264). Rule: the source gives none (it reports predictive regressions), so AQR's expanding z-score of the VRP capped at 2 in size, from 36 months of values. VRP = VIX^2/12 at the month's last close minus the month's realized variance from SPY minute bars (78 returns a day: 5-minute marks 9:35-16:00 and the return from the previous 16:00 close), in percent squared. QC's VIX index closes start 2003-07-01, so values start 2003-08 (July 2003 is the first whole month) and positions 2006-07. Look-ahead check passed (window ending 2012-06-04). 280 months; VRP median 8.8, 5th-95th percentile -11.3 to 35.9. 2/4: return passed only through best 6-month windows (-3.766, 2017-07-06 to 2018-02-28; also 3.35, 2010-08-12 to 2011-03-03, and -3.32, 2018-12-24 to 2019-07-26; full 0.771); IC (1.729, best -2.637) and alpha (0.242, best -2.644) failed; copy check passed (-0.328 with monetary_cycle over 2,974 sessions). Balance: long 54.3%, short 45.7% of months. Turnover 2.3% a session. Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — ETF, calendar and cross-asset strategies #17: commodity_value_etfs

Meaning. Relative value across commodity ETFs using the recorded value proxy rather than accounting book-to-market.

Ranking evidence. Tier B; latest ledger row 88; all recorded rows for this name: 88. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | 11 commodity ETFs with an Oanda CFD (GLD, SLV, PPLT, PALL, CPER, USO, UNG, CORN, WEAT, SOYB, CANE) |
| Reference / project | Asness, Moskowitz & Pedersen 2013, Value and Momentum Everywhere, Journal of Finance 68(3) (commodity value) |
| Data and construction inputs | Oanda CFDs (qb.add_cfd, Market.OANDA) daily bidclose and askclose of XAUUSD, XAGUSD, XPTUSD, XPDUSD, XCUUSD, WTICOUSD, NATGASUSD, CORNUSD, WHEATUSD, SOYBNUSD, SUGARUSD; daily closes of the 11 ETFs (trading check); SPY's exchange calendar for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | # The paper's weights are the values, so the values are the positions
rule = None |
| Recorded sessions | 2266 |
| Full IC / return / alpha t | -0.427 / 0.086 / 0.152 |
| Best-six-month IC / return / alpha t | -2.727 / 3.134 / -3.342 |
| Largest correlation | 0.179 (mom_12m) |
| Sharpe / target buy-and-hold Sharpe | 0.030 / 0.410 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Asness, Moskowitz and Pedersen (2013), "Value and Momentum Everywhere", Journal of Finance 68(3): commodity value is the log of; the average spot price from 4.5 to 5.5 years ago divided by the most recent spot price. Each month the commodities with a value; are ranked and weighted w = c (rank - mean rank), with c setting the book to $1 long and $1 short. Targets: the commodity ETFs with; an Oanda CFD on the same commodity, which supplies the spot price: GLD (XAUUSD), SLV (XAGUSD), PPLT [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 8 (V3, project 38962264). Rule: the source's rank weights w = c (rank - mean rank), $1 long and $1 short, monthly; the values N x w are the positions (rule = None). Value: log of the mean daily mid close 66 to 54 months before the month end over the last mid close by the stamp (within a week). CFD data from 2006-03-20 (XAUUSD, XAGUSD), 2012-04-23 (XPTUSD, XPDUSD) and 2003 (the other seven); UGA has no gasoline CFD, so it is not a target. As in #63 (country momentum from the same paper), the cross-section is used only at the paper's smallest, 10 commodities (a data description in the paper, not a stated rule): values from 2017-11, when platinum and palladium reach 5.5 years of data, 109 months, always 11 commodities; with 3 or more the values would start in 2010-06 (197 months). Adaptations: ETF returns stand in for futures returns; Oanda's CFD price stands in for the paper's spot price. Look-ahead check passed (window ending 2012-06-06), but the early-window run has no values (at most 9 commodities). 3/4, passing only through best 6-month windows: IC failed (-0.427, best -2.727); return 3.134 (2022-08-29 to 2023-03-03, 3.13; full 0.086); alpha -3.342 (2019-11-05 to 2020-05-13, -3.34; full 0.152); copy check passed (0.179 with mom_12m over 2,260 sessions; -0.174 with mom_12m_off_season). Sub-period t -1.218, 1.925, -0.749. [Per-asset contribution examples omitted; retained in source ledger.] Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. Both full-period return and alpha estimates are positive, but at least one does not reach the descriptive t=2 threshold.

## Appendix B — ETF, calendar and cross-asset strategies #18: currency_momentum_etfs

Meaning. Cross-sectional currency momentum represented with currency ETFs.

Ranking evidence. Tier D; latest ledger row 87; all recorded rows for this name: 87. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | 11 CurrencyShares trusts (FXA, FXB, FXC, FXE, FXF, FXY, FXS, FXM, FXSG, FXCH, FXRU) |
| Reference / project | Menkhoff, Sarno, Schmeling & Schrimpf 2012, Currency Momentum Strategies, Journal of Financial Economics 106(3) (MOM(1,1)) |
| Data and construction inputs | Daily adjusted closes of FXA, FXB, FXC, FXE, FXF, FXY, FXS, FXM, FXSG, FXCH, FXRU; SPY's exchange calendar for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | # The source's portfolios are the values, so the values are the positions
rule = None |
| Recorded sessions | 5100 |
| Full IC / return / alpha t | 0.447 / -0.344 / -0.262 |
| Best-six-month IC / return / alpha t | 2.807 / -2.363 / -2.750 |
| Largest correlation | 0.036 (faber_10_month_sma_sector_etfs) |
| Sharpe / target buy-and-hold Sharpe | 0.080 / 0.190 |
| Recorded V3 screens passed | 1 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Menkhoff, Sarno, Schmeling and Schrimpf (2012), "Currency Momentum Strategies", Journal of Financial Economics 106(3): each month; currencies are sorted on their excess return over the previous f months into six portfolios (the sixth with the lowest returns in; the first, the highest in the sixth), and the strategy is long the sixth portfolio and short the first, held h months, from; end-of-month rates (last trading day). The paper focuses on h = 1, and f = 1, h = 1 is its strongest case (9.46% [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 8 (V3, project 38962264). Rule: the source's: currencies sorted into sixths on the past month's return (f = 1), long the top sixth and short the bottom sixth, equally weighted, held one month (h = 1, the paper's strongest case, 9.46% a year); k = max(1, floor(N / 6)) currencies per leg, one each here (N 6 to 10); the values +N/k and -N/k are the positions (rule = None). A trust's last close more than four sessions before the month's last session is stale and gives no value (FXS, FXM, FXSG, FXCH and FXRU ended mid-month). Adaptation: the trusts' adjusted returns (spot change plus deposit interest less fees) stand in for forward-based excess returns; the US rate, common to all, drops out of the sort. 244 months from 2006-08; months per currency FXA, FXB, FXC, [Middle narrative abridged; full source notes in CSV.] failed, no passing window; copy check passed (0.036 with faber_10_month_sma_sector_etfs over 5,094 sessions). Sub-period t 0.228, -1.588, 0.263. BAD BARS: FXRU (XRU U7M7LT10J145) is thinly traded (median volume 1,000 shares, 45 zero-volume days in 715 sessions) and has bad prints in QC's raw daily bars: 2008-12-17 a whole bar at 71.86 against 35.92 the session before and 34.64 after; 2009-01-05 open 46.21 against a 33.78 close; 2009-01-15 open 25.00 against a 30.68 close. Its January 2009 open-to-open returns are the five largest single-day contributions (2009-01-02 +0.374, 01-05 -0.270, 01-20 +0.240, 01-14 -0.202, 01-29 -0.096, all held short; net -0.046); no passing window. Next largest: FXA in October 2008 and FXB 2016-06-23 (-0.078). Draft S in claude/data-issues-batch7.md. Balance: long 13.4%, short 13.4%. Turnover 4.1% a session. Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — ETF, calendar and cross-asset strategies #19: january_small_cap_pair_iwm_spy

Meaning. Calendar small-cap effect implemented with IWM versus SPY, testing January exposure rather than a stock-level characteristic.

Original source definition [Size]. Log of monthly market value of equity (abs(prc)*shrout)).

Ranking evidence. Tier D; latest ledger row 61; all recorded rows for this name: 61. Run date: 2026-11-05. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | the pair IWM (long) and SPY (short) |
| Reference / project | Keim 1983, Size-related anomalies and stock return seasonality: Further empirical evidence, Journal of Financial Economics 12(1) |
| Data and construction inputs | IWM daily bars (only to find its first session); calendar months; IWM and SPY are the pair's two legs |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | rule = None |
| Recorded sessions | 6646 |
| Full IC / return / alpha t | -0.878 / -0.134 / -0.375 |
| Best-six-month IC / return / alpha t | 3.098 / -2.813 / -2.053 |
| Largest correlation | -0.160 (short_interest) |
| Sharpe / target buy-and-hold Sharpe | 0.030 / 0.070 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. January small-firm effect, Keim (1983), "Size-related anomalies and stock return seasonality: Further empirical evidence",; Journal of Financial Economics 12(1): the return of small firms over large firms is concentrated in January.; Target: the pair IWM (Russell 2000, small caps) against SPY (large caps), a dollar long IWM against a dollar short SPY.; Value: 1 in January, 0 in the other months, the position; one row per calendar month stamped at the midnight that starts; it (the calendar fixes [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-05, batch 5 (V3, project 38962264). Rule: the source's (small minus large in January only): the pair IWM/SPY held long in January, not held otherwise; the value is the position, hedge ratio 1. From 2000-06, IWM's first whole month. Look-ahead check passed (window ending 2012-06-03). 318 monthly rows, 26 Januaries. 2/4: the IC row passed only through its best 6-month window (3.098, 2018-07-13 to 2019-01-11), against a full-period -0.878; return (-0.134, best -2.813) and alpha (-0.375, best -2.053) failed; copy check passed (-0.160 with short_interest over 2,198 sessions). Buy-and-hold here is holding the pair long throughout. Sharpe ratios before costs. Turnover 0.4% a session. Not 4/4, so no backtest.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — ETF, calendar and cross-asset strategies #20: macro_announcement_premium_etfs

Meaning. ETF exposure around scheduled macroeconomic announcement events; timestamp and release-calendar validity matter.

Ranking evidence. Tier D; latest ledger row 86; all recorded rows for this name: 86. Run date: 2026-11-10. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | SPY, IEI, IEF, TLH, TLT |
| Reference / project | Savor & Wilson 2013, How Much Do Investors Care About Macroeconomic Risk? Evidence from Scheduled Economic Announcements, Journal of Financial and Quantitative Analysis 48(2) |
| Data and construction inputs | BLSEconomicSurveysPpi (PPI) and BLSEconomicSurveysCes (CES) release times (history index; QC stamps each release at 08:30 New York, from 2000-02); EODHDEconomicEvents (Country.UNITED_STATES, from 2019): event_type fed_interest_rate_decision, event_time and each row's end_time; SPY's exchange calendar |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | # The source's condition is the value: hold the targets on announcement sessions
rule = None |
| Recorded sessions | 6733 |
| Full IC / return / alpha t | -0.591 / -0.109 / -0.638 |
| Best-six-month IC / return / alpha t | 3.077 / 2.857 / -2.453 |
| Largest correlation | 0.082 (faber_10_month_sma_sector_etfs) |
| Sharpe / target buy-and-hold Sharpe | 0.020 / 0.350 |
| Recorded V3 screens passed | 2 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Savor and Wilson (2013), "How Much Do Investors Care About Macroeconomic Risk? Evidence from Scheduled Economic Announcements",; Journal of Financial and Quantitative Analysis 48(2): the stock market and long-term Treasuries earn much higher returns on days; of scheduled inflation, employment and FOMC announcements (inflation is the PPI from February 1971, dropping the CPI; unscheduled; FOMC meetings excluded). Targets: SPY and the Treasury ETFs nearest the paper's 5-, 10-, 20- and 30-year [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-10, batch 8 (V3, project 38962264). Rule: the source's condition: long all five targets on announcement sessions, flat otherwise; the value (1 or 0) is the position (rule = None). Announcements, as the paper: inflation (PPI, which the paper uses from 1971 in place of the CPI), employment (CES, the Employment Situation) and scheduled FOMC decisions. Targets: SPY and the Treasury ETFs nearest the paper's 5-, 10-, 20- and 30-year bonds; SHY left out because the paper finds the 1-year note's return lower on these days. Run: PPI 320 releases from 2000-02-17 (2 on days the market was closed), CES 321 from 2000-02-04 (7 on closed days, Good Friday jobs reports among them); FOMC 63 decisions from 2019, none listed only on the day; 692 announcement sessions, 22-24 a year to [Middle narrative abridged; full source notes in CSV.] ings before; ETFs stand in for the CRSP index and constant-maturity Treasury returns. The frame has a midnight row per session and an 08:30 row per release; tested rows on release days carry position 1. Look-ahead check passed (window ending 2012-06-06). 2/4: IC passed only through best 6-month windows (3.077; 2013-08-15 to 2014-02-14, 3.04, and 2017-09-15 to 2018-03-23, 3.08; full -0.591); return (-0.109, best 2.857) and alpha (-0.638, best -2.453) failed; copy check passed (0.082 with faber_10_month_sma_sector_etfs over 6,727 sessions). Source (1958-2009): 11.4 bp a day on announcement days against 1.1 bp on others, t 3.77. Sub-period t -1.246, 1.925, 0.440. Largest single-day contributions are SPY in 2000-2002 (2000-10-13 +0.034, 2000-04-13 -0.033, 2000-03-16 +0.032); no bad bar. Long on 9.4% of value rows. Turnover 10.2% a session. Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — ETF, calendar and cross-asset strategies #21: country_momentum_country_etfs

Meaning. Cross-sectional country equity momentum implemented with country ETFs.

Ranking evidence. Tier D; latest ledger row 64; all recorded rows for this name: 64. Run date: 2026-11-05. Author: Ringo. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | the 18 developed-market country ETFs (iShares MSCI; SPY for the US) |
| Reference / project | Asness, Moskowitz & Pedersen 2013, Value and Momentum Everywhere, Journal of Finance 68(3) (country equity index momentum, MOM2-12) |
| Data and construction inputs | Daily adjusted closes of EWA, EWO, EWK, EWC, EDEN, EWQ, EWG, EWH, EWI, EWJ, EWN, ENOR, PGAL, EWP, EWD, EWL, EWU and SPY; SPY's exchange calendar for month ends |
| Requested period / constructor arguments | start=datetime(1998, 1, 1), end=None |
| Signal-to-position rule | # The paper's weights are the values, so the values are the positions
rule = None |
| Recorded sessions | 6983 |
| Full IC / return / alpha t | 0.740 / -0.981 / 0.860 |
| Best-six-month IC / return / alpha t | 3.157 / -3.050 / -2.784 |
| Largest correlation | -0.342 (mom_12m) |
| Sharpe / target buy-and-hold Sharpe | 0.190 / 0.240 |
| Recorded V3 screens passed | 3 |
| Backtest link | No completed backtest link recorded |

Recorded compute annotations. Asness, Moskowitz and Pedersen (2013), "Value and Momentum Everywhere", Journal of Finance 68(3): momentum across country equity; indices. Targets: the paper's 18 developed markets, each through its iShares MSCI country ETF (SPY for the US; Norway ENOR from; 2012, Denmark EDEN from 2012, Portugal PGAL 2013-2024). Value: MOM2-12, the past 12-month cumulative raw return skipping the; most recent month, from each ETF's last adjusted close in each month. Each month the countries with a value are [Abridged; full specification in companion CSV.]

Source test notes and limitations. Claude chat 2026-11-05, batch 6 (V3, project 38962264). Rule: the source's rank weights w = c (rank - mean rank), $1 long and $1 short, rebalanced monthly; the value is N x w and is the position (rule = None). Adaptation: iShares MSCI country ETFs stand in for the MSCI indices (Norway ENOR and Denmark EDEN from 2012, Portugal PGAL 2013-11 to 2024-02); QC's country ETF bars start 1998-01, so values start 1999-01. Look-ahead check passed (window ending 2012-06-04). 334 months, 15-18 countries; held 16 targets a session. 3/4: IC passed only through its best 6-month window (3.157, 2025-10-07 to 2026-04-28; full 0.74) and return only through its best window (-3.05, 2016-11-28 to 2017-05-31; full -0.981); alpha failed (0.86, best -2.784); copy check passed (-0.342 with mom_12m over 2,973 sessions). DATA PROBLEM: the return series is dominated by bad opens in QC's raw daily bars: EWI 2007-12-06 open and high 8000.00 (close 35.86), an open-to-open return of +224.5 then -0.996, which contributed -48.1 to one session's return while the book was short EWI; also EWA 2007-03-13 open 499.99 (close 24.16), EWI 2004-02-09 open 41.38 (close 20.79), EWK 2002-11-08 at about twice the price (open 19.68, close 20.00, against closes of 9.84 and 9.74 either side) and EWD 2000-09-14 open 13.31 (close 23.63). So the printed annual return (-1.704), Sharpe and sub-period rows are not meaningful; the IC is rank-based. Data Issues drafts needed (Ringo files). Balance: long 47.8%, short 47.8%; no session without both. Turnover 1.0% a session. Sharpe ratios before costs. Not 4/4, so no backtest.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Composite and ML strategies #1: Random Forest

Meaning. Averaged randomized trees use five fundamentals to forecast next-month excess return in a monthly walk-forward test.

Ranking evidence. Tier C; latest ledger row 200; all recorded rows for this name: 200. Run date: 2026-11-24. Author: Barbara Bai. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | Historical SPY holdings proxy; eligible industry peers |
| Reference / project | https://www.quantconnect.com/project/38981678/code |
| Data and construction inputs | Earnings yield, FCF yield, ROIC, revenue growth, debt/assets; Morningstar |
| Requested period / constructor arguments | Evaluation 2023–2025; RF prior labels only; >=60 months and 1,000 rows |
| Signal-to-position rule | Monthly walk-forward RandomForestRegressor; rf_rule |
| Recorded sessions | 730 |
| Full IC / return / alpha t | -0.267 / 1.481 / -0.730 |
| Best-six-month IC / return / alpha t | -2.042 / 2.469 / -2.253 |
| Largest correlation | 0.907 (faber_10_month_sma_sector_etfs) |
| Sharpe / target buy-and-hold Sharpe | 0.870 / 0.890 |
| Recorded V3 screens passed | 0/4 |
| Backtest link | No completed backtest link recorded |

Source test notes and limitations. TYPE: monthly walk-forward fundamental Random Forest; QuantConnect rerun 2026-11-24, project 38981678 research.ipynb cell 23. Evaluation 2023-2025, 730 tested sessions; missing monthly universe excluded. Fixed RF 200 trees, max_depth=5, min_samples_leaf=100; prior observed labels only. Full t-stats IC -0.267, return 1.481, alpha -0.730; best 126-session t-stats -2.042, 2.469, -2.253. All four screens fail (0/4); largest correlation 0.907 with faber_10_month_sma_sector_etfs. Before-cost annualized daily mean 6.7%; Sharpe 0.87 vs same-target buy-and-hold 0.89. Look-ahead consistency passed cutoff 2024-12-01; this does not certify vendor PIT data. Custom CalendarMonthlyResearch schedule; official screen code unchanged. Vendor filing/PIT and SPY proxy limitations remain. Screen JSON and Sharpe obtained before display output-size error; no costs backtest or factor submission.

Interpretation. Positive raw-return evidence does not translate into positive incremental alpha. Do not describe this as demonstrated alpha.

## Appendix B — Composite and ML strategies #2: Weighted fundamental score

Meaning. A fixed composite of earnings/FCF yields, ROIC, revenue growth and low debt/assets, combined through industry-relative ranks.

Ranking evidence. Tier C; latest ledger row 199; all recorded rows for this name: 199. Run date: 2026-11-24. Author: Barbara Bai. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | Historical SPY holdings proxy; eligible industry peers |
| Reference / project | https://www.quantconnect.com/project/38981678/code |
| Data and construction inputs | Earnings yield, FCF yield, ROIC, revenue growth, debt/assets; Morningstar |
| Requested period / constructor arguments | Evaluation 2023–2025; RF prior labels only; >=60 months and 1,000 rows |
| Signal-to-position rule | adjusted_trial_score / 100 |
| Recorded sessions | 730 |
| Full IC / return / alpha t | -0.073 / 1.547 / -0.852 |
| Best-six-month IC / return / alpha t | -1.576 / 2.531 / -2.105 |
| Largest correlation | 0.912 (faber_10_month_sma_sector_etfs) |
| Sharpe / target buy-and-hold Sharpe | 0.910 / 0.890 |
| Recorded V3 screens passed | 0/4 |
| Backtest link | No completed backtest link recorded |

Source test notes and limitations. TYPE: composite fundamental signal; rerun on QuantConnect 2026-11-24, project 38981678 research.ipynb cell 23. Evaluation 2023-2025; 730 tested sessions (missing monthly universe excluded). Source: captured V3 screens. Full t-stats IC -0.073, return 1.547, alpha -0.852; best 126-session t-stats -1.576, 2.531, -2.105. 0/4 screens pass; largest correlation 0.912 with faber_10_month_sma_sector_etfs. Before-cost annualized daily mean 6.7%; Sharpe 0.91 vs target buy-and-hold 0.89. Custom CalendarMonthlyResearch scheduling; official screen code unchanged, not a fully unmodified template. Five-feature weighted score; unresolved vendor PIT/filing and historical SPY-proxy limitations. No cost backtest or submission.

Interpretation. Positive raw-return evidence does not translate into positive incremental alpha. Do not describe this as demonstrated alpha.

## Appendix B — Composite and ML strategies #3: Decision Tree

Meaning. A nonlinear supervised tree maps ten fundamental/technical inputs to a monthly cross-sectional return rank; this is a composite predictor.

Ranking evidence. Tier D; latest ledger row 196; all recorded rows for this name: 196. Run date: 2026-11-20. Author: Barbara Bai. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | Up to 100 historical liquid large-cap US stocks; exclude financials/real estate |
| Reference / project | https://www.quantconnect.com/project/38981678/code |
| Data and construction inputs | Morningstar fundamentals + QC adjusted prices; 10 fundamental/technical features |
| Requested period / constructor arguments | Evaluation 2023–2025; monthly refit; prior 36–60 completed months; >=2,000 training rows |
| Signal-to-position rule | def rule(values):
    return values.copy() |
| Recorded sessions | 752 |
| Full IC / return / alpha t | -0.696 / -0.385 / 0.749 |
| Best-six-month IC / return / alpha t | -3.191 / -2.129 / 2.729 |
| Largest correlation | -0.285 (bid_ask_spread_cs) |
| Sharpe / target buy-and-hold Sharpe | 0.220 / 1.300 |
| Recorded V3 screens passed | 2/4 |
| Backtest link | No completed backtest link recorded |

Recorded compute return expression. return monthly_engine.compute(monthly_research, 'decision_tree')

Source test notes and limitations. TYPE: multi-feature ML long-short strategy/portfolio; distinct from frozen class strategy. Source: Monthly_Rebalanced_V3_Results.ipynb saved outputs. Original-direction annualized mean return -2.0366%; original-direction Sharpe -0.2231. Column R is official V3 direction-adjusted Sharpe (reversed because original mean <0). Gross 100%, net 0%; centered prediction ranks; 36 monthly signals. Training-label timing passed; copy passed; no full 4/4 pass. Before costs; retrospective, not pristine unseen test. No completed execution result verified. Ledger populated 2026-11-24 from preserved evidence; no new backtest run.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Composite and ML strategies #4: XGBoost

Meaning. Boosted decision trees combine ten fundamental/technical inputs into monthly cross-sectional forecasts; this is not a single economic factor.

Ranking evidence. Tier D; latest ledger row 197; all recorded rows for this name: 197. Run date: 2026-11-20. Author: Barbara Bai. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | Up to 100 historical liquid large-cap US stocks; exclude financials/real estate |
| Reference / project | https://www.quantconnect.com/project/38981678/code |
| Data and construction inputs | Morningstar fundamentals + QC adjusted prices; 10 fundamental/technical features |
| Requested period / constructor arguments | Evaluation 2023–2025; monthly refit; prior 36–60 completed months; >=2,000 training rows |
| Signal-to-position rule | def rule(values):
    return values.copy() |
| Recorded sessions | 752 |
| Full IC / return / alpha t | -1.369 / -0.826 / -0.144 |
| Best-six-month IC / return / alpha t | -1.984 / -1.923 / -2.011 |
| Largest correlation | -0.435 (mom_12m) |
| Sharpe / target buy-and-hold Sharpe | 0.480 / 1.300 |
| Recorded V3 screens passed | 1/4 |
| Backtest link | No completed backtest link recorded |

Recorded compute return expression. return monthly_engine.compute(monthly_research, 'xgboost')

Source test notes and limitations. TYPE: multi-feature ML long-short strategy/portfolio; distinct from frozen class strategy. Source: Monthly_Rebalanced_V3_Results.ipynb saved outputs. Original-direction annualized mean return -3.0174%; original-direction Sharpe -0.4783. Column R is official V3 direction-adjusted Sharpe (reversed because original mean <0). Gross 100%, net 0%; centered prediction ranks; 36 monthly signals. Training-label timing passed; copy passed; no full 4/4 pass. Before costs; retrospective, not pristine unseen test. No completed execution result verified. Ledger populated 2026-11-24 from preserved evidence; no new backtest run.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix B — Composite and ML strategies #5: LightGBM

Meaning. Leaf-wise gradient-boosted trees combine ten fundamental/technical inputs into monthly cross-sectional forecasts.

Ranking evidence. Tier D; latest ledger row 198; all recorded rows for this name: 198. Run date: 2026-11-20. Author: Barbara Bai. This is a review priority, not a recommendation.

| Test detail | Recorded specification |
| --- | --- |
| Target universe | Up to 100 historical liquid large-cap US stocks; exclude financials/real estate |
| Reference / project | https://www.quantconnect.com/project/38981678/code |
| Data and construction inputs | Morningstar fundamentals + QC adjusted prices; 10 fundamental/technical features |
| Requested period / constructor arguments | Evaluation 2023–2025; monthly refit; prior 36–60 completed months; >=2,000 training rows |
| Signal-to-position rule | def rule(values):
    return values.copy() |
| Recorded sessions | 752 |
| Full IC / return / alpha t | -1.807 / -0.874 / -1.172 |
| Best-six-month IC / return / alpha t | -2.718 / -1.900 / -2.668 |
| Largest correlation | -0.477 (mom_12m) |
| Sharpe / target buy-and-hold Sharpe | 0.510 / 1.300 |
| Recorded V3 screens passed | 1/4 |
| Backtest link | No completed backtest link recorded |

Recorded compute return expression. return monthly_engine.compute(monthly_research, 'lightgbm')

Source test notes and limitations. TYPE: multi-feature ML long-short strategy/portfolio; distinct from frozen class strategy. Source: Monthly_Rebalanced_V3_Results.ipynb saved outputs. Original-direction annualized mean return -2.7883%; original-direction Sharpe -0.5058. Column R is official V3 direction-adjusted Sharpe (reversed because original mean <0). Gross 100%, net 0%; centered prediction ranks; 36 monthly signals. Training-label timing passed; copy passed; no full 4/4 pass. Before costs; retrospective, not pristine unseen test. No completed execution result verified. Ledger populated 2026-11-24 from preserved evidence; no new backtest run.

Interpretation. The recorded position rule has nonpositive full-period return evidence. Best-window success does not repair that full-period result.

## Appendix C. Every ledger record, including reruns and incomplete placeholders

This table preserves every named row; no unsuccessful run is dropped. Latest means the last recorded occurrence for the same name. Earlier records can differ because of longer samples, corrected datasets, position rules, or template versions. The row links are retained in the companion CSV, with full compute/rule text and source notes. A blank placeholder is not counted as a completed test.

| Sheet row | Implementation | Latest? | Full IC t | Full return t | Full alpha t | Recorded pass count |
| --- | --- | --- | --- | --- | --- | --- |
| 2 | faber_10_month_sma_sector_etfs | Yes | 0.151 | 3.653 | 2.255 | 4 |
| 3 | tsmom_12m_sp1500 | Yes | -2.560 | 0.024 | 0.351 | 1 |
| 4 | IndRetBig_SPY_FF48_monthly | Earlier run | -2.280 | -0.725 | -0.445 | 4/4 |
| 5 | short_interest_finra_spy_quintiles | Yes | -1.577 | 0.848 | 2.263 | 4/4 |
| 6 | ShareVol | Earlier run | -0.738 | -1.099 | 0.328 | 1/4 |
| 7 | dNoa | Earlier run | 0.498 | -0.303 | 0.207 | 3/4 |
| 8 | DelCOA | Earlier run | 0.417 | 0.962 | 1.516 | 3/4 |
| 9 | CompositeDebtIssuance | Earlier run | -0.256 | 1.047 | -0.261 | 1/4 |
| 10 | AssetGrowth | Earlier run | 0.056 | 0.586 | 0.479 | 3/4 |
| 11 | DelFINL | Earlier run | Not recorded | Not recorded | Not recorded | Not recorded |
| 12 | DelFINL | Earlier run | 0.562 | 0.897 | 0.918 | 3/4 |
| 13 | InvestPPEInv | Earlier run | -1.221 | -0.008 | -0.522 | 4/4 |
| 14 | ShareIss1Y | Earlier run | 0.247 | 1.901 | -0.034 | 4/4 |
| 15 | PriceDelaySlope | Earlier run | -0.811 | -1.194 | -0.781 | 3/4 |
| 16 | PriceDelayTstat | Earlier run | -0.833 | -1.226 | -0.819 | 3/4 |
| 17 | BetaFP | Earlier run | -0.421 | 3.596 | Not recorded | 2/4 |
| 18 | MomSeason11YrPlus | Earlier run | 1.913 | 2.526 | 1.441 | 3/4 |
| 19 | MaxRet | Yes | -1.063 | -1.264 | -0.208 | 46057 [unparsed source value; verify cell formatting] |
| 20 | technical_mom_6m | Yes | 0.615 | -0.474 | 0.239 | 1 |
| 21 | technical_mr_reversal_13m_18m | Earlier run | 0.636 | 0.658 | 0.245 | 3 |
| 22 | technical_return_skew_1m | Earlier run | 1.046 | -0.818 | -0.176 | 1 |
| 23 | technical_volume_sd_36m | Earlier run | 0.426 | -0.344 | 1.005 | 3 |
| 24 | technical_bid_ask_spread_cs | Earlier run | 0.062 | 1.161 | -1.008 | 4 |
| 25 | technical_mr_reversal_13m_18m | Yes | 0.636 | 0.975 | 0.589 | 3 |
| 26 | technical_return_skew_1m | Yes | 1.046 | -0.361 | -0.008 | 1 |
| 27 | technical_volume_sd_36m | Yes | 0.426 | -0.600 | 0.759 | 4 |
| 28 | technical_bid_ask_spread_cs | Yes | 0.062 | 1.461 | -0.491 | 4 |
| 29 | fundamental_gross_profits_to_assets | Yes | 0.096 | 0.322 | 0.630 | 4 |
| 30 | technical_52_week_high_ratio | Yes | -0.447 | -1.388 | 0.384 | 2 |
| 31 | fundamental_inventory_change_to_assets | Earlier run | 0.078 | 0.507 | 0.466 | 3 |
| 32 | fundamental_operating_profits_to_equity | Yes | -0.076 | -0.454 | 0.567 | 3 |
| 33 | fundamental_cash_based_operating_profitability | Yes | 0.302 | 2.177 | 3.055 | 4 |
| 34 | fundamental_investment_to_revenue_vs_own_mean | Yes | -0.063 | 0.734 | 0.259 | 4 |
| 35 | fundamental_cash_to_assets_quarterly | Earlier run | -0.454 | 1.777 | 0.752 | 2 |
| 36 | fundamental_earnings_surprise_sue | Yes | 2.228 | 0.051 | 0.594 | 2 |
| 37 | fundamental_revenue_surprise | Yes | 0.712 | 0.461 | 0.780 | 3 |
| 38 | fundamental_earnings_increase_streak | Earlier run | 0.965 | 3.485 | 0.518 | 4 |
| 39 | fundamental_rd_to_market_value | Yes | 2.469 | 3.436 | 2.410 | 4 |
| 40 | fundamental_operating_profitability_rd_adjusted | Yes | -0.127 | 1.561 | 2.710 | 4 |
| 41 | fundamental_sales_growth_minus_overhead_growth | Yes | -0.287 | -0.343 | -0.428 | 3 |
| 42 | fundamental_sales_growth_minus_inventory_growth | Yes | -0.476 | -1.301 | -1.071 | 3 |
| 43 | fundamental_sales_to_price | Yes | 3.390 | 1.071 | 0.178 | 4 |
| 44 | fundamental_cash_productivity | Yes | 1.287 | 0.996 | 0.927 | 3 |
| 45 | fundamental_deferred_revenue_change_to_assets | Yes | 0.975 | 2.524 | 1.702 | 3 |
| 46 | fundamental_composite_equity_issuance_5y | Yes | 0.054 | 2.493 | 2.467 | 4 |
| 47 | streversal_spy_monthly_deciles | Yes | 0.372 | 1.099 | -0.002 | 2 |
| 48 | momseason_06_10y_spy_monthly_deciles | Yes | -0.158 | 0.426 | 0.241 | 4 |
| 49 | chtax_spy_quarterly_deciles | Yes | 0.043 | -0.211 | -0.391 | 3 |
| 50 | delequ_spy_annual_quintiles | Yes | 0.728 | 1.477 | 1.671 | 1 |
| 51 | momoffseason_2_5y_spy_monthly_deciles | Yes | -0.064 | 0.234 | -0.063 | 2 |
| 52 | fundamental_intangible_return_bm | Yes | 1.965 | -1.016 | -2.147 | 4 |
| 53 | fundamental_intangible_return_cfp | Earlier run | 2.159 | 0.308 | -0.555 | 4 |
| 54 | fundamental_intangible_return_cfp | Yes | 2.232 | 0.373 | -0.537 | 4 |
| 55 | lo_mackinlay_weekly_contrarian | Yes | 1.030 | 2.003 | 1.428 | 3 |
| 56 | fundamental_inventory_change_to_assets | Yes | 0.158 | -0.030 | 0.591 | 2 |
| 57 | fundamental_cash_to_assets_quarterly | Yes | -0.339 | 0.294 | -0.463 | 2 |
| 58 | fundamental_earnings_increase_streak | Yes | 1.058 | -0.116 | -0.106 | 3 |
| 59 | halloween_indicator_spy | Yes | 1.383 | 2.717 | 0.888 | 3 |
| 60 | turn_of_month_spy | Yes | 1.155 | 1.918 | 0.770 | 3 |
| 61 | january_small_cap_pair_iwm_spy | Yes | -0.878 | -0.134 | -0.375 | 2 |
| 62 | industry_momentum_sector_etfs | Yes | 2.737 | 0.403 | 0.299 | 2 |
| 63 | volatility_managed_spy | Yes | -0.866 | 2.909 | 0.312 | 3 |
| 64 | country_momentum_country_etfs | Yes | 0.740 | -0.981 | 0.860 | 3 |
| 65 | variance_risk_premium_spy | Yes | 1.729 | 0.771 | 0.242 | 2 |
| 66 | vix_futures_roll_vixy | Yes | -1.476 | 1.654 | 1.834 | 2 |
| 67 | speculative_pressure_commodity_etfs | Yes | 1.857 | 3.665 | 3.387 | 4 |
| 68 | stat_arb_sector_etf_residuals | Yes | 2.029 | 1.708 | 1.561 | 4 |
| 69 | amihud_illiquidity_spy | Yes | 5.737 | 1.123 | 1.463 | 1 |
| 70 | sloan_accruals_spy | Yes | -0.245 | 0.703 | 0.924 | 1 |
| 71 | basu_earnings_yield_spy | Yes | 0.400 | -0.209 | -2.001 | 1 |
| 72 | shorting_flows_spy | Yes | 0.207 | 2.062 | 1.199 | 0 |
| 73 | operating_leverage_spy | Yes | -0.063 | -0.547 | 0.788 | 1 |
| 74 | hiring_rate_spy | Yes | -0.452 | -0.111 | 1.742 | 3 |
| 75 | ohlson_oscore_spy | Yes | -1.618 | -0.969 | -2.576 | 3 |
| 76 | piotroski_fscore_spy | Yes | -0.154 | 1.266 | 1.457 | 3 |
| 77 | earnings_announcement_premium_spy | Earlier run | 0.312 | -2.892 | -1.631 | 4 |
| 78 | earnings_announcement_premium_spy | Yes | -1.955 | -1.403 | 0.846 | 3 |
| 79 | treasury_forward_spread_etfs | Yes | 1.337 | 0.834 | 0.798 | 4 |
| 80 | commodity_skewness_etfs | Yes | 0.540 | 2.018 | 1.887 | 3 |
| 81 | lunar_phase_country_etfs | Yes | 1.130 | 1.202 | 0.582 | 4 |
| 82 | commodity_momentum_etfs | Yes | 0.568 | 1.472 | 1.421 | 4 |
| 83 | treasury_auction_cycle_etfs | Yes | 1.910 | 0.884 | 0.610 | 4 |
| 84 | within_industry_reversal_spy | Yes | 0.485 | 0.184 | -0.116 | 2 |
| 85 | pre_holiday_spy | Yes | 0.969 | 1.541 | 0.958 | 1 |
| 86 | macro_announcement_premium_etfs | Yes | -0.591 | -0.109 | -0.638 | 2 |
| 87 | currency_momentum_etfs | Yes | 0.447 | -0.344 | -0.262 | 1 |
| 88 | commodity_value_etfs | Yes | -0.427 | 0.086 | 0.152 | 3 |
| 89 | dividend_month_premium_spy | Earlier run | 1.646 | 0.650 | 0.940 | 3 |
| 90 | dividend_month_premium_spy | Yes | 1.671 | 0.734 | 1.035 | 3 |
| 91 | fundamental_net_operating_assets | Yes | 1.000 | 3.228 | 1.863 | 3 |
| 92 | fundamental_return_on_assets_quarterly | Yes | -0.449 | 0.027 | -0.494 | 3 |
| 93 | fundamental_unexpected_rd_increase | Yes | 0.763 | -0.054 | -1.044 | 1 |
| 94 | fundamental_debt_issuance | Yes | 0.330 | 0.429 | -0.764 | 1 |
| 95 | fundamental_net_debt_financing | Yes | -0.169 | 0.129 | 0.103 | 1 |
| 96 | fundamental_enterprise_multiple | Yes | 1.774 | 0.381 | -0.280 | 3 |
| 97 | fundamental_total_accruals | Yes | 0.012 | 1.063 | 1.606 | 3 |
| 98 | fundamental_change_net_financial_assets | Yes | 0.224 | 1.620 | 0.979 | 2 |
| 99 | fundamental_book_to_december_market | Yes | 1.266 | -0.076 | 0.234 | 3 |
| 100 | fundamental_net_external_financing | Yes | -0.299 | 1.730 | 0.849 | 2 |
| 101 | fundamental_assets_to_market | Yes | 2.814 | -0.103 | 0.429 | 4 |
| 102 | fundamental_book_equity_growth | Yes | 0.762 | 2.149 | 3.735 | 4 |
| 103 | fundamental_book_leverage | Yes | -0.739 | 0.018 | 0.088 | 1 |
| 104 | fundamental_change_net_noncurrent_operating_assets | Yes | 0.594 | 2.173 | 1.649 | 1 |
| 105 | fundamental_change_asset_turnover | Yes | -0.454 | -0.340 | -0.977 | 3 |
| 106 | fundamental_capex_growth_two_year | Yes | -0.080 | 0.463 | 0.938 | 2 |
| 107 | fundamental_capex_growth_three_year | Yes | 1.018 | 0.929 | 2.109 | 2 |
| 108 | fundamental_change_net_working_capital | Yes | 1.213 | 0.832 | 0.636 | 2 |
| 109 | fundamental_return_on_equity | Yes | -0.508 | -0.052 | -1.542 | 3 |
| 110 | fundamental_change_current_operating_liabilities | Yes | -0.004 | -0.201 | 1.069 | 1 |
| 111 | fundamental_leverage_component_book_to_market | Yes | -2.604 | 0.816 | -0.382 | 2 |
| 112 | fundamental_enterprise_book_to_market | Yes | -0.903 | 1.345 | 1.114 | 2 |
| 113 | fundamental_market_leverage | Yes | 3.155 | 0.127 | 0.800 | 3 |
| 114 | fundamental_payout_yield | Yes | 1.831 | 1.907 | 1.479 | 2 |
| 115 | fundamental_taxable_income_to_income | Yes | 1.903 | 1.061 | 0.948 | 3 |
| 116 | fundamental_net_equity_financing | Yes | -0.135 | 1.827 | 1.399 | 2 |
| 117 | fundamental_change_long_term_investment | Yes | -0.223 | 1.046 | 1.392 | 1 |
| 118 | fundamental_cash_flow_to_market | Yes | 2.471 | 1.535 | 0.339 | 2 |
| 119 | fundamental_percent_operating_accruals | Yes | 1.761 | 0.136 | 0.548 | 2 |
| 120 | fundamental_percent_total_accruals | Yes | 0.159 | 0.839 | 1.351 | 1 |
| 121 | fundamental_net_payout_yield | Yes | 2.363 | 2.142 | 1.097 | 3 |
| 122 | fundamental_operating_cash_flow_to_price | Yes | 1.627 | 0.521 | 0.279 | 3 |
| 123 | fundamental_earnings_consistency | Yes | 0.371 | 1.519 | 0.367 | 2 |
| 124 | fundamental_cash_flow_to_price_variance | Yes | -1.277 | -0.586 | 0.956 | 3 |
| 125 | fundamental_net_debt_to_price | Yes | -2.338 | 1.228 | 0.847 | 4 |
| 126 | fundamental_book_to_market_stattman | Yes | 1.696 | 0.657 | 0.869 | 2 |
| 127 | fundamental_revenue_growth_rank | Yes | 0.754 | 1.600 | 1.356 | 2 |
| 128 | fundamental_long_term_operating_asset_growth | Yes | 0.134 | 0.483 | 0.184 | 3 |
| 129 | fundamental_accruals_book_to_market | Yes | -0.778 | -1.390 | -1.706 | 2 |
| 130 | fundamental_share_repurchase | Yes | 0.209 | 2.602 | 1.682 | 1 |
| 131 | fundamental_tangibility | Yes | -0.060 | 2.361 | 0.126 | 3 |
| 132 | price_momentum_seasonality | Yes | -1.189 | -0.590 | -0.896 | 2 |
| 133 | liquidity_volume_to_market_value | Yes | -2.532 | 1.241 | 2.943 | 3 |
| 134 | liquidity_zero_trade_days_1m | Yes | -1.537 | 0.895 | 1.890 | 2 |
| 135 | liquidity_zero_trade_days_6m | Yes | -1.531 | 0.082 | 1.522 | 3 |
| 136 | liquidity_zero_trade_days_12m | Yes | -2.013 | 0.418 | 2.283 | 3 |
| 137 | price_momentum_reversal | Yes | 0.302 | 0.684 | 0.742 | 3 |
| 138 | price_momentum_volume | Yes | 0.431 | -0.202 | -0.962 | 2 |
| 139 | price_industry_momentum | Yes | -0.022 | 0.569 | -1.181 | 2 |
| 140 | price_firm_age_momentum | Yes | -1.160 | 0.189 | -0.952 | 3 |
| 141 | fundamental_share_issuance_5y | Yes | 0.603 | 3.151 | 2.242 | 2 |
| 142 | fundamental_capex_change_industry_adjusted | Yes | -0.195 | -0.162 | -0.874 | 4 |
| 143 | fundamental_real_estate_share_industry_adjusted | Yes | 0.320 | -0.230 | -0.375 | 2 |
| 144 | fundamental_intangible_return_earnings | Yes | 1.227 | 0.764 | 1.385 | 3 |
| 145 | fundamental_intangible_return_sales | Yes | 2.094 | 0.531 | 0.031 | 4 |
| 146 | fundamental_equity_duration | Yes | 1.876 | -0.360 | -1.325 | 4 |
| 147 | price_trend_factor | Yes | 0.709 | 0.273 | 0.077 | 4 |
| 148 | fundamental_earnings_surprise_big_firms | Yes | 0.781 | 0.390 | 0.743 | 2 |
| 149 | fundamental_abnormal_accruals | Yes | 0.148 | 1.238 | 0.577 | 3 |
| 150 | price_residual_momentum_ff3 | Yes | 0.452 | 0.752 | -0.209 | 2 |
| 151 | fundamental_inventory_growth | Yes | 1.442 | 0.003 | 0.628 | 3 |
| 152 | price_dividend_yield_expected_class | Yes | 2.077 | 0.127 | 1.353 | 2 |
| 153 | fundamental_real_dirty_surplus | Yes | -0.188 | 1.591 | 1.441 | 3 |
| 154 | fundamental_efficient_frontier | Yes | 0.834 | -0.387 | -0.420 | 3 |
| 155 | price_momentum_off_season_6y_10y | Yes | 3.604 | 3.317 | 3.549 | 4 |
| 156 | price_momentum_season_16y_20y | Yes | 1.843 | 1.829 | 0.711 | 3 |
| 157 | fundamental_convertible_debt | Yes | -1.204 | -1.519 | -1.203 | 4 |
| 158 | price_idiosyncratic_skewness_ff3_1m | Yes | 1.723 | -0.448 | -0.053 | 4 |
| 159 | price_beta_vix_change | Yes | -0.957 | 0.586 | -0.386 | 4 |
| 160 | liquidity_turnover_volatility_36m | Yes | 0.243 | -0.722 | -0.208 | 2 |
| 161 | price_delay_r2 | Yes | -0.864 | 0.734 | 0.792 | 2 |
| 162 | price_momentum_off_season_16y_20y | Yes | 1.086 | -0.384 | 0.540 | 1 |
| 163 | price_long_run_reversal_13m_36m | Yes | 1.205 | 0.965 | 1.602 | 4 |
| 164 | price_idiosyncratic_volatility_ff3_1m | Yes | 0.978 | -1.209 | 0.360 | 0 |
| 165 | price_log_market_value | Yes | 5.358 | 0.221 | 1.674 | 2 |
| 166 | price_log_share_price | Yes | 4.867 | 1.169 | 1.195 | 2 |
| 167 | liquidity_dollar_volume_lag2 | Yes | 3.866 | 0.759 | 2.240 | 2 |
| 168 | price_realized_volatility_1m | Yes | 0.124 | -1.379 | 0.772 | 1 |
| 169 | fundamental_organizational_capital | Yes | -0.637 | 2.657 | 2.593 | 4 |
| 170 | price_coskewness_daily_12m | Yes | -1.136 | 0.411 | -2.012 | 3 |
| 171 | price_idiosyncratic_volatility_capm_252d | Yes | -1.394 | -1.093 | 0.044 | 3 |
| 172 | fundamental_rd_ability | Yes | 0.775 | 1.189 | -0.402 | 1 |
| 173 | price_beta_equal_weighted_market_60m | Yes | -0.178 | 0.905 | -1.403 | 2 |
| 174 | price_beta_tail_risk | Yes | 0.374 | 0.973 | -0.966 | 3 |
| 175 | price_coskewness_monthly_60m | Yes | -0.345 | 0.309 | 1.845 | 2 |
| 176 | price_momentum_off_season_11y_15y | Yes | 1.027 | 1.199 | 0.859 | 4 |
| 177 | rd_capital_to_assets_small_us | Yes | 0.977 | -1.134 | 0.362 | 2 |
| 178 | IndRetBig_SPY_FF48_monthly | Earlier run | -2.388 | -0.877 | -0.308 | 2/4 |
| 179 | ShareVol | Earlier run | -0.560 | -1.135 | 0.550 | 1/4 |
| 180 | dNoa | Earlier run | 0.467 | -0.197 | 0.443 | 2/4 |
| 181 | DelCOA | Earlier run | 0.360 | 1.095 | 2.871 | 3/4 |
| 182 | CompositeDebtIssuance | Earlier run | -0.205 | 0.858 | -0.068 | 1/4 |
| 183 | IndRetBig_SPY_FF48_monthly | Yes | -2.375 | -0.866 | -0.297 | 2/4 |
| 184 | ShareVol | Yes | -0.560 | -1.200 | 0.549 | 1/4 |
| 185 | dNoa | Yes | 0.458 | -0.194 | 0.432 | 2/4 |
| 186 | DelCOA | Yes | 0.359 | 1.115 | 2.846 | 3/4 |
| 187 | CompositeDebtIssuance | Yes | -0.205 | 0.859 | -0.069 | 1/4 |
| 188 | AssetGrowth | Yes | 0.015 | 0.603 | 0.556 | 2/4 |
| 189 | DelFINL | Yes | 0.551 | 0.881 | 0.746 | 2/4 |
| 190 | InvestPPEInv | Yes | -1.217 | 0.079 | -0.120 | 2/4 |
| 191 | ShareIss1Y | Yes | 0.258 | 1.873 | -0.177 | 2/4 |
| 192 | PriceDelaySlope | Yes | -0.872 | -1.247 | -1.213 | 3/4 |
| 193 | PriceDelayTstat | Yes | -0.900 | -1.258 | -1.217 | 3/4 |
| 194 | BetaFP | Yes | -0.431 | 3.565 | Not recorded | 1/4 |
| 195 | MomSeason11YrPlus | Yes | 1.707 | 2.348 | 1.204 | 4/4 |
| 196 | Decision Tree | Yes | -0.696 | -0.385 | 0.749 | 2/4 |
| 197 | XGBoost | Yes | -1.369 | -0.826 | -0.144 | 1/4 |
| 198 | LightGBM | Yes | -1.807 | -0.874 | -1.172 | 1/4 |
| 199 | Weighted fundamental score | Yes | -0.073 | 1.547 | -0.852 | 0/4 |
| 200 | Random Forest | Yes | -0.267 | 1.481 | -0.730 | 0/4 |
| 201 | Mom12m | Yes | -2.937 | 0.297 | -3.042 | 1/4 |
| 202 | IntMom | Yes | -1.505 | 0.107 | -2.493 | 0/4 |
| 203 | Mom12mOffSeason | Yes | -2.440 | 0.467 | -2.319 | 0/4 |
| 204 | MomSeasonShort | Yes | -0.262 | 0.530 | -1.267 | 1/4 |
| 205 | VolumeTrend | Yes | -0.936 | 1.085 | 1.094 | 2/4 |

## Appendix D. OpenAP coverage crosswalk and untested exclusions

| Acronym / explanation | Coverage status | Historical sheet rows | New test link |
| --- | --- | --- | --- |
| AbnormalAccruals — Abnormal Accruals | RECORDED_TEST_OR_ADAPTATION | 149 |  |
| Accruals — Accruals | RECORDED_TEST_OR_ADAPTATION | 70 |  |
| AccrualsBM — Book-to-market and accruals | RECORDED_TEST_OR_ADAPTATION | 129 |  |
| AM — Total assets to market | RECORDED_TEST_OR_ADAPTATION | 101 |  |
| AssetGrowth — Asset growth | RECORDED_TEST_OR_ADAPTATION | 10, 188 |  |
| BetaTailRisk — Tail risk beta | RECORDED_TEST_OR_ADAPTATION | 174 |  |
| betaVIX — Systematic volatility | RECORDED_TEST_OR_ADAPTATION | 159 |  |
| BM — Book to market, original (Stattman 1980) | RECORDED_TEST_OR_ADAPTATION | 52, 53, 126 |  |
| BMdec — Book to market using December ME | RECORDED_TEST_OR_ADAPTATION | 99 |  |
| BookLeverage — Book leverage (annual) | RECORDED_TEST_OR_ADAPTATION | 103 |  |
| BPEBM — Leverage component of BM | RECORDED_TEST_OR_ADAPTATION | 111 |  |
| Cash — Cash to assets | RECORDED_TEST_OR_ADAPTATION | 35, 44, 57, 70 |  |
| CashProd — Cash Productivity | RECORDED_TEST_OR_ADAPTATION | 44 |  |
| CBOperProf — Cash-based operating profitability | RECORDED_TEST_OR_ADAPTATION | 33 |  |
| CF — Cash flow to market | RECORDED_TEST_OR_ADAPTATION | 118, 142 |  |
| cfp — Operating Cash flows to price | RECORDED_TEST_OR_ADAPTATION | 118, 122, 144, 145, 152 |  |
| ChAssetTurnover — Change in Asset Turnover | RECORDED_TEST_OR_ADAPTATION | 105 |  |
| ChEQ — Growth in book equity | RECORDED_TEST_OR_ADAPTATION | 102 |  |
| ChInv — Inventory Growth | RECORDED_TEST_OR_ADAPTATION | 31, 56 |  |
| ChInvIA — Change in capital inv (ind adj) | RECORDED_TEST_OR_ADAPTATION | 142 |  |
| ChNNCOA — Change in Net Noncurrent Op Assets | RECORDED_TEST_OR_ADAPTATION | 104 |  |
| ChNWC — Change in Net Working Capital | RECORDED_TEST_OR_ADAPTATION | 108 |  |
| ChTax — Change in Taxes | RECORDED_TEST_OR_ADAPTATION | 49 |  |
| CompEquIss — Composite equity issuance | RECORDED_TEST_OR_ADAPTATION | 46 |  |
| CompositeDebtIssuance — Composite debt issuance | RECORDED_TEST_OR_ADAPTATION | 9, 182, 187 |  |
| ConvDebt — Convertible debt indicator | RECORDED_TEST_OR_ADAPTATION | 157 |  |
| CoskewACX — Coskewness using daily returns | RECORDED_TEST_OR_ADAPTATION | 170 |  |
| DelCOA — Change in current operating assets | RECORDED_TEST_OR_ADAPTATION | 8, 181, 186 |  |
| DelCOL — Change in current operating liabilities | RECORDED_TEST_OR_ADAPTATION | 110 |  |
| DelEqu — Change in equity to assets | RECORDED_TEST_OR_ADAPTATION | 50 |  |
| DelFINL — Change in financial liabilities | RECORDED_TEST_OR_ADAPTATION | 11, 12, 189 |  |
| DelLTI — Change in long-term investment | RECORDED_TEST_OR_ADAPTATION | 117 |  |
| DelNetFin — Change in net financial assets | RECORDED_TEST_OR_ADAPTATION | 98 |  |
| DivSeason — Dividend seasonality | RECORDED_TEST_OR_ADAPTATION | 89, 90 |  |
| DivYieldST — Predicted div yield next month | RECORDED_TEST_OR_ADAPTATION | 152 |  |
| dNoa — change in net operating assets | RECORDED_TEST_OR_ADAPTATION | 7, 180, 185 |  |
| DolVol — Past trading volume | RECORDED_TEST_OR_ADAPTATION | 167 |  |
| EarningsConsistency — Earnings consistency | RECORDED_TEST_OR_ADAPTATION | 123 |  |
| EarningsSurprise — Earnings Surprise | RECORDED_TEST_OR_ADAPTATION | 36 |  |
| EarnSupBig — Earnings surprise of big firms | RECORDED_TEST_OR_ADAPTATION | 148 |  |
| EBM — Enterprise component of BM | RECORDED_TEST_OR_ADAPTATION | 112 |  |
| EntMult — Enterprise Multiple | RECORDED_TEST_OR_ADAPTATION | 96 |  |
| EP — Earnings-to-Price Ratio | RECORDED_TEST_OR_ADAPTATION | 71 |  |
| EquityDuration — Equity Duration | RECORDED_TEST_OR_ADAPTATION | 146 |  |
| FirmAgeMom — Firm Age - Momentum | RECORDED_TEST_OR_ADAPTATION | 140 |  |
| Frontier — Efficient frontier index | RECORDED_TEST_OR_ADAPTATION | 154 |  |
| GP — gross profits / total assets | RECORDED_TEST_OR_ADAPTATION | 29 |  |
| grcapx — Change in capex (two years) | RECORDED_TEST_OR_ADAPTATION | 106 |  |
| grcapx3y — Change in capex (three years) | RECORDED_TEST_OR_ADAPTATION | 107 |  |
| hire — Employment growth | RECORDED_TEST_OR_ADAPTATION | 74 |  |
| IdioVol3F — Idiosyncratic risk (3 factor) | RECORDED_TEST_OR_ADAPTATION | 164 |  |
| IdioVolAHT — Idiosyncratic risk (AHT) | RECORDED_TEST_OR_ADAPTATION | 171 |  |
| Illiquidity — Amihud's illiquidity | RECORDED_TEST_OR_ADAPTATION | 69 |  |
| IndMom — Industry Momentum | RECORDED_TEST_OR_ADAPTATION | 139 |  |
| IndRetBig — Industry return of big firms | RECORDED_TEST_OR_ADAPTATION | 4, 178, 183 |  |
| IntanBM — Intangible return using BM | RECORDED_TEST_OR_ADAPTATION | 52, 53, 54, 145 |  |
| IntanCFP — Intangible return using CFtoP | RECORDED_TEST_OR_ADAPTATION | 52, 53, 54, 145 |  |
| IntanEP — Intangible return using EP | RECORDED_TEST_OR_ADAPTATION | 52, 53, 54, 144, 145 |  |
| IntanSP — Intangible return using Sale2P | RECORDED_TEST_OR_ADAPTATION | 52, 53, 54, 145 |  |
| IntMom — Intermediate Momentum | TESTED_SCREEN_FAILED |  | https://www.quantconnect.com/project/40272767/6d677df15f01eaad60cc901dba05ba6d |
| Investment — Investment to revenue | RECORDED_TEST_OR_ADAPTATION | 34, 71, 74 |  |
| InvestPPEInv — change in ppe and inv/assets | RECORDED_TEST_OR_ADAPTATION | 13, 190 |  |
| InvGrowth — Inventory Growth | RECORDED_TEST_OR_ADAPTATION | 151 |  |
| Leverage — Market leverage | RECORDED_TEST_OR_ADAPTATION | 73, 113 |  |
| LRreversal — Long-run reversal | RECORDED_TEST_OR_ADAPTATION | 163 |  |
| MaxRet — Maximum return over month | RECORDED_TEST_OR_ADAPTATION | 19 |  |
| MeanRankRevGrowth — Revenue Growth Rank | RECORDED_TEST_OR_ADAPTATION | 127 |  |
| Mom12m — Momentum (12 month) | TESTED_SCREEN_FAILED |  | https://www.quantconnect.com/project/40272767/10dd4544157b62ca0f1e5615a7bb36db |
| Mom12mOffSeason — Momentum without the seasonal part | TESTED_SCREEN_FAILED |  | https://www.quantconnect.com/project/40272767/e5c6b4cc5f259681d32099e784a597d2 |
| Mom6m — Momentum (6 month) | RECORDED_TEST_OR_ADAPTATION | 20 |  |
| MomOffSeason — Off season long-term reversal | RECORDED_TEST_OR_ADAPTATION | 51 |  |
| MomOffSeason06YrPlus — Off season reversal years 6 to 10 | RECORDED_TEST_OR_ADAPTATION | 155 |  |
| MomOffSeason16YrPlus — Off season reversal years 16 to 20 | RECORDED_TEST_OR_ADAPTATION | 162 |  |
| MomRev — Momentum and LT Reversal | RECORDED_TEST_OR_ADAPTATION | 137 |  |
| MomSeason — Return seasonality years 2 to 5 | RECORDED_TEST_OR_ADAPTATION | 132 |  |
| MomSeason06YrPlus — Return seasonality years 6 to 10 | RECORDED_TEST_OR_ADAPTATION | 48 |  |
| MomSeason11YrPlus — Return seasonality years 11 to 15 | RECORDED_TEST_OR_ADAPTATION | 18, 195 |  |
| MomSeason16YrPlus — Return seasonality years 16 to 20 | RECORDED_TEST_OR_ADAPTATION | 156 |  |
| MomSeasonShort — Return seasonality last year | TESTED_SCREEN_FAILED |  | https://www.quantconnect.com/project/40272767/d30c01fc8a154c67414dce3547848fdb |
| MomVol — Momentum in high volume stocks | RECORDED_TEST_OR_ADAPTATION | 138 |  |
| NetDebtFinance — Net debt financing | RECORDED_TEST_OR_ADAPTATION | 95 |  |
| NetDebtPrice — Net debt to price | RECORDED_TEST_OR_ADAPTATION | 125 |  |
| NetEquityFinance — Net equity financing | RECORDED_TEST_OR_ADAPTATION | 116 |  |
| NetPayoutYield — Net Payout Yield | RECORDED_TEST_OR_ADAPTATION | 121 |  |
| NOA — Net Operating Assets | RECORDED_TEST_OR_ADAPTATION | 7, 91 |  |
| OPLeverage — Operating leverage | RECORDED_TEST_OR_ADAPTATION | 73 |  |
| OrgCap — Organizational capital | RECORDED_TEST_OR_ADAPTATION | 169 |  |
| OScore — O Score | RECORDED_TEST_OR_ADAPTATION | 75 |  |
| PayoutYield — Payout Yield | RECORDED_TEST_OR_ADAPTATION | 114 |  |
| PctAcc — Percent Operating Accruals | RECORDED_TEST_OR_ADAPTATION | 119 |  |
| PctTotAcc — Percent Total Accruals | RECORDED_TEST_OR_ADAPTATION | 120 |  |
| Price — Price | RECORDED_TEST_OR_ADAPTATION | 36, 37, 38, 46, 54, 71, 166 |  |
| PriceDelayRsq — Price delay r square | RECORDED_TEST_OR_ADAPTATION | 15, 16, 161, 192, 193 |  |
| PS — Piotroski F-score | RECORDED_TEST_OR_ADAPTATION | 76 |  |
| RD — R&D over market cap | RECORDED_TEST_OR_ADAPTATION | 39 |  |
| RDAbility — R&D ability | RECORDED_TEST_OR_ADAPTATION | 172 |  |
| RDcap — R&D capital-to-assets | RECORDED_TEST_OR_ADAPTATION | 177 |  |
| RDS — Real dirty surplus | RECORDED_TEST_OR_ADAPTATION | 153 |  |
| RealizedVol — Realized (Total) Volatility | RECORDED_TEST_OR_ADAPTATION | 168 |  |
| ResidualMomentum — Momentum based on FF3 residuals | RECORDED_TEST_OR_ADAPTATION | 150 |  |
| ReturnSkew — Return skewness | RECORDED_TEST_OR_ADAPTATION | 22, 26 |  |
| ReturnSkew3F — Idiosyncratic skewness (3F model) | RECORDED_TEST_OR_ADAPTATION | 158 |  |
| RevenueSurprise — Revenue Surprise | RECORDED_TEST_OR_ADAPTATION | 37 |  |
| roaq — Return on assets (qtrly) | RECORDED_TEST_OR_ADAPTATION | 92 |  |
| ShareIss1Y — Share issuance (1 year) | RECORDED_TEST_OR_ADAPTATION | 14, 191 |  |
| ShareIss5Y — Share issuance (5 year) | RECORDED_TEST_OR_ADAPTATION | 141 |  |
| ShareVol — Share Volume | RECORDED_TEST_OR_ADAPTATION | 6, 179, 184 |  |
| Size — Size | RECORDED_TEST_OR_ADAPTATION | 61, 165 |  |
| std_turn — Share turnover volatility | RECORDED_TEST_OR_ADAPTATION | 160 |  |
| STreversal — Short term reversal | RECORDED_TEST_OR_ADAPTATION | 47 |  |
| SurpriseRD — Unexpected R&D increase | RECORDED_TEST_OR_ADAPTATION | 93 |  |
| tang — Tangibility | RECORDED_TEST_OR_ADAPTATION | 131 |  |
| Tax — Taxable income to income | RECORDED_TEST_OR_ADAPTATION | 115 |  |
| TotalAccruals — Total accruals | RECORDED_TEST_OR_ADAPTATION | 97 |  |
| TrendFactor — Trend Factor | RECORDED_TEST_OR_ADAPTATION | 147 |  |
| VolSD — Volume Variance | RECORDED_TEST_OR_ADAPTATION | 23, 27 |  |
| XFIN — Net external financing | RECORDED_TEST_OR_ADAPTATION | 100 |  |
| zerotrade6M — Days with zero trades | RECORDED_TEST_OR_ADAPTATION | 135 |  |
| zerotrade1M — Days with zero trades | RECORDED_TEST_OR_ADAPTATION | 134 |  |
| zerotrade12M — Days with zero trades | RECORDED_TEST_OR_ADAPTATION | 136 |  |
| Beta — CAPM beta | RECORDED_TEST_OR_ADAPTATION | 173 |  |
| BetaFP — Frazzini-Pedersen Beta | RECORDED_TEST_OR_ADAPTATION | 17, 194 |  |
| BidAskSpread — Bid-ask spread | RECORDED_TEST_OR_ADAPTATION | 24, 28 |  |
| Coskewness — Coskewness | RECORDED_TEST_OR_ADAPTATION | 175 |  |
| DebtIssuance — Debt Issuance | RECORDED_TEST_OR_ADAPTATION | 94 |  |
| DelDRC — Deferred Revenue | RECORDED_TEST_OR_ADAPTATION | 45 |  |
| GrLTNOA — Growth in long term operating assets | RECORDED_TEST_OR_ADAPTATION | 128 |  |
| GrSaleToGrInv — Sales growth over inventory growth | RECORDED_TEST_OR_ADAPTATION | 42 |  |
| GrSaleToGrOverhead — Sales growth over overhead growth | RECORDED_TEST_OR_ADAPTATION | 41 |  |
| High52 — 52 week high | RECORDED_TEST_OR_ADAPTATION | 30 |  |
| MomOffSeason11YrPlus — Off season reversal years 11 to 15 | RECORDED_TEST_OR_ADAPTATION | 176 |  |
| MRreversal — Medium-run reversal | RECORDED_TEST_OR_ADAPTATION | 21, 25 |  |
| NumEarnIncrease — Earnings streak length | RECORDED_TEST_OR_ADAPTATION | 38, 58 |  |
| OperProf — operating profits / book equity | RECORDED_TEST_OR_ADAPTATION | 32 |  |
| OperProfRD — Operating profitability R&D adjusted | RECORDED_TEST_OR_ADAPTATION | 40 |  |
| PriceDelaySlope — Price delay coeff | RECORDED_TEST_OR_ADAPTATION | 15, 16, 192, 193 |  |
| PriceDelayTstat — Price delay SE adjusted | RECORDED_TEST_OR_ADAPTATION | 15, 16, 192, 193 |  |
| realestate — Real estate holdings | RECORDED_TEST_OR_ADAPTATION | 143 |  |
| RoE — net income / book equity | RECORDED_TEST_OR_ADAPTATION | 109 |  |
| ShareRepurchase — Share repurchases | RECORDED_TEST_OR_ADAPTATION | 130 |  |
| ShortInterest — Short Interest | RECORDED_TEST_OR_ADAPTATION | 5, 48 |  |
| SP — Sales-to-price | RECORDED_TEST_OR_ADAPTATION | 43, 67 |  |
| VarCF — Cash-flow  to price variance | RECORDED_TEST_OR_ADAPTATION | 124 |  |
| VolMkt — Volume to market equity | RECORDED_TEST_OR_ADAPTATION | 133 |  |
| VolumeTrend — Volume Trend | TESTED_SCREEN_FAILED |  | https://www.quantconnect.com/project/40272767/a39de804700b4195c9c495671e429f8b |

67 OpenAP entries remain without matched completed test evidence in the coverage snapshot. They receive no goodness rank: Activism1, AnalystRevision, AnnouncementReturn, BetaLiquidityPS, ChangeInRecommendation, ChForecastAccrual, ChNAnalyst, CitationsRD, CPVolSpread, dVolCall, dVolPut, dCPVolSpread, CredRatDG, CustomerMomentum, DelBreadth, DivInit, DivOmit, EarningsForecastDisparity, EarningsStreak, ExchSwitch, ExclExp, FEPS, fgr5yrLag, ForecastDispersion, Governance, GrAdExp, Herf, HerfBE, IndIPO, iomom_cust, iomom_supp, Mom6mJunk, MS, OptionVolume1, OrderBacklog, OrderBacklogChg, PatentsRD, RDIPO, Recomm_ShortInterest, retConglomerate, REV6, RIO_Disp, RIO_MB, RIO_Turnover, RIO_Volatility, RIVolSpread, sfe, SmileSlope, Activism2, AdExp, AgeIPO, AnalystValue, AOP, BrandInvest, ConsRecomm, DownRecomm, FirmAge, FR, HerfAsset, IO_ShortInterest, OptionVolume2, PredictedFE, ProbInformedTrading, sinAlgo, skew1, Spinoff, UpRecomm. This appendix does not turn proposed candidates into tested factors.

Sources: live Factor Test History ledger and OpenAP coverage tab, read December 3, 2026; own QuantConnect project 40268808 saved pre-2023 Ridge importance, read December 3. Recorded native outcomes in historical notes are attributed to that ledger and were not independently rerun for this update. The historical recorded gates and best-window results are not selection-adjusted; dozens of economic hypotheses and many variants were examined.
