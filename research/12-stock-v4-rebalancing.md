# 12 · How rebalancing frequency affected Stock V4

Across 119 strategies, switching from a 10-session schedule to 21 sessions improved annualized return for **99 strategies** and Sharpe ratio for **100**. The median within-strategy gain was **0.7587 percentage points** a year. The 10-session schedule edged ahead in the overlapping 2018–2025 window, and none of the 595 configurations exceeded either benchmark’s full-period annualized return.

![Median annualized returns by schedule and subperiod](../Charts/61-frequency.svg)

## What changed with the schedule?

The study held the set of strategies fixed and tested each at five intervals over 2,766 trading sessions from January 2, 2015 through December 31, 2025. The historical universe included 782 securities across the sample. The 119 portfolios included standalone strategies and blends sharing the same signals. The counts describe related portfolios, so they cannot be treated as independent statistical trials. Each portfolio started with $5,000. The first trading session anchored each schedule. The engine applied a one-way fee of 1 basis point and slippage of 5 basis points on trades. The table gives medians across the 119 strategies at each interval. Orders and modeled costs cover the entire simulation.

| Sessions | Annualized return | Sharpe | Max drawdown | Orders | Costs |
|---:|---:|---:|---:|---:|---:|
| 1 | 0.5950% | 0.1156 | −27.8294% | 19,091 | $1,342.92 |
| 3 | 2.2635% | 0.3119 | −24.0501% | 6,959 | $805.74 |
| 5 | 2.1707% | 0.2650 | −19.8570% | 4,398 | $574.00 |
| 10 | 2.6645% | 0.3388 | −19.3892% | 2,397 | $355.50 |
| 21 | 3.2413% | 0.4030 | −16.7392% | 1,250 | $228.12 |

Daily rebalancing produced the highest median costs. No strategy improved its annualized return by moving from 10 sessions to daily trading. At 21 sessions the median paired cost reduction was $132.9141 and the median paired drawdown improvement was 2.8405 percentage points. Changing the schedule also changes holdings between trades, so these comparisons cannot isolate the effect of costs.

**Why two return differences?** Subtracting the two group medians gives 3.2413% − 2.6645% = 0.5768 percentage points. The paired calculation takes each strategy’s 21-session return minus its own 10-session return, then finds the median of those 119 differences. That answers the question of how the typical strategy changed.

## Which portfolios led?

All [15 highest in-sample Sharpe ratios](12-top-sharpe.csv) came from the 21-session schedule. Standalone mean reversion led with a 0.6849 Sharpe ratio, 9.1085% annualized return and −18.0478% maximum drawdown. Its average exposure was 49.6836%. This ranking uses the same sample that produced the schedule comparison. It provides no independent evidence that the leader will persist.

## Where the result reversed

| Continuous portfolio window | 10 sessions | 21 sessions |
|---|---:|---:|
| 2015–2019 | 0.6282% | 2.5262% |
| 2020–2022 | **3.3910%** | 0.2069% |
| 2023–2025 | 5.0991% | 7.0057% |

The 10-session schedule led all five schedules in 2020–2022. Portfolios carried forward across these windows. The windows describe the same historical sample and provide no independent holdout.

### Sensitivity to the start date

Over **2018–2025**, the 10-session median annualized return was **2.5339%**, ahead of **2.4974%** for 21 sessions by just **0.0365 percentage points** using displayed values. Median Sharpe also favored 10 sessions (0.3462 versus 0.3174). The 21-session schedule had a milder median drawdown (−16.6622% versus −19.3892%). This window overlaps the three periods above. It measures the existing portfolios from the prior close and does not reset positions in 2018.

## How the simulation handled a trading halt

