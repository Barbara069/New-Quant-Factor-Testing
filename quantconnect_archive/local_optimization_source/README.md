# Optimization class portfolios for QuantConnect

Status: code prepared and locally checked. **No QuantConnect upload, build, or backtest has been run.** No cloud result IDs exist.

## Selected portfolios

Selection criterion: highest 2025 Sharpe among the seven main static selector-plus-allocation comparisons, retaining distinct selectors. This is retrospective selection after observing 2025. It is not an unseen test.

| Portfolio | Class 2025 gross return | Volatility | Sharpe | Maximum drawdown |
|---|---:|---:|---:|---:|
| Decision Tree / equal weight | 48.57% | 19.70% | 1.88 | -16.27% |
| XGBoost / equal weight | 33.34% | 19.44% | 1.34 | -20.16% |
| LightGBM / equal weight | 30.65% | 21.13% | 1.15 | -21.73% |
| S&P 500 benchmark in class report | 18.14% | 18.78% | 0.72 | -18.75% |

These are the existing Milestone 5 report results, not new LEAN results. Ranking by raw return across every allocation would instead include Decision Tree / Gurobi (37.82%) as the second portfolio. The default here prioritizes risk-adjusted performance and distinct selectors.

## What is implemented

Each folder contains a standalone `main.py`. Each embeds its original 20-stock selection from the saved notebook output, plus the same 19 ETFs. Formation is December 31, 2024. Entry is a market-on-close auction on January 2, 2025; exit is December 31, 2025. No periodic rebalancing or model refitting occurs. `end_date=2026-11-17` continues the original holdings through the report's continuation endpoint.

This ports the frozen portfolio decisions, not the full predictive training pipeline. Rebuilding the ML selectors requires the four source CSVs and verified historical feature definitions. Substituting Morningstar features would be a different experiment. Gurobi is not needed for these three equal-weight allocations.

## Cloud run matrix

Import one folder as a separate QuantConnect Python project, then repeat for the other folders. Keep project 38981678's existing main.py and factor research intact. These standalone runners are prepared for isolated projects because adding three QCAlgorithm subclasses beside an existing runner can make algorithm discovery ambiguous. No existing project files have been changed.

| Parameter | Values |
|---|---|
| `strategy` | `decision_tree`, `xgboost`, `lightgbm`; defaults to the folder's strategy |
| `end_date` | `2025-12-31` or `2026-11-17` |
| `fee_bps` | `0` for gross comparison; `10` for a separate cost scenario (default) |
| `cash_buffer` | `0.01` default; allowed range 0–0.05 |

Run each strategy with fee_bps=0 and 10 over 2025, then run the frozen continuation separately. Record backtest URLs, build ID, engine version, net profit, annual return, Sharpe, drawdown, fees and trade count. An `OPTIMIZATION_RESULT` log is emitted. An incomplete entry, rejected/canceled order or residual holding marks execution invalid. Completed execution still requires data/corporate-action reconciliation.

## Differences to reconcile before interpreting results

- QuantConnect uses its own historical prices and corporate-action data rather than the notebook's LSEG/CRSP extracts.
- Initial positions target 99% of capital spread across 39 assets. Integer shares and auction-price changes cause small weight deviations. The disclosed buffer limits order rejections. This is not exact fractional 1/39 weighting at the closing print.
- Raw prices let the engine account for splits and cash distributions. Dividends remain cash; the notebook compounds each asset's total returns, which can imply dividend reinvestment. QuantConnect's default dividend/corporate-action handling must be reconciled, especially WDC/Sandisk, WBA and PARA. Spin-off entitlements or successor securities may need explicit handling; no guessed conversion is hardcoded.
- The fee scenario charges basis points of security price times traded shares. Slippage is zero; this is not a complete liquidity/auction-impact model.
- The engine benchmark is SPY, whereas the class benchmark is the S&P 500 total-return index. Sharpe conventions and risk-free series can also differ. Compare matching holding-period returns before comparing headline annualized statistics.
- The cloud equity curve starts December 31, 2024 for data readiness. Class return starts after the January 2 entry close. The custom net-return log includes entry/exit costs and the initial cash period; cloud CAGR/Sharpe may use slightly different session counts.
- Original numerical financial vintages and historical membership remain the class model's stated limitations. A frozen continuation is not a new independently selected strategy test.

## Provenance and local validation

`holdings.json` preserves each original ticker list and notebook cell index. The source notebook is “Complete Model V3 - Barbara.ipynb”, Library ID `libfile_6f0bd608742c8191b57fb9cc27779cab`; metrics come from “Milestone5_Report.pdf”, `libfile_ab31e8f53a6c81919daab5820f2c69f5`.

Python syntax and extraction checks pass: each portfolio contains exactly 20 unique original stocks plus 19 unique ETFs, and the standalone files contain those same lists. These checks do not validate LEAN execution, market data, model quality or profitability.

Official API references used:
- https://www.quantconnect.com/docs/v2/writing-algorithms/trading-and-orders/order-types/market-on-close-orders
- https://www.quantconnect.com/docs/v2/writing-algorithms/reality-modeling/transaction-fees/key-concepts
- https://www.quantconnect.com/docs/v2/writing-algorithms/reality-modeling/slippage/supported-models
