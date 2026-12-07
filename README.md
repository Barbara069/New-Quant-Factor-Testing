# New Quant Factor Testing

## Strategy results report / 策略结果报告

### [View the full HTML report →](results/strategy_showcase.html)

**Screenshots + strategy summaries + trading rules + 43 native run records across 11 projects.** Download the HTML file and open it in a browser for the interactive report; its 9 screenshots are embedded for offline viewing. The key results and charts are also displayed below directly on GitHub.

| Representative strategy | QC CAGR | Net return | QC Sharpe | Max drawdown | Orders |
|---|---:|---:|---:|---:|---:|
| Decision Tree — frozen stocks + ETFs | 48.584% | 48.370% | 1.777 | 17.0% | 78 |
| XGBoost — frozen stocks + ETFs | 30.271% | 30.145% | 1.059 | 21.4% | 78 |
| LightGBM — frozen stocks + ETFs | 30.806% | 30.678% | 1.025 | 22.4% | 78 |

**Trading summary:** Each portfolio starts with 20 fixed stocks + 19 shared ETFs at equal weights, enters at the close on January 2, 2025, and exits at the close on December 31, 2025. These replays do not retrain or rebalance during the holding period and have no dynamic take-profit/stop-loss rules. SPY is the benchmark; platform results include execution costs and corporate actions.

**Interpretation:** These are historical frozen-portfolio replays, not independent holdout validation. Stock-list formation dates still require verification, and QC flags potential overfitting. They are different tests from the newer 2023–2025 trading strategies. Complete screenshots currently cover these 3 representative runs; other runs have table/link evidence and their full-panel captures remain pending.

### Decision Tree · full equity and daily returns

![Decision Tree complete equity and daily returns](results/screenshots/39741543_c291153495e9a1ce641e6ec70bc68d08_equity.jpg)

<details>
<summary>Show XGBoost and LightGBM results</summary>

### XGBoost

![XGBoost complete equity and daily returns](results/screenshots/39741543_c6918e06f1d74d6ada75d594fb8c6eba_equity.jpg)

### LightGBM

![LightGBM complete equity and daily returns](results/screenshots/39741543_ba7b5bed19f6494cf1f3dac6b2f7e2dd_equity.jpg)

</details>

[All complete screenshots](results/screenshots) · [Verified native run audit](results/native_browser_audit.json) · [Public QuantConnect results](results/PUBLIC_RESULTS.md)

---

## Coverage answer

**No: not all 151 inventory factors were tested.** There are **137 historical test/adaptation matches and 14 not yet tested**. This is not 137 passes or exact replications. The ML input panel has **41 stock-factor adaptations + six lagged FF controls**.

Missing: EarningsStreak, AnnouncementReturn, MS, retConglomerate, Mom6mJunk, GrAdExp, BetaLiquidityPS, ProbInformedTrading, OrderBacklog, BrandInvest, OrderBacklogChg, AdExp, FR, PredictedFE.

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
