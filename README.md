# New Quant Factor Testing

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

## Results display report

Open [strategy_showcase.html](results/strategy_showcase.html) for short strategy summaries, 9 complete chart/statistics panels for 3 representative runs, and the native audit across all 11 projects. The HTML embeds its images for offline viewing. Other runs have table/link evidence; their complete-panel captures remain pending. Superseded partial viewport/IDE images were removed from the current tree; previous commits retain them.

All current screenshots are in one flat [screenshots](results/screenshots) directory. [native_browser_audit.json](results/native_browser_audit.json) preserves verified metrics, statuses and source links. See [PUBLIC_RESULTS.md](results/PUBLIC_RESULTS.md) for confirmed public runs and the Strategy Library blocker.

## Sources

- https://docs.google.com/spreadsheets/d/1OVcfTiOtD9Ph7xYbWk1Gdw-u3wMj0IFZHsoxb_5lPrI/edit#gid=869903913
- https://docs.google.com/spreadsheets/d/14d5DtGH_zGNoRmdJDzRYuLM-0WTnOoAJ91GGHK0H4kU/edit
- https://openassetpricing.com/SignalDoc-Browser.html
- https://github.com/OpenSourceAP/CrossSection
- https://github.com/QuantConnect/Documentation/tree/master/skills/python
