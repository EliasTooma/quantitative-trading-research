# ETF Strategy Development — V1 & V2

**Author:** Elias Tooma  
**Research date:** November 26, 2026  
**Research category:** Quantitative Finance & Algorithmic Trading  
**Environment:** Python / Google Colab  
**Status:** Historical Backtesting Completed

## 1. Research Objective

The initial research investigated whether systematic ETF momentum and trend-following strategies could provide competitive risk-adjusted returns while reducing downside exposure relative to passive equity investments.

## 2. Research Methodology

Developed two initial strategy configurations and evaluated their historical performance against passive investment benchmarks.

The research incorporated:

- Multi-asset ETF allocation.
- Momentum-based investment signals.
- Trend-following indicators.
- Weekly portfolio rebalancing.
- Defensive asset allocation.
- Estimated transaction costs.
- Historical market data analysis.
- Comparative benchmark evaluation.

### Backtesting Specifications

| Parameter | Description |
|---|---|
| Start Date | August 8, 2022 |
| End Date | November 25, 2026 |
| Calendar Duration | Approximately 4.30 years |
| Included Trading Days | 948 |
| Initial Simulated Capital | $5,000 per portfolio |
| Rebalancing Frequency | Weekly |
| Risk-Free Rate Assumption | 0% |
| Primary Data Source | Alpaca |
| Secondary Data Source | Yahoo Finance (data comparison) |
| Primary Benchmark | SPY Buy and Hold |
| Secondary Benchmark | Passive 80% SPY / 20% SGOV |
| Testing Environment | Historical Simulation |

## 3. Backtesting Results

| Performance Metric | Strategy V1 | Strategy V2 | SPY | Passive 80/20 |
|---|---:|---:|---:|---:|
| Initial Capital | $5,000 | $5,000 | $5,000 | $5,000 |
| Final Portfolio Value | $8,229.91 | $8,365.66 | $9,127.82 | $8,465.87 |
| Net Profit | $3,229.91 | $3,365.66 | $4,127.82 | $3,465.87 |
| Total Return | 64.60% | 67.31% | 82.56% | 69.32% |
| Annualized Return | 12.29% | 12.72% | 15.03% | 13.03% |
| Annualized Volatility | 13.03% | 13.04% | 16.24% | 12.98% |
| Maximum Drawdown | -10.76% | -10.75% | -18.74% | -15.07% |
| Sharpe Ratio | 1.08 | 1.12 | 1.08 | 1.15 |

### Estimated Trading Costs

| Portfolio | Estimated Trading Costs |
|---|---:|
| Strategy V1 | $95.80 |
| Strategy V2 | $116.44 |
| Passive 80/20 | $6.04 |

Strategy V1 recorded 835 estimated asset-level trades during the backtesting period.

## 4. Performance Visualizations

**Backtesting period:** August 8, 2022 – November 25, 2026.

**Initial simulated capital:** $5,000 per portfolio.

### 4.1 Final Portfolio Value

![Final Portfolio Value](../Charts/01-portfolio-value.png)

The final portfolio values illustrate the cumulative investment performance of both systematic strategies relative to passive investment benchmarks.

### 4.2 Total Return

![Total Return](../Charts/02-total-return.png)

Strategy V2 achieved a total return of 67.31%, compared with 64.60% for Strategy V1.

### 4.3 Maximum Drawdown

![Maximum Drawdown](../Charts/03-maximum-drawdown.png)

Both systematic strategies experienced substantially smaller historical maximum drawdowns than SPY and the passive 80/20 portfolio.

### 4.4 Sharpe Ratio

![Sharpe Ratio](../Charts/04-sharpe-ratio.png)

Strategy V2 improved upon Strategy V1 in reported risk-adjusted performance, although the passive 80/20 portfolio achieved the highest Sharpe ratio.

### 4.5 Annualized Risk and Return

![Annualized Risk and Return](../Charts/05-risk-return.png)

The risk-return comparison illustrates the relationship between reported annualized volatility and annualized investment returns across the four portfolios.

*Source: Original November 26, 2026, Google Colab backtesting results. These visualizations were reconstructed from the original reported performance metrics.*

## 5. Key Findings

### 5.1 Strategy Improvements

Strategy V2 improved upon Strategy V1 while maintaining comparable volatility and maximum drawdown.

- Increased final portfolio value by $135.75.
- Improved total return by 2.71 percentage points.
- Increased annualized return by 0.43 percentage points.
- Improved the reported Sharpe ratio from 1.08 to 1.12.

### 5.2 Downside Risk Management

Although both strategies underperformed SPY in absolute returns, they demonstrated substantially lower historical drawdowns.

Strategy V2 reduced maximum drawdown magnitude by approximately 42.6% relative to SPY.

### 5.3 Benchmark Evaluation

The passive 80/20 portfolio achieved the highest reported Sharpe ratio among the four tested portfolios.

This finding highlighted the importance of comparing systematic trading strategies against diversified passive investment benchmarks rather than evaluating absolute returns alone.

### 5.4 Transaction Cost Efficiency

Strategy V2 incurred $20.64 more in estimated trading costs than Strategy V1.

This finding motivated further investigation into portfolio rebalancing, turnover reduction, and transaction cost efficiency.

## 6. Research Conclusion

The initial experiments demonstrated the potential of systematic asset allocation to reduce historical downside risk.

However, neither active strategy consistently dominated all passive benchmarks across the evaluated performance metrics.

These findings established a foundation for further research into:

- Strategy optimization.
- Alternative momentum configurations.
- Portfolio rebalancing frequency.
- Defensive asset allocation.
- Transaction cost efficiency.
- Out-of-sample testing.
- Automated paper-trading implementation.

## 7. Research Limitations

- Historical performance does not guarantee future results.
- Transaction costs are modeled estimates.
- Historical data contained missing observations.
- The backtest included 948 usable trading-day observations rather than every market session within the calendar period.
- Missing observations may affect volatility, Sharpe ratio, and drawdown estimates.
- Backtesting may be affected by data quality and selection bias.
- Simulated execution may differ from actual market execution.
- Reported Sharpe ratios assume a 0% risk-free rate.
- Additional out-of-sample and forward testing is necessary.

## 8. Disclaimer

All performance figures represent historical simulations and do not constitute actual investment returns or investment recommendations.

## Intellectual Property

Copyright © 2026 Elias Tooma. All rights reserved.

Proprietary trading algorithms, source code, and specific strategy parameters are intentionally excluded from this public documentation.
