# Cryptocurrency V1–V3 — Strategy Research, Optimization & Model Selection

**Author:** Elias Tooma  
**Research date:** November 27, 2026  
**Research category:** Quantitative Finance, Digital Assets & Algorithmic Trading  
**Environment:** Python / Google Colab  
**Status:** Historical Research Completed — Crypto V3 Selected for Paper Trading

## 1. Research Objective

Following the development and deployment of the automated ETF trading strategy, the research project expanded into cryptocurrency markets.

The objective was to investigate whether systematic cryptocurrency trading strategies could generate consistent risk-adjusted returns while controlling portfolio exposure, transaction costs, and maximum drawdown.

The research focused on:

- Historical cryptocurrency data collection.
- Data quality assessment and validation.
- Multi-timeframe strategy evaluation.
- Technical and momentum-based trading strategies.
- Portfolio construction and position sizing.
- Transaction cost sensitivity.
- Market regime classification.
- Risk-adjusted performance.
- Strategy selection for automated paper trading.

## 2. Historical Market Data Collection

Three cryptocurrencies were selected for the initial research.

| Cryptocurrency | Trading Symbol |
|---|---|
| Bitcoin | BTC |
| Ethereum | ETH |
| Solana | SOL |

Historical data availability was initially investigated using Yahoo Finance and Alpaca.

Limitations in historical intraday data coverage led to the use of Binance historical market archives for the primary research dataset.

### 2.1 Dataset Specifications

| Parameter | Description |
|---|---|
| Historical Start Date | January 1, 2021 |
| Historical End Date | October 31, 2026 |
| Historical Data Frequency | One-Minute Candles |
| Cryptocurrencies | 3 |
| Months per Cryptocurrency | 70 |
| Monthly Data Files | 210 |
| Total Market Observations | 9,198,380 |
| Reported Data Storage | 313.94 MB |
| Initial Simulated Capital | $5,000 |
| Base One-Way Transaction Cost | 0.30% |
| Estimated Round-Trip Cost | 0.60% |

### 2.2 Historical Data Coverage

| Asset | Expected Observations | Actual Observations | Missing Observations | Coverage |
|---|---:|---:|---:|---:|
| BTCUSDT | 3,067,200 | 3,066,127 | 1,073 | 99.965% |
| ETHUSDT | 3,067,200 | 3,066,127 | 1,073 | 99.965% |
| SOLUSDT | 3,067,200 | 3,066,126 | 1,074 | 99.965% |
| Total | 9,201,600 | 9,198,380 | 3,220 | 99.965% |

Despite the high overall data coverage, individual missing observations later proved significant for calculating long-term technical indicators.

## 3. Research Methodology

The collected one-minute market data was aggregated into six research timeframes.

| Timeframe | Candles per Cryptocurrency |
|---|---:|
| 5 Minutes | 613,227 |
| 15 Minutes | 204,410 |
| 30 Minutes | 102,207 |
| 1 Hour | 51,106 |
| 4 Hours | 12,780 |
| Daily | 2,130 |

### 3.1 Historical Research Periods

| Research Period | Start Date | End Date |
|---|---|---|
| Training | January 1, 2021 | December 31, 2023 |
| Validation | January 1, 2024 | December 31, 2024 |
| Historical Diagnostic | January 1, 2025 | October 31, 2026 |

The historical diagnostic period was initially used for evaluating previously selected V1 configurations.

Because its results subsequently influenced V2 and V3 development, it is not considered an untouched out-of-sample testing period for those later strategies.

## 4. Crypto V1 — Initial Strategy Experiments

Eight strategy families were evaluated across six timeframes and three cryptocurrencies.

The strategy families included:

- Moving average strategies.
- Relative Strength Index strategies.
- Momentum strategies.
- Bollinger Band strategies.
- Donchian Channel strategies.
- Volatility and momentum strategies.
- Average True Range trend strategies.
- Combined technical indicator strategies.

Specific signal calculations, thresholds, and proprietary parameters are excluded from this public documentation.

### 4.1 Initial Experimental Scale

| Research Component | Quantity |
|---|---:|
| Strategy Families | 8 |
| Trading Timeframes | 6 |
| Cryptocurrency Assets | 3 |
| Initial Strategy Configurations | 144 |

### 4.2 Trading Timeframe Performance

