# ETF Data Validation & Transaction Cost Stress Testing

**Author:** Elias Tooma  
**Research date:** November 26, 2026  
**Research category:** Quantitative Finance & Algorithmic Trading  
**Environment:** Python / Google Colab  
**Status:** Historical Backtesting and Stress Testing Completed

## 1. Research Objective

Following the initial development of ETF strategies V1 and V2, further research was conducted to investigate historical data quality, strategy robustness, and sensitivity to transaction costs.

The objective was to determine whether the initial research findings remained consistent when evaluated using an improved historical dataset and different transaction cost assumptions.

## 2. Historical Data Validation

The initial backtesting dataset contained missing historical observations, limiting the number of usable trading sessions.

Historical market data from Alpaca and Yahoo Finance were compared to investigate data availability and consistency.

An improved research dataset was subsequently prepared using common historical observations across the ETF universe.

### 2.1 Dataset Specifications

| Parameter | Description |
|---|---|
| Historical Dataset Start | June 1, 2020 |
| Historical Dataset End | November 25, 2026 |
| Historical Observations | 1,632 |
| Actual Backtesting Start | June 2, 2021 |
| Actual Backtesting End | November 25, 2026 |
| Backtesting Observations | 1,379 |
| Initial Simulated Capital | $5,000 per portfolio |
| Base Transaction Cost Rate | 0.05% |
| Risk-Free Rate Assumption | 0% |
| Testing Environment | Historical Simulation |

An initial historical observation period was reserved for calculating trading indicators before the simulation began.

### 2.2 Dataset Improvement

| Parameter | Initial Backtest | Improved Backtest |
|---|---:|---:|
| Start Date | August 8, 2022 | June 2, 2021 |
| End Date | November 25, 2026 | November 25, 2026 |
| Trading Observations | 948 | 1,379 |

The improved backtest incorporated 431 additional trading observations, representing an increase of approximately 45.5%.

## 3. Revised Backtesting Results

The improved historical dataset was used to reassess strategies V1 and V2 against SPY and a passive 80% SPY / 20% SGOV portfolio.

| Performance Metric | Strategy V1 | Strategy V2 | SPY | Passive 80/20 |
|---|---:|---:|---:|---:|
| Initial Capital | $5,000 | $5,000 | $5,000 | $5,000 |
| Final Portfolio Value | $8,131.99 | $8,294.14 | $9,168.83 | $8,534.85 |
| Net Profit | $3,131.99 | $3,294.14 | $4,168.83 | $3,534.85 |
| Total Return | 62.64% | 65.88% | 83.38% | 70.70% |
| Annualized Return | 9.28% | 9.67% | 11.70% | 10.25% |
| Annualized Volatility | 11.55% | 11.60% | 17.05% | 13.64% |
| Maximum Drawdown | -11.66% | -11.43% | -24.50% | -19.76% |
| Sharpe Ratio | 0.83 | 0.86 | 0.74 | 0.79 |
| Trading Costs | $114.62 | $142.65 | $2.50 | $7.20 |

### 3.1 Portfolio Performance

![Improved Dataset Portfolio Performance](../Charts/06-etf-validated-portfolio-value.png)

SPY generated the highest absolute investment return. However, both systematic strategies demonstrated lower historical volatility and maximum drawdowns.

### 3.2 Risk-Adjusted Performance

![Risk-Adjusted Performance](../Charts/09-etf-validated-sharpe-ratio.png)

Strategy V2 achieved the highest reported Sharpe ratio among the four portfolios evaluated using the improved dataset.

## 4. Transaction Cost Sensitivity Analysis

Transaction costs were evaluated across five scenarios to assess the sensitivity of systematic trading performance to execution expenses.

Four portfolios were evaluated under each scenario, producing 20 strategy-cost combinations.

### 4.1 Annualized Returns Under Different Cost Assumptions

| Transaction Cost Rate | Strategy V1 | Strategy V2 | SPY | Passive 80/20 |
|---|---:|---:|---:|---:|
| 0.00% | 9.65% | 10.14% | 11.71% | 10.27% |
| 0.05% | 9.28% | 9.67% | 11.70% | 10.25% |
| 0.10% | 8.91% | 9.20% | 11.69% | 10.22% |
| 0.25% | 7.80% | 7.81% | 11.66% | 10.15% |
| 0.50% | 5.98% | 5.52% | 11.61% | 10.02% |

