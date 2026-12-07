# S&P 500 stock selection with Ridge regression

Our final project strategy rebalances monthly into the highest-scoring 5% of eligible stocks, held long-only and equal-weighted. The QuantConnect backtest returned **25.50% annualized after modeled costs**, with a **0.872 Sharpe ratio** and **31.8% maximum drawdown** over January 2020 through August 2026.

[One-page strategy brief (PDF)](monthly_ridge_top5.pdf)

## Model and portfolio

- **Inputs.** For each of 28 factors, rank stocks within the point-in-time SPY constituent universe. The model also uses 15 binary missing-data flags. An eligible stock has values for all 13 core factors and at least 20 of the 28 factors.
- **Training.** Scikit-learn Ridge (L2 regularization, alpha = 10) predicts the stock's adjusted opening-price return from one month start to the next. Each January, an expanding training window includes only labels realized before the first trading session of that year. Factors used for the monthly decision are dated through the prior trading session.
- **Trading.** Rank eligible stocks by predicted return and buy the top 5%, rounded up. At the monthly opening auction, divide 98% of equity equally across the selected stocks. The 80 monthly cohorts held 21 to 23 stocks. The Ridge coefficients determine the stock forecasts. The portfolio's weights follow the equal-weight rule.

## Historical results

| Strategy | Annualized return | Sharpe | Maximum drawdown |
|---|---:|---:|---:|
| **Monthly top 5% long-only** | **25.50%** | **0.872** | **31.8%** |
| Every two months, top 5% long-only | 25.09% | 0.865 | 32.4% |
| Monthly top 10% long-only | 20.42% | 0.716 | 32.0% |
| Monthly top 5% with 15% take-profit and 8% stop-loss | 15.03% | 0.704 | 21.4% |
| Monthly 49% long / 49% short with the same price exits | 0.50% | -0.510 | 19.5% |
| SPY buy and hold | 15.31% | — | 33.7% |

Runs start at the January 2, 2020 open and liquidate at the September 1, 2026 open. Strategy returns include simulated IB commissions and 1 basis point of slippage per fill. The long/short comparison also includes modeled borrow costs. SPY uses adjusted opening prices before costs and daily marks for drawdown. Monthly top 5% led the tested schedules on annualized return and Sharpe. We selected the rule using these historical comparisons.

- [Backtest metrics and run IDs](../tables/monthly_ridge_top5/backtest_metrics.csv)
- [Monthly cohort dates and stock counts](../tables/monthly_ridge_top5/monthly_cohorts.csv)
- [Annual training windows and observation counts](../tables/monthly_ridge_top5/annual_training.csv)

## Run the published configuration

The [LEAN execution program](../../quantconnect_archive/projects/40574583_sp500_monthly_ridge_top5/main.py) consumes the frozen monthly selections generated in QuantConnect Research. The [research source](../../quantconnect_archive/projects/40574583_sp500_monthly_ridge_top5/research) includes the original feature preparation, Ridge fitting, 2026 scoring and schedule assembly.

Open the [original QuantConnect project](https://www.quantconnect.com/project/40574583) in the authorized organization and use these backtest parameters.

```text
variant=monthly_top5
signal_project=40574583
signals_sha256=b408eb94818fea1aef97ad1cb4409195d8232a786043b6886da44fd4dd6f3929
```

The reference backtest ID is `c6ec8fd7c7548562cba08cc8f1589a37`. The algorithm checks the signal file against the supplied hash before processing orders. Factor archives, market data, cached training inputs and individual stock selections are maintained in the organization’s QuantConnect workspace. A separate project needs access to those cloud inputs to reproduce the same signals.

[QuantConnect rebalance comparison](https://www.quantconnect.com/project/40574583) · [Price exits and long/short comparison](https://www.quantconnect.com/project/40574991) · [Ridge documentation](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Ridge.html)