The strict engine completed 572 configurations. A [Regeneron trading halt](https://newsroom.regeneron.com/news-releases/news-release-details/trading-regeneron-common-stock-halted-0/) on June 9, 2015 blocked 23 others. All 23 blocks occurred in daily portfolios. Dropping them would have left 96 strategies available across all five schedules. The initial 96-strategy daily median was 0.3710%, compared with 0.5950% for the complete 119. This difference reflects a change in sample composition and cannot measure the halt’s causal effect.

The replay preserved the strict results, carried the last close as an indicative valuation and kept the halted position unavailable for trading or funding purchases. The engine left missing trade prices blank and applied the move from the previous close to the observed reopening price when trading resumed. The notebook records no REGN orders on June 9. Its trade-and-quote evidence was transcribed from a prior user report. This review did not inspect raw trades. The saved run passed five synthetic accounting tests and 23 pre-halt history checks. All [23 replays](12-halt-replays.csv) completed. The saved reconciliation matched final equity for all 595 paths.

## Interpretation and limits

Annualized return is `(ending equity / starting equity) ** (252 / sessions) - 1`. Sharpe uses mean daily simple return divided by the sample standard deviation, multiplied by the square root of 252, with a zero risk-free rate. Drawdown includes starting equity in the running peak. Costs sum fees and slippage. Exposure equals invested value divided by equity. Each portfolio’s exposure and receivables shares are averaged over time before taking the median across strategies. The engine rebalanced tradable positions at scheduled opens and allowed forced membership exits between scheduled dates. Unsettled receivables counted toward equity but could not fund purchases. Actual settlement timing remains unverified.

The SPY and QQQ controls assume frictionless reinvestment. Both CRSP series start with the first session’s open-to-close return and then compound daily total returns. Median exposure for the 21-session portfolios was 35.4189%. Differences in exposure, reinvestment and costs limit direct comparisons. The 21-session result warrants an independent test before selecting a schedule. No multiple-testing adjustment or independent validation was completed in this study.

## Sources and verification

The study used CRSP US stock data through WRDS. The halt review also draws on a reported TAQ check and the issuer announcement linked above. Only research outputs and analysis code are included. The underlying market records and portfolio paths remain private.

[Download all 595 portfolio results](12-portfolios.csv). Each row identifies one strategy and one rebalance interval. The public export preserves the original portfolio metrics and omits four benchmark-relative columns. The original source file matched its SHA-256 manifest. Recomputing the frequency and paired comparisons from the source tables reproduced the published values at displayed precision.

## Reproducing the comparison

The tables come from saved Stock V4 outputs for stages 43K.8D–43K.8G. Run [the analysis script](12-analysis.py) with `python research/12-analysis.py` after installing Matplotlib to check the aggregate tables and rebuild the figure. The package contains [full-period medians](12-frequency.csv), [paired differences](12-paired.csv) and [subperiods](12-periods.csv). Return, exposure, turnover and drawdown columns use percentages. Paired return and drawdown changes use percentage points.

The [execution engine](https://github.com/EliasTooma/quantitative-trading-research/blob/00424712d28aff420f9e724ca09b2cd8e30d9e2a/research/source/10/43K_8B_execution_engine.py) and [halt handling](https://github.com/EliasTooma/quantitative-trading-research/blob/00424712d28aff420f9e724ca09b2cd8e30d9e2a/research/source/10/43K_8F_halt_accounting.py) require upstream notebook state. The [metrics script](12-metrics.py) includes the original 43K.8G performance functions and paired comparison logic. With NumPy and pandas installed, run `python research/12-metrics.py` for a synthetic formula check.

Run `python research/verify-studies-12-13.py` from the repository root with NumPy and pandas installed. The [verification script](verify-studies-12-13.py) checks unique portfolio keys, recalculates annualized returns from ending equity, reconciles trading costs, and compares the paired results and group medians with both reports. These checks use saved simulation results. They do not rerun trades, reconstruct daily paths or independently validate market inputs.


## Recorded full-grid numerical checks

The saved 43K.8G comparison reports 595 of 595 final-equity matches, maximum equity equation error of 1.8189894035458565e-12, maximum daily return reconciliation error of zero, and maximum daily accounting error of 5.4569682106375694e-12. These are original notebook-reported checks, not independently reconstructed daily curves.

| Full-period frictionless benchmark | Annualized return | Sharpe (zero RF) | Maximum drawdown | Ending equity |
|---|---:|---:|---:|---:|
| SPY | 13.4166% | 0.7971 | −33.6999% | $19,911.8837 |
| QQQ | 18.4932% | 0.8824 | −35.1225% | $32,199.0915 |

Values are transcribed at the displayed precision from the saved 43K.8G output. Benchmark exposure and modeled costs differ from the strategy portfolios.

---

Wharton Research Data Services (WRDS) was used in preparing Quantitative Trading Research (12 stock v4 rebalancing). This service and the data available thereon constitute valuable intellectual property and trade secrets of WRDS and/or its third-party suppliers.