![Transaction Cost Sensitivity](../Charts/07-etf-transaction-cost-sensitivity.png)

The results demonstrated that systematic trading strategies were considerably more sensitive to increasing transaction costs than passive investment benchmarks.

At the highest tested transaction cost rate of 0.50%, Strategy V1 achieved a higher annualized return than Strategy V2.

This finding highlighted the importance of controlling portfolio turnover and execution costs.

### 4.2 Estimated Trading Costs by Scenario

| Transaction Cost Rate | Strategy V1 | Strategy V2 | SPY | Passive 80/20 |
|---|---:|---:|---:|---:|
| 0.00% | $0.00 | $0.00 | $0.00 | $0.00 |
| 0.05% | $114.62 | $142.65 | $2.50 | $7.20 |
| 0.10% | $226.93 | $281.66 | $5.00 | $14.39 |
| 0.25% | $550.42 | $677.74 | $12.50 | $35.90 |
| 0.50% | $1,047.26 | $1,273.01 | $25.00 | $71.59 |

## 5. Annual Performance Analysis

The strategies were evaluated across individual calendar years to investigate performance under different market conditions.

| Year | Strategy V1 | Strategy V2 | SPY | Passive 80/20 |
|---|---:|---:|---:|---:|
| 2021* | 6.90% | 6.90% | 14.06% | 11.17% |
| 2022 | -8.72% | -7.92% | -18.18% | -14.25% |
| 2023 | 14.11% | 15.06% | 26.18% | 21.81% |
| 2024 | 15.61% | 15.61% | 24.89% | 20.87% |
| 2025 | 20.49% | 20.80% | 17.72% | 15.29% |
| 2026* | 4.85% | 4.87% | 5.92% | 5.49% |

*2021 and 2026 represent partial calendar years.*

![Annual Strategy Performance](../Charts/08-etf-annual-performance.png)

### 5.1 Downside Protection in 2022

During the 2022 market decline, Strategy V2 recorded a loss of 7.92%, compared with an 18.18% loss for SPY.

This represented approximately 56.4% lower loss magnitude relative to SPY.

### 5.2 Relative Outperformance in 2025

Strategy V2 achieved a return of 20.80% in 2025, outperforming SPY by 3.08 percentage points.

These results demonstrated that relative strategy performance varied across market conditions.

## 6. Key Research Findings

- Improved historical data coverage increased the number of backtesting observations by approximately 45.5%.
- Strategy V2 achieved the highest reported Sharpe ratio in the revised backtest.
- Both systematic strategies maintained substantially smaller historical maximum drawdowns than passive benchmarks.
- Passive SPY investing generated the highest cumulative return.
- Higher transaction costs materially reduced systematic strategy performance.
- Strategy V2's performance advantage over V1 diminished as transaction costs increased.
- Annual performance varied across market conditions.

## 7. Research Conclusion

The improved historical dataset provided a broader foundation for evaluating systematic ETF trading strategies.

Although the revised experiments continued to demonstrate potential downside risk management benefits, transaction cost sensitivity emerged as a significant limitation.

The results established a foundation for subsequent strategy optimization focused on improving portfolio efficiency, reducing unnecessary turnover, and balancing investment returns against downside risk.

## 8. Research Limitations

- All reported results represent historical simulations.
- Transaction costs are modeled estimates rather than actual execution expenses.
- The initial and improved backtests cover different historical periods.
- Performance differences cannot be attributed solely to improved data quality.
- The transaction cost scenarios do not capture every possible execution risk.
- Annual results for 2021 and 2026 cover partial calendar years.
- Sharpe ratios assume a 0% risk-free rate.
- Additional out-of-sample and forward testing is necessary.

## 9. Research Source

Original Python / Google Colab research notebook, exported November 26, 2026.

Performance visualizations were reconstructed from the original reported research outputs.

## 10. Disclaimer

Historical backtesting results do not represent actual investment returns and do not guarantee future performance.

## Intellectual Property

Copyright © 2026 Elias Tooma. All rights reserved.

Proprietary trading algorithms, source code, and specific strategy parameters are intentionally excluded from this public documentation.
