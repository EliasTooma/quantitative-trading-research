# Quantitative Trading Research

**Elias Tooma** · Systematic equities, portfolio construction and execution research in Python

Can a stock strategy beat a passive fund once both hold the same amount of cash? Across 2015–2025, **all five selected portfolios outgrew exposure-matched SPY, but all five had lower Sharpe ratios and deeper drawdowns**. All five trailed exposure-matched QQQ. None of the ten return comparisons reached statistical significance at 5%.

[Research brief](BRIEF.md) · [Run the checks](REPRODUCE.md) · [Factor attribution](research/factor-attribution.md) · [Data sources](DATA.md) · [Forward test plan](FORWARD.md)

![Annualized return differences for five portfolios against daily exposure-matched SPY and QQQ. All ten 95% bootstrap intervals cross zero.](Charts/78-study-20-intervals.png)

**Explore the results** · [Download the interactive comparison](https://github.com/EliasTooma/quantitative-trading-research/raw/refs/heads/main/explorer.html) and open the saved HTML file in a browser. It runs offline. Choose a portfolio and fund to see annual returns, wealth, drawdown and uncertainty. [View the comparison table on GitHub](research/19-results.csv).

## One portfolio, three questions

The mean-reversion strategy allowed up to six holdings and requested at least 90% exposure on active signals. Its average stock exposure was 65.43%. Position limits, industry caps and inactive signals constrained investment.

| Question | Result | Evidence |
|---|---|---|
| Did it beat fully invested SPY? | No. Annualized growth was 12.49% versus 13.42%. | [Cash and reinvestment](research/17-stock-v4-cash.md) |
| Did it beat SPY at the same daily exposure? | Yes. Matched SPY grew 10.10% annually. The gap was **+2.40 percentage points**, with a 95% interval of **−4.68 to +10.20**. | [Daily matching](research/19-daily-exposure.md) · [Uncertainty](research/20-statistical-robustness.md) |
| Was six-factor alpha statistically significant? | No. A separate six-factor model estimated annualized alpha of 4.57% (p = 0.213). The evidence remains inconclusive. | [Factor estimates](research/factor-attribution.md) |

## Which stocks were studied?

[Study 09](research/09-stock-v4-historical-audit.md) identifies the 50-stock screening universe and shows how a price filter affected NVDA. The later historical analysis used a changing universe. [Study 12](research/12-stock-v4-rebalancing.md) documents how the simulator handled a REGN trading halt. [Data coverage](DATA.md) explains why these examples cannot establish every daily holding.

## Research library

| Topic | Studies |
|---|---|
| ETF strategy development | [01 Backtests](research/01-etf-v1-v2-backtesting.md) · [02 Data quality](research/02-etf-data-validation-and-stress-testing.md) · [03 Optimization](research/03-etf-v3-strategy-optimization.md) · [04 Paper deployment](research/04-etf-v3b-automated-deployment.md) |
| Crypto and multi-asset portfolios | [05 Crypto strategies](research/05-crypto-v1-v2-v3-strategy-research.md) · [06 Paper deployment](research/06-crypto-v3-automated-deployment.md) · [07 Combined portfolio](research/07-combined-etf-crypto-portfolio-analysis.md) |
| Equities and execution | [08 Qualification](research/08-stock-v4-strategy-research.md) · [09 Historical audit](research/09-stock-v4-historical-audit.md) · [10 Diversification](research/10-stock-v4-portfolio-diversification.md) · [11 Execution stress](research/11-stock-v4-execution-stress.md) |
| Trading constraints | [12 Rebalancing and halts](research/12-stock-v4-rebalancing.md) · [13 Costs and settlement](research/13-stock-v4-accounting-sensitivity.md) · [14 Capital deployment](research/14-stock-v4-capital-deployment.md) |
| Portfolio construction | [15 Dynamic allocation](research/15-stock-v4-dynamic-allocation.md) · [16 Position limits](research/16-stock-v4-position-limits.md) · [17 Cash interest](research/17-stock-v4-cash.md) |
| Benchmark design and inference | [18 Average exposure](research/18-average-exposure.md) · [19 Daily exposure](research/19-daily-exposure.md) · [20 Statistical robustness](research/20-statistical-robustness.md) |

## Scope and attribution

Simulated research and paper trading only. The historical search influenced portfolio selection. Public checks reproduce analysis of aggregate results. Full security-level replay requires separately authorized inputs. [Data and access details](DATA.md).

Wharton Research Data Services (WRDS) was used in preparing Quantitative Trading Research, including Stock V4's historical portfolio analysis. This service and the data available thereon constitute valuable intellectual property and trade secrets of WRDS and/or its third-party suppliers.

Copyright © 2026 Elias Tooma. All rights reserved. Third-party rights remain with their respective owners.
