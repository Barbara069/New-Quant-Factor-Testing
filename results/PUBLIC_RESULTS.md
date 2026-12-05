# Public backtests and publication status

These are historical research results, not independently validated future performance. Sharing screen: completed native backtest, positive CAGR, platform Sharpe at least 1, drawdown at most 25%. This is a display/review screen, not a statistical proof of alpha.

| Project | Backtest | Public link | Library status |
|---|---|---|---|
| 39741543 | Barbara Original Decision Tree 2025 | https://www.quantconnect.com/project/39741543/c291153495e9a1ce641e6ec70bc68d08 | BLOCKED_MINIMUM_100_TRADES |
| 39741543 | Original lightgbm EW 2025 Both Return Definitions | https://www.quantconnect.com/project/39741543/ba7b5bed19f6494cf1f3dac6b2f7e2dd | BLOCKED_MINIMUM_100_TRADES |
| 39741543 | Original xgboost EW 2025 Both Return Definitions | https://www.quantconnect.com/project/39741543/c6918e06f1d74d6ada75d594fb8c6eba | BLOCKED_MINIMUM_100_TRADES |
| 39741543 | Retrospective Black Rabbit | https://www.quantconnect.com/project/39741543/983d4abf75b4b8f0d354dff4eda58386 | BLOCKED_MINIMUM_100_TRADES |
| 39741543 | Fat Fluorescent Orange Dog | https://www.quantconnect.com/project/39741543/4c7b0e8fdefd34a5be371174d082e8f3 | BLOCKED_MINIMUM_100_TRADES |
| 39741543 | Original Decision Tree EW 2025 Both Return Definitions | https://www.quantconnect.com/project/39741543/fe78ab90ffb560c5123a8f487a0d2b29 | BLOCKED_MINIMUM_100_TRADES |
| 39731655 | Decision Tree EW 2025 v2 | https://www.quantconnect.com/project/39731655/5916f3bce0b53cc47852c3ac8fe344c1 | BLOCKED_MINIMUM_100_TRADES |
| 39731655 | XGBoost EW 2025 v2 | https://www.quantconnect.com/project/39731655/2a2d26477c56fe1bd4e61653cf647eea | BLOCKED_MINIMUM_100_TRADES |
| 39731655 | LightGBM EW 2025 v2 | https://www.quantconnect.com/project/39731655/b5f79fbb47142d47d345f8ddbb2d955a | BLOCKED_MINIMUM_100_TRADES |

The library submission for Decision Tree was explicitly rejected: "Only backtests with 100 trades or higher can be published." These portfolios display 78 orders. Orders and trades are distinct accounting concepts; no extra trades were manufactured. The screenshot records the actual platform validation error.

Native UI audit: ML project 40268808 displayed 4 Completed and 9 Runtime Error results. Missing Object Store positions payloads were observed in initialization errors; this is an execution setup failure, not proof that the model itself is unprofitable. LASSO projects 40256072/40256430 had completed zero-order runs. Research-simulator results in older reports remain separate and must not be treated as verified native results.