| Timeframe | Configurations Tested | Profitable Configurations | Average Training Return |
|---|---:|---:|---:|
| 5 Minutes | 24 | 0 | -100.00% |
| 15 Minutes | 24 | 0 | -98.60% |
| 30 Minutes | 24 | 0 | -96.71% |
| 1 Hour | 24 | 1 | -71.25% |
| 4 Hours | 24 | 10 | 101.35% |
| Daily | 24 | 15 | 262.38% |
| Total | 144 | 26 | — |

![Crypto V1 Timeframe Profitability](../Charts/17-crypto-v1-timeframe-profitability.png)

*Figure 1: Profitability distribution across the initial 144 strategy configurations.*

The initial experiments demonstrated that higher-frequency strategies struggled substantially under the modeled transaction cost assumptions.

None of the tested five-minute, fifteen-minute, or thirty-minute configurations produced positive training returns.

Lower-frequency strategies demonstrated more promising historical results, although profitability during training did not necessarily translate into consistent performance during validation.

### 4.3 Strategy Qualification and Risk Control

Following improvements to the backtesting engine, the 144 configurations were evaluated across training and validation periods.

Only three configurations passed the initial qualification criteria.

Subsequent research investigated seven profitable and consistent candidates across four position-sizing scenarios, producing 28 additional position-sizing tests.

Six configurations passed the subsequent risk-control screening.

These experiments demonstrated the importance of evaluating investment returns alongside drawdown, trading costs, and consistency across historical periods.

## 5. Crypto V1 — Historical Diagnostic Results

Equal-weight and optimized-weight strategy portfolios were constructed and evaluated against passive cryptocurrency benchmarks.

### 5.1 Portfolio and Benchmark Comparison

**Historical diagnostic period: January 2025 – October 2026**

| Portfolio | Final Value | Total Return | Maximum Drawdown | Sharpe Ratio |
|---|---:|---:|---:|---:|
| V1 Equal Weight | $4,098.46 | -18.03% | -23.50% | -1.53 |
| V1 Optimized Weight | $4,177.94 | -16.44% | -21.54% | -1.53 |
| Bitcoin Buy & Hold | $4,133.00 | -17.34% | -52.97% | -0.04 |
| Ethereum Buy & Hold | $3,368.88 | -32.62% | -67.55% | 0.02 |
| Solana Buy & Hold | $2,515.83 | -49.68% | -76.26% | -0.13 |
| Equal Crypto Buy & Hold | $3,339.24 | -33.22% | -63.42% | -0.11 |
| Cash | $5,000.00 | 0.00% | 0.00% | 0.00 |

![Crypto V1 Historical Diagnostic Performance](../Charts/18-crypto-v1-diagnostic-performance.png)

*Figure 2: Historical diagnostic performance of Crypto V1 and passive benchmarks.*

Although the optimized strategy demonstrated lower maximum drawdown than the cryptocurrency buy-and-hold benchmarks, it failed to generate a positive investment return.

Both active portfolios recorded only five profitable months out of 22 months evaluated.

### 5.2 Transaction Cost Impact

| Metric | V1 Equal Weight | V1 Optimized Weight |
|---|---:|---:|
| Estimated Transactions | 326 | 326 |
| Estimated Trading Costs | $484.68 | $447.87 |
| Total Return | -18.03% | -16.44% |

Additional transaction cost sensitivity testing demonstrated that the optimized portfolio remained unprofitable even when transaction costs were removed.

Under a zero-cost assumption, the optimized portfolio returned -7.45%.

This indicated that transaction costs contributed to the negative performance but were not its only cause.

### 5.3 V1 Research Conclusion

Crypto V1 was not selected for automated deployment.

The historical results indicated that further improvements were necessary in strategy selection, portfolio construction, trading frequency, and adaptation to changing market conditions.

## 6. Crypto V2 — Portfolio Rotation Research

Following the unsuccessful V1 diagnostic results, the research shifted toward a systematic cryptocurrency portfolio rotation strategy.

Crypto V2 incorporated:

- Relative momentum evaluation.
- Trend-based asset screening.
- Dynamic portfolio allocation.
- Periodic portfolio rebalancing.
- Defensive cash allocation.
- Transaction cost controls.

The objective was to reduce unnecessary trading activity and improve portfolio performance across different market conditions.

## 7. Historical Data Quality Investigation

