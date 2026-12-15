# 07 — Combined ETF & Crypto V3 Portfolio Analysis

**Author:** Elias Tooma  
**Research Period:** January 2023 – October 2026  
**Documentation:** December 2026  
**Classification:** Quantitative Research | Multi-Asset Portfolio | Historical Backtesting

---

## 1. Research Overview

Following the development of ETF V3-B and Crypto V3, the next stage of research examined the potential benefits of combining both systematic trading strategies within a diversified multi-asset portfolio.

The objective was to evaluate whether combining traditional financial assets and cryptocurrency exposure could improve the relationship between portfolio returns and downside risk.

Rather than focusing exclusively on maximizing returns, the research emphasized capital preservation, diversification, benchmark-relative performance, and drawdown management.

## 2. Research Objectives

- Evaluate the historical performance of a combined ETF and cryptocurrency portfolio.
- Compare standalone strategy performance against combined portfolio performance.
- Assess potential diversification benefits.
- Measure maximum drawdown and annualized returns.
- Compare results against the SPY benchmark.
- Establish a foundation for future portfolio allocation research.

## 3. Portfolio Construction

The combined portfolio was evaluated using an initial equal-weight allocation between the two independently developed strategies.

| Portfolio Component | Initial Allocation | Initial Capital |
|---|---:|---:|
| ETF V3-B | 50% | $2,500 |
| Crypto V3 | 50% | $2,500 |
| Total | 100% | $5,000 |

All comparison portfolios were normalized to $5,000 in initial simulated capital.

Estimated transaction costs were included in the reported historical results.

The combined portfolio represents a research-level allocation of the two strategies rather than a separate live trading system.

## 4. Historical Performance Results

### January 2023 – October 2026

| Strategy | Final Portfolio Value | Total Return* | Annualized Return | Maximum Drawdown |
|---|---:|---:|---:|---:|
| ETF V3-B | $8,643 | 72.86% | 15.35% | -11.13% |
| Crypto V3 | $12,855 | 157.10% | 27.94% | -21.75% |
| Combined V3 | $10,749 | 114.98% | 22.10% | -13.56% |
| SPY Benchmark | $10,301 | 106.02% | 20.75% | -18.76% |

*Total returns are calculated from the rounded final portfolio values reported in the original project overview.

All results represent historical simulations and do not reflect live investment performance.

## 5. Final Portfolio Value Comparison

![Combined V3 Final Portfolio Value](../Charts/29-combined-v3-final-portfolio-value.png)

Crypto V3 generated the highest historical ending portfolio value, reaching $12,855 from an initial simulated investment of $5,000.

The Combined V3 portfolio reached $10,749, exceeding the SPY benchmark by $448.

Although the combined portfolio generated lower returns than the standalone cryptocurrency strategy, it experienced a substantially smaller maximum drawdown.

## 6. Annualized Return Analysis

![Combined V3 Annualized Return](../Charts/30-combined-v3-annualized-return.png)

The combined portfolio achieved a reported annualized return of 22.10%, compared with 20.75% for the SPY benchmark.

This represents an annualized return advantage of 1.35 percentage points during the evaluated historical period.

The combined allocation also improved annualized returns by 6.75 percentage points relative to the standalone ETF strategy.

## 7. Risk and Return Analysis

![Combined V3 Risk Return Comparison](../Charts/31-combined-v3-risk-return-comparison.png)

Maximum drawdown was used as a primary measure of historical downside risk.

| Comparison | Reduction in Drawdown Magnitude |
|---|---:|
| Combined V3 vs. Crypto V3 | 8.19 percentage points |
| Combined V3 vs. SPY | 5.20 percentage points |

The combined portfolio experienced a maximum drawdown of -13.56%, compared with -21.75% for Crypto V3 and -18.76% for SPY.

ETF V3-B remained the most defensive of the evaluated portfolios, recording the smallest maximum drawdown at -11.13%.

The combined portfolio demonstrated a historical trade-off between the higher return potential of cryptocurrency exposure and the lower observed downside risk of the ETF strategy.

## 8. Benchmark Comparison

Relative to the SPY benchmark, Combined V3 demonstrated:

- $448 higher final simulated portfolio value.
- Approximately 8.96 percentage points higher cumulative return.
- 1.35 percentage points higher annualized return.
- 5.20 percentage points smaller maximum drawdown.

These findings indicate that the combined strategy achieved both higher reported returns and a smaller observed maximum drawdown than SPY during the selected historical period.

However, SPY is a traditional equity benchmark and does not fully represent the asset exposure or risk characteristics of a mixed ETF and cryptocurrency portfolio.

## 9. Diversification Findings

The historical results suggest that combining independently developed strategies may provide a more balanced portfolio profile than relying exclusively on either strategy.

Key observations include:

- Crypto V3 provided the highest historical return potential.
- ETF V3-B provided the strongest historical drawdown protection.
- Combined V3 retained exposure to both strategies while moderating the cryptocurrency strategy's observed downside risk.
- Combined V3 exceeded the SPY benchmark in both reported annualized return and maximum drawdown performance.

These observations are consistent with potential diversification benefits. However, they do not establish a persistent statistical diversification advantage without additional correlation and portfolio-level analysis.

## 10. Research Limitations

Several limitations must be considered when interpreting these findings:

- Historical periods had been previously examined during strategy development.
- Historical results do not constitute independent out-of-sample validation.
- Cryptocurrency simulations used Binance historical prices rather than Alpaca execution data.
- Estimated transaction costs may differ from actual execution costs.
- Market conditions, liquidity, slippage, and trading fees may affect future performance.
- The original combined portfolio equity series and detailed rebalancing records were not available for this documentation.
- Portfolio correlation, volatility, and Sharpe ratios are therefore not reported.
- Supporting charts were reconstructed from the rounded historical results documented in the December 2026 project overview rather than generated through a new backtest.

Historical performance is not a guarantee of future results.

## 11. Future Research Directions

Potential areas for further investigation include:

- Dynamic portfolio allocation.
- Volatility-based position sizing.
- Cross-asset correlation analysis.
- Risk-adjusted capital allocation.
- Portfolio rebalancing efficiency.
- Transaction cost sensitivity.
- Alternative multi-asset benchmarks.
- Independent forward testing.

These research directions provide a foundation for evaluating subsequent strategy improvements, including V3.1.

## 12. Conclusion

The Combined V3 portfolio demonstrated a promising historical balance between return generation and downside risk management.

During the January 2023 – October 2026 evaluation period, the portfolio achieved a final simulated value of $10,749, a reported annualized return of 22.10%, and a maximum drawdown of -13.56%.

The findings support continued investigation into multi-asset systematic trading and portfolio-level risk management.

Further independent validation and paper-trading evidence are necessary before considering any live-capital deployment.

---

## Research Source

Elias Tooma — Algorithmic Trading Project Overview, December 2026.

---

*This research is part of an independent quantitative finance and algorithmic trading development project. Proprietary strategy logic, execution parameters, and source code are intentionally excluded from the public repository.*

*For research and educational purposes only. All reported results are historical simulations and do not constitute investment advice.*

