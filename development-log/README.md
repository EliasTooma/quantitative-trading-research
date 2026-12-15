# Development & Research Log

## November 2026 — Project Initiation

### Phase 1: Initial Research and Strategy Development

The project was initiated to investigate whether systematic trading strategies could generate competitive risk-adjusted returns relative to passive investment benchmarks.

The initial research focused on:

- Algorithmic trading using Python.
- Historical financial market data analysis.
- ETF momentum and trend-following strategies.
- Portfolio allocation and asset rotation.
- Transaction costs and rebalancing.
- Historical backtesting and performance evaluation.
- Automated trading infrastructure.

### Research Framework

Google Colab was used as the initial research environment, allowing for rapid strategy development, historical simulations, data processing, and statistical analysis.

The research framework was designed around the following performance metrics:

- Total return
- Compound annual growth rate (CAGR)
- Sharpe ratio
- Maximum drawdown
- Portfolio volatility
- Benchmark-relative performance

### November 27, 2026 — First Verified Automated Deployment

The ETF V3-B trading system was deployed on a Raspberry Pi running Linux.

**Deployment specifications:**

- Initial paper-trading capital: $5,000
- Trading environment: Alpaca Paper Trading
- Execution: Automated
- Infrastructure: Raspberry Pi
- Initial portfolio allocation: 100% SGOV
- Real-money exposure: None

This milestone marked the transition from historical research and strategy development to automated forward testing.

### November 27, 2026 — Cryptocurrency Research Expansion

Development began on a separate cryptocurrency trading system to investigate systematic trading opportunities across digital assets.

The cryptocurrency system was designed independently from the ETF system, allowing separate evaluation of market behavior, performance, and risk characteristics.

---

Additional research entries, experimental results, strategy evaluations, and deployment milestones will be documented as the project progresses.

## December 14, 2026 — Stock V4 diversification pilot

All 16 configurations completed after reconciliation of two initially blocked cases. See [Publication 10](../research/10-stock-v4-portfolio-diversification.md). Historical settlement assumptions remain hypothetical; broker execution was disabled.

## Publication 11 — execution stress testing

Published original Cell 43B, order execution functions, 16 scenario parameters, recent diagnostic aggregate results, nine charts and aggregate analysis notebook. Original historical replay requires upstream notebook state and authorized data.

## Publication 12 — Rebalancing frequency and trading halts

[Publication 12](../research/12-stock-v4-rebalancing.md) compares 119 strategies across five schedules. All 23 halt-related replays involved daily portfolios. The 21-session schedule led on median annualized return over 2015–2025, while 10 sessions led over 2018–2025. The report documents the saved-output checks and limits of independent verification.

## Publication 13 — Trading costs and settlement sensitivity

[Publication 13](../research/13-stock-v4-accounting-sensitivity.md) examines 595 portfolios under nine scenarios. At full costs, the 21-session schedule beat daily rebalancing for all 119 strategies. Removing costs narrowed the split to 60 versus 59. The report includes a comparison with Study 12 and documents the limits of the saved results.

## Publication 14 — Capital deployment

[Study 14](../research/14-stock-v4-capital-deployment.md) compares seven strategies under eight exposure policies. The 80% minimum increased annualized returns and deepened drawdowns for all seven strategies. Only two improved their Sharpe ratios. The report includes all 56 portfolio results, the baseline audits and allocation code.