During Crypto V2 development, an issue was identified involving incomplete daily candles derived from the original one-minute historical data.

Although the overall historical dataset contained approximately 99.965% of expected observations, the incomplete daily candles disrupted the availability of long-term trend indicators.

### 7.1 Indicator Availability

| Cryptocurrency | Original Available Trend Signals | Corrected Available Trend Signals | Additional Available Signals |
|---|---:|---:|---:|
| Bitcoin | 1,459 | 1,931 | 472 |
| Ethereum | 1,459 | 1,931 | 472 |
| Solana | 1,421 | 1,931 | 510 |

An audit of the affected dates confirmed that valid daily opening and closing prices were available.

The data processing methodology was revised to retain those valid boundary prices.

The underlying missing intraday observations were not artificially reconstructed.

### 7.2 Impact of Data Correction

| Research Period | Original V2 Return | Corrected V2 Return | Original Drawdown | Corrected Drawdown |
|---|---:|---:|---:|---:|
| Training | 183.38% | 536.46% | -17.58% | -53.07% |
| Validation | 6.92% | 6.92% | -51.31% | -51.31% |
| Historical Diagnostic | -7.47% | -7.47% | -35.63% | -35.63% |

![Crypto V2 Historical Data Correction](../Charts/19-crypto-v2-data-correction.png)

*Figure 3: Original and corrected Crypto V2 historical backtesting results.*

The data correction materially increased historical indicator availability and changed the training-period results.

However, the corrected results also revealed substantially greater historical drawdown.

This demonstrated that missing data could distort both investment returns and measured portfolio risk.

The validation and historical diagnostic results remained unchanged.

## 8. Crypto V3 — Market Regime and Risk Optimization

Crypto V3 was developed to improve downside risk management and portfolio efficiency.

The revised strategy incorporated:

- Market regime classification.
- Relative momentum-based asset selection.
- Trend-based investment filters.
- Dynamic risk exposure.
- Defensive cash allocation.
- Periodic portfolio rebalancing.
- Transaction cost considerations.

The strategy was designed without leverage or short selling.

Proprietary indicator periods, allocation thresholds, signal weights, and execution parameters remain confidential.

### 8.1 Crypto V2 Versus Crypto V3

| Research Period | V2 Annual Return | V3 Annual Return | V2 Maximum Drawdown | V3 Maximum Drawdown |
|---|---:|---:|---:|---:|
| Training | 85.50% | 25.61% | -53.07% | -18.78% |
| Validation | 6.92% | 27.67% | -51.31% | -21.76% |
| Historical Diagnostic | -4.16% | 7.66% | -35.63% | -14.97% |

Crypto V3 sacrificed substantial training-period returns in exchange for lower historical drawdowns.

The revised strategy also achieved stronger returns and higher reported Sharpe ratios during validation and the historical diagnostic period.

### 8.2 Historical Diagnostic Comparison

| Performance Metric | Crypto V1 Optimized | Crypto V2 Corrected | Crypto V3 |
|---|---:|---:|---:|
| Initial Capital | $5,000 | $5,000 | $5,000 |
| Final Portfolio Value | $4,177.94 | $4,626.35 | $5,722.71 |
| Net Profit | -$822.06 | -$373.65 | $722.71 |
| Total Return | -16.44% | -7.47% | 14.45% |
| Annualized Return | -9.35% | -4.16% | 7.66% |
| Maximum Drawdown | -21.54% | -35.63% | -14.97% |
| Annualized Volatility | 6.30% | 37.77% | 20.16% |
| Sharpe Ratio | -1.53 | 0.08 | 0.47 |
| Estimated Transactions | 326 | 81 | 70 |
| Estimated Trading Costs | $447.87 | $167.09 | $78.44 |

![Crypto V2 and V3 Diagnostic Comparison](../Charts/20-crypto-v2-v3-diagnostic-comparison.png)

*Figure 4: Historical diagnostic portfolio performance comparison between Crypto V2 and Crypto V3.*

### 8.3 Optimization Improvements

Relative to Crypto V2, Crypto V3:

- Increased historical diagnostic final portfolio value by $1,096.36.
- Improved total return by 21.92 percentage points.
- Reduced maximum drawdown magnitude from 35.63% to 14.97%.
- Improved the reported Sharpe ratio from 0.08 to 0.47.
- Reduced estimated trading costs by approximately 53.1%.
- Reduced annualized volatility from 37.77% to 20.16%.

