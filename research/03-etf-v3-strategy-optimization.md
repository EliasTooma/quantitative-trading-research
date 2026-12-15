# ETF V3 — Strategy Optimization & Model Selection

**Author:** Elias Tooma  
**Research date:** November 26, 2026  
**Research category:** Quantitative Finance & Algorithmic Trading  
**Environment:** Python / Google Colab  
**Status:** Historical Backtesting Completed — V3-B Selected for Paper Trading

## 1. Research Objective

Following the initial development and validation of ETF strategies V1 and V2, further research was conducted to improve portfolio efficiency, reduce unnecessary trading activity, and enhance risk-adjusted performance.

The V3 research focused on:

- Portfolio rebalancing frequency.
- Transaction cost efficiency.
- Portfolio turnover reduction.
- Risk-adjusted investment performance.
- Downside risk management.
- Comparative benchmark performance.
- Strategy selection for automated paper trading.

## 2. Research Methodology

Four alternative strategy configurations were developed using the existing V2 strategy framework.

The experiments evaluated different rebalancing frequencies and trade adjustment controls to determine whether reducing trading activity could improve overall portfolio performance.

### 2.1 Backtesting Specifications

| Parameter | Description |
|---|---|
| Backtesting Start | June 2, 2021 |
| Backtesting End | November 25, 2026 |
| Calendar Duration | Approximately 5.48 years |
| Initial Simulated Capital | $5,000 per portfolio |
| Historical Dataset | Improved ETF research dataset |
| Base Transaction Cost Rate | 0.05% |
| Risk-Free Rate Assumption | 0% |
| Primary Benchmark | SPY Buy and Hold |
| Secondary Benchmark | Passive 80% SPY / 20% SGOV |
| Testing Environment | Historical Simulation |

The backtesting period follows the improved historical dataset used in the preceding V2 validation research.

### 2.2 Experimental Configurations

| Configuration | Research Focus |
|---|---|
| V2 Original | Existing strategy baseline |
| V3-A | Weekly rebalancing with trade adjustment controls |
| V3-B | Biweekly rebalancing |
| V3-C | Monthly rebalancing |
| V3-D | Monthly rebalancing with trade adjustment controls |

Specific proprietary strategy thresholds and signal parameters are excluded from this public documentation.

## 3. Strategy Optimization Results

### 3.1 Portfolio Performance

| Performance Metric | V2 Original | V3-A | V3-B | V3-C | V3-D |
|---|---:|---:|---:|---:|---:|
| Initial Capital | $5,000 | $5,000 | $5,000 | $5,000 | $5,000 |
| Final Portfolio Value | $8,294.14 | $8,293.24 | $8,537.89 | $8,156.76 | $8,151.81 |
| Net Profit | $3,294.14 | $3,293.24 | $3,537.89 | $3,156.76 | $3,151.81 |
| Total Return | 65.88% | 65.86% | 70.76% | 63.14% | 63.04% |
| Annualized Return | 9.67% | 9.67% | 10.25% | 9.34% | 9.33% |
| Annualized Volatility | 11.60% | 11.60% | 11.53% | 12.11% | 12.10% |
| Maximum Drawdown | -11.43% | -11.31% | -11.84% | -13.61% | -13.67% |
| Sharpe Ratio | 0.86 | 0.86 | 0.91 | 0.80 | 0.80 |
| Trading Costs | $142.65 | $137.42 | $99.52 | $68.83 | $67.30 |
| Estimated Trades | 1,050 | 345 | 535 | 260 | 153 |

### 3.2 Historical Portfolio Growth

![ETF V3 Strategy Optimization](../Charts/10-etf-v3-equity-curves.png)

The historical portfolio comparison illustrates the performance of five active strategy configurations against two passive investment benchmarks.

V3-B achieved the highest final portfolio value and reported Sharpe ratio among the tested active strategies.

*Source: Original Google Colab strategy optimization chart.*

## 4. Benchmark Comparison

Following the initial optimization experiments, V3-B was selected for further evaluation against passive investment benchmarks.

| Performance Metric | V3-B | SPY | Passive 80/20 |
|---|---:|---:|---:|
| Initial Capital | $5,000 | $5,000 | $5,000 |
| Final Portfolio Value | $8,537.89 | $9,168.83 | $8,534.85 |
| Net Profit | $3,537.89 | $4,168.83 | $3,534.85 |
| Total Return | 70.76% | 83.38% | 70.70% |
| Annualized Return | 10.25% | 11.70% | 10.25% |
| Annualized Volatility | 11.53% | 17.05% | 13.64% |
| Maximum Drawdown | -11.84% | -24.50% | -19.76% |
| Sharpe Ratio | 0.91 | 0.74 | 0.79 |

Although SPY generated the highest absolute investment return, V3-B achieved lower historical volatility, smaller maximum drawdown, and a higher reported Sharpe ratio.

V3-B achieved a similar annualized return to the passive 80/20 portfolio while maintaining lower historical downside exposure.

## 5. Trading Efficiency Analysis

The optimization research evaluated whether changes in rebalancing frequency and trade adjustment controls could reduce transaction costs.

