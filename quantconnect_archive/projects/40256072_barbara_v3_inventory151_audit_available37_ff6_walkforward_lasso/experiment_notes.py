"""Experiment specification, fixed before reported evaluation.
Projects: baseline 40256072; execution overlay 40256430.
Inventory: 151 requested; 37 saved QC adaptations available; 114 unavailable.
Do not call this a full 151-factor replication. See inventory_audit.json in Object Store.
Official V3 main.py and factor_research.py are retained in the baseline.
Prediction: prior 48 months, completed labels only, chronological blocked CV,
one-standard-error penalty choice, monthly top/bottom deciles, 50pct per leg.
No selected variables means cash; never force a trade to improve reported returns.
Six QC-calculated FF series: market excess, SMB, HML, RMW, CMA, momentum.
These are not asserted to equal the official Ken French published portfolios.
Attribution is separate from prediction; attribution48.py implements the rolling
48-month train-only selection and next-month comparison against FF6.
The 2023-2025 evaluation is retrospective research, not untouched future evidence.
Saved signal construction and historical publication-time correctness require
additional independent validation; V3 truncation tests alone cannot prove provenance.
V3's legacy within-security IC differs from a conventional cross-sectional rank IC.
The six V3 statistics must retain their own definitions in reported results.
Export preserves the original prediction direction. Negative test performance
must never be automatically reversed for a claimed out-of-sample strategy.
Risk overlay: observe regular-session minute closes; market-order exit at a
10pct adverse move from average cost, 20pct profit, or 10 percentage point
drawdown from peak favorable return. Fills may differ and gaps may exceed stops.
No reentry after an exit until the next monthly portfolio signal.
Thresholds are newly prespecified experiments, not recovered crypto-chat rules.
No live deployment or claimed execution guarantee.
An overlay should be compared to risk-enabled=0 at identical minute resolution.
The original daily V3 backtest remains a separate template reference.
"""