These results supported further evaluation of Crypto V3 within a controlled paper-trading environment.

## 9. Crypto V3 — Continuous Historical Backtest

A continuous historical simulation was conducted across the complete primary research period.

**Backtesting period: January 1, 2021 – October 31, 2026**

| Performance Metric | Crypto V3 |
|---|---:|
| Initial Simulated Capital | $5,000.00 |
| Final Portfolio Value | $15,293.40 |
| Net Profit | $10,293.40 |
| Total Return | 205.87% |
| Annualized Return | 21.14% |
| Annualized Volatility | 23.65% |
| Maximum Drawdown | -21.75% |
| Sharpe Ratio | 0.93 |
| Calmar Ratio | 0.97 |
| Estimated Transactions | 274 |
| Estimated Trading Costs | $593.89 |

![Crypto V3 Continuous Historical Performance](../Charts/21-crypto-v3-continuous-performance.png)

*Figure 5: Original continuous historical Crypto V3 portfolio simulation.*

The continuous backtest demonstrated positive historical investment performance under the modeled transaction cost assumptions.

However, the simulation includes previously examined research periods and does not represent independent forward-testing evidence.

## 10. Transaction Cost Stress Testing

Crypto V3 was evaluated across five one-way transaction cost scenarios during the historical diagnostic period.

| One-Way Cost | Final Value | Total Return | Maximum Drawdown | Sharpe Ratio | Trading Costs |
|---|---:|---:|---:|---:|---:|
| 0.00% | $5,804.58 | 16.09% | -14.86% | 0.51 | $0.00 |
| 0.10% | $5,777.18 | 15.54% | -14.89% | 0.49 | $26.26 |
| 0.30% | $5,722.71 | 14.45% | -14.97% | 0.47 | $78.44 |
| 0.50% | $5,668.70 | 13.37% | -15.04% | 0.44 | $130.16 |
| 1.00% | $5,535.74 | 10.71% | -15.21% | 0.38 | $257.49 |

![Crypto V3 Transaction Cost Sensitivity](../Charts/22-crypto-v3-transaction-cost-sensitivity.png)

*Figure 6: Historical diagnostic performance under alternative one-way transaction cost assumptions.*

Crypto V3 maintained positive historical diagnostic returns across all five tested transaction cost scenarios.

Nevertheless, higher transaction costs reduced both cumulative returns and reported risk-adjusted performance.

These findings supported further investigation of execution efficiency and actual brokerage costs.

## 11. Annual Performance Analysis

Separate annual backtests were conducted to investigate strategy behavior across different historical market environments.

Each annual simulation was independently initialized with $5,000.

| Year | Final Value | Total Return | Maximum Drawdown | Sharpe Ratio | Transactions |
|---|---:|---:|---:|---:|---:|
| 2021 | $5,828.88 | 16.58% | -17.68% | 0.71 | 39 |
| 2022 | $5,000.00 | 0.00% | 0.00% | 0.00 | 0 |
| 2023 | $8,319.62 | 66.39% | -13.87% | 1.92 | 78 |
| 2024 | $6,382.56 | 27.65% | -21.76% | 0.83 | 79 |
| 2025 | $5,839.69 | 16.79% | -14.97% | 0.74 | 49 |
| 2026* | $4,899.84 | -2.00% | -11.08% | -0.15 | 21 |

*2026 represents a partial calendar year ending October 31.*

![Crypto V3 Annual Performance](../Charts/23-crypto-v3-annual-performance.png)

*Figure 7: Independently initialized annual Crypto V3 historical simulations.*

### 11.1 Defensive Performance in 2022

During the 2022 historical simulation, the strategy remained in cash and recorded no transactions.

The simulation preserved its initial capital under the modeled assumptions.

### 11.2 Performance During 2023–2025

Crypto V3 generated positive historical returns during three consecutive annual simulations.

The strongest annual result occurred in 2023, with a simulated return of 66.39%.

### 11.3 Negative Performance in 2026

The partial 2026 simulation generated a negative return of 2.00%.

This result demonstrates that the strategy remained exposed to investment losses despite its defensive risk-management framework.

The annual simulations were initialized independently and should not be compounded to reproduce the continuous historical backtest.