### 5.1 V2 Versus V3-B

| Performance Metric | V2 Original | V3-B |
|---|---:|---:|
| Final Portfolio Value | $8,294.14 | $8,537.89 |
| Annualized Return | 9.67% | 10.25% |
| Sharpe Ratio | 0.86 | 0.91 |
| Estimated Trading Costs | $142.65 | $99.52 |
| Estimated Trades | 1,050 | 535 |

### 5.2 Optimization Improvements

Relative to the original V2 strategy, V3-B:

- Increased final portfolio value by $243.75.
- Improved total return by 4.88 percentage points.
- Increased annualized return by 0.58 percentage points.
- Improved the reported Sharpe ratio from 0.86 to 0.91.
- Reduced estimated trading activity by approximately 49.0%.
- Reduced estimated trading costs by approximately 30.2%.

However, V3-B experienced a slightly larger maximum drawdown than V2, demonstrating a trade-off between performance improvements and downside risk.

## 6. Transaction Cost Stress Testing

V3-B was evaluated across five transaction cost scenarios to investigate its sensitivity to execution expenses.

### 6.1 Annualized Return Sensitivity

| Transaction Cost Rate | V3-B | SPY | Passive 80/20 |
|---|---:|---:|---:|
| 0.00% | 10.58% | 11.71% | 10.27% |
| 0.05% | 10.25% | 11.70% | 10.25% |
| 0.10% | 9.93% | 11.69% | 10.22% |
| 0.25% | 8.96% | 11.66% | 10.15% |
| 0.50% | 7.37% | 11.61% | 10.02% |

![V3-B Transaction Cost Sensitivity](../Charts/11-etf-v3b-cost-sensitivity.png)

The results demonstrated that transaction costs continued to materially affect systematic strategy performance.

However, V3-B maintained a higher annualized return than V2 under the highest tested transaction cost assumption.

At a transaction cost rate of 0.50%, V3-B achieved an annualized return of 7.37%, compared with 5.52% for V2 in the preceding stress-testing research.

*Source: Visualization reconstructed from original transaction cost stress-testing results.*

## 7. Annual Performance Analysis

Annual performance was evaluated to investigate how the selected strategy performed under different historical market conditions.

![V3-B Annual Performance](../Charts/12-etf-v3b-annual-performance.png)

The annual performance comparison illustrates changes in relative strategy performance across rising and declining market environments.

The strategy demonstrated downside risk management benefits during the 2022 market decline and outperformed both passive benchmarks in 2025.

The 2021 and 2026 results represent partial calendar years.

*Source: Original Google Colab annual performance chart.*

## 8. Strategy Selection — V3-B

V3-B was selected for subsequent automated paper-trading implementation.

The selection was based on its historical balance of:

- Investment performance.
- Risk-adjusted returns.
- Portfolio volatility.
- Maximum drawdown.
- Estimated transaction costs.
- Trading frequency.
- Operational efficiency.

V3-B did not outperform every benchmark across every metric. Its selection reflected a balance between historical investment performance, downside risk management, and execution efficiency rather than absolute return maximization alone.

## 9. Key Research Findings

- Portfolio rebalancing frequency materially affected historical strategy performance.
- V3-B achieved the highest reported Sharpe ratio among the tested configurations and benchmarks.
- Reducing trading frequency improved estimated transaction cost efficiency.
- Monthly rebalancing reduced trading activity further but generated weaker historical performance than V3-B.
- V3-B achieved substantially lower historical volatility and maximum drawdown than SPY.
- Transaction costs remained a significant limitation of active systematic trading.
- Historical optimization results supported further paper-trading evaluation rather than immediate live-capital deployment.

## 10. Research Conclusion

The V3 optimization research demonstrated that portfolio execution decisions could materially influence historical investment performance.

V3-B provided an improved balance between risk-adjusted returns, trading frequency, and transaction cost efficiency compared with the original V2 strategy.

The results established the foundation for the next development phase: implementing the selected strategy within an automated paper-trading environment.

## 11. Research Limitations

- All reported results represent historical simulations.
- Historical performance does not guarantee future investment results.
- Strategy configurations were evaluated using previously examined historical data.
- Model selection may be affected by in-sample optimization and selection bias.
- Transaction costs are modeled estimates.
- Actual execution may differ from simulated execution.
- Reported Sharpe ratios assume a 0% risk-free rate.
- Estimated trades represent modeled asset-level trading activity.
- Independent out-of-sample validation and forward testing remain necessary.

## 12. Research Source

Original Python / Google Colab strategy optimization experiments conducted in November 2026.

Historical portfolio growth and annual performance charts were recovered from the original research screenshots.

The transaction cost sensitivity visualization was reconstructed from the original reported experimental results.

## 13. Disclaimer

All performance figures represent historical simulations and do not constitute actual investment returns or investment recommendations.

## Intellectual Property

Copyright © 2026 Elias Tooma. All rights reserved.

Proprietary trading algorithms, source code, signal calculations, and specific strategy parameters are intentionally excluded from this public documentation.