## 12. Rebalancing Schedule Sensitivity

Additional research evaluated portfolio rebalancing across all seven days of the week.

The analysis demonstrated that the selected rebalancing schedule affected historical portfolio returns, maximum drawdown, and risk-adjusted performance.

No single schedule achieved the strongest result across every historical period and performance metric.

The selected schedule was retained for subsequent paper-trading evaluation.

Exact execution settings are excluded from this public documentation.

## 13. Crypto V3 Model Selection

Crypto V3 was selected for subsequent automated paper-trading implementation based on its historical balance of:

- Investment performance.
- Downside risk management.
- Transaction cost efficiency.
- Portfolio exposure controls.
- Defensive allocation.
- Operational simplicity.

The selection did not establish that Crypto V3 would generate positive future returns or outperform all passive cryptocurrency investments.

## 14. Key Research Findings

- More than 9.1 million historical one-minute market observations were collected and evaluated.
- The initial research evaluated 144 strategy configurations.
- Higher-frequency trading strategies struggled under the modeled transaction cost assumptions.
- Only three initial configurations passed the first qualification screening.
- Crypto V1 failed to generate positive historical diagnostic returns.
- Historical data gaps materially affected technical indicator availability and measured portfolio risk.
- Crypto V2 improved returns relative to V1 but introduced substantial drawdown exposure.
- Crypto V3 improved historical diagnostic returns while reducing drawdown and transaction costs relative to V2.
- Defensive allocation preserved simulated capital during the standalone 2022 backtest.
- Transaction costs remained a significant consideration.
- Negative performance remained possible despite the improved risk-management framework.

## 15. Research and Technical Skills Demonstrated

- Quantitative Finance
- Cryptocurrency Market Research
- Time-Series Analysis
- Historical Data Engineering
- Data Validation and Quality Control
- Python Programming
- Portfolio Optimization
- Technical Strategy Research
- Financial Modeling
- Risk Management
- Transaction Cost Modeling
- Statistical Performance Evaluation
- Strategy Selection
- Systematic Trading Research

## 16. Research Conclusion

The cryptocurrency research demonstrated the importance of evaluating investment strategies across multiple historical periods, transaction cost assumptions, and market conditions.

The unsuccessful V1 experiments provided evidence that higher trading frequency and strong training-period returns did not necessarily translate into consistent historical performance.

The subsequent V2 research identified a material data-processing limitation and demonstrated how incomplete historical observations could distort strategy performance and risk measurements.

Crypto V3 introduced a more defensive framework that improved the balance between historical returns, maximum drawdown, portfolio exposure, and execution efficiency.

The results established the foundation for the next development phase: implementing Crypto V3 within a separately controlled automated paper-trading environment.

## 17. Research Limitations

- All reported investment results represent historical simulations.
- Historical performance does not guarantee future investment results.
- Historical data was sourced from Binance USDT-denominated market archives rather than actual Alpaca execution records.
- Transaction costs represent modeled estimates.
- Actual execution may involve different liquidity, spreads, fees, and slippage.
- Previously examined historical periods influenced subsequent strategy development.
- Model selection may be affected by overfitting and selection bias.
- Corrected daily boundary prices do not eliminate missing underlying intraday observations.
- Independently initialized annual simulations are not equivalent to continuous compounded returns.
- The 2026 annual simulation covers a partial calendar year.
- Independent out-of-sample validation and forward testing remain necessary.
- No actual investment profitability is claimed.

## 18. Research Sources

Original Python / Google Colab cryptocurrency strategy research notebook:

Crypto_V1_Strategy_Research (3).ipynb

Research conducted on November 27, 2026.

Historical data sources investigated included Yahoo Finance, Alpaca, and Binance historical market archives.

Figures 3, 4, and 5 were recovered from the original notebook outputs.

Figures 1, 2, 6, and 7 were reconstructed from the original reported experimental results.

The proprietary research notebook and underlying source code are not included in this public repository.

## 19. Disclaimer

This publication documents independent quantitative finance research and historical strategy simulations for educational and research purposes.

It does not constitute investment advice or represent actual investment returns.

## Intellectual Property

Copyright © 2026 Elias Tooma. All rights reserved.

Proprietary trading algorithms, source code, signal calculations, strategy thresholds, portfolio allocation parameters, and execution settings are intentionally excluded from this public documentation.
