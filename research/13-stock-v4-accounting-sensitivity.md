# 13 · How trading costs and settlement affected Stock V4

**Trading costs explained much of the gap between daily and 21-session rebalancing in this simulation.** At full costs, every one of the 119 strategies earned a higher annualized return on the 21-session schedule. At half costs, 107 did. With costs removed, 60 favored the 21-session schedule and 59 favored daily trading. The median advantage for the slower schedule fell from 2.3789 to 0.0234 percentage points.

![Cost removal lifted daily returns most. The 21-session schedule won 119, 107 and 60 comparisons at full, half and zero trading costs.](../Charts/62-accounting-sensitivity.svg)

## What changed in the experiment?

[Study 12](12-stock-v4-rebalancing.md) compared 119 strategies at intervals of 1, 3, 5, 10 and 21 trading sessions. This study kept each strategy’s targets and schedule fixed and varied two assumptions.

- **Trading costs.** The full-cost model charged a one-way fee of 1 basis point and modeled slippage of 5 basis points. The half-cost and zero-cost scenarios scaled both together.
- **Settlement.** The baseline included distributions and recoveries from terminal events in portfolio equity but kept these amounts unavailable for purchases. The alternatives released one or both categories into cash after a hypothetical delay. The lag counts trading sessions from recognition, independently of the rebalance interval.

The experiment used $5,000 per portfolio over 2,766 sessions from January 2, 2015 through December 31, 2025. It reused 595 baseline results and added 4,760 scenario simulations for **5,355 results**. Two baseline control replays were separate checks. The simulator retained the halt treatment for the same 23 daily portfolios, rejected missing terminal returns under the strict policy, left missing trade prices unfilled and paid no interest on cash.

## Nine scenarios, matched portfolio by portfolio

Each row covers the same 595 portfolios. The change columns show the median of each portfolio’s change from baseline, in percentage points (pp). A negative drawdown change means the worst decline deepened. The return column is the median annualized return across portfolios. Subtracting two such medians can give a different answer from the paired change.

| Scenario | Median return | Paired return change (pp) | Paired drawdown change (pp) | Higher returns vs baseline |
|---|---:|---:|---:|---:|
| Baseline | 2.2906% | 0.0000 | 0.0000 | — |
| Half costs | 2.8587% | +0.5419 | +0.8352 | 595 |
| Zero costs | 3.6383% | +1.0896 | +1.6729 | 595 |
| Distributions after 21 sessions | 2.3649% | +0.0689 | −0.4807 | 555 |
| Terminal recoveries after 21 sessions | 2.9340% | +0.4545 | −2.5185 | 549 |
| Both after 10 sessions | 3.0737% | +0.5629 | −2.9031 | 558 |
| Both after 21 sessions | 3.0181% | +0.5389 | −3.0406 | 557 |
| Both after 42 sessions | 3.0342% | +0.5316 | −3.1296 | 556 |
| Zero costs and both after 21 sessions | 4.5560% | +1.9745 | −0.9165 | 595 |

### Where the capital went

At full costs, releasing both categories after 21 sessions reduced the average receivables share from 16.1515% to 0.2441%. Average exposure rose from 37.1454% to 44.0392%, while cash rose from 46.7031% to 55.7167%. Much of the released capital remained in cash. This explains why the next research question concerns how the strategy sets exposure.

Terminal recoveries had the larger standalone effect on median paired return. Releasing both categories after 21 sessions improved returns for 557 portfolios and reduced them for 38. The median drawdown deepened by 3.0406 percentage points. The improvement in return came with additional downside risk.

### Why the effects do not add up

Removing costs raised median paired annualized return by 2.6282 pp for daily portfolios and 0.3994 pp for 21-session portfolios. Releasing both categories after 21 sessions at full costs raised it by 0.2281 and 0.6835 pp respectively.

For each portfolio, the study subtracted the separate effects of cost removal and settlement from the joint effect. The median residual was +0.4720 pp for daily trading and +0.0738 pp for 21-session trading. The calculation takes the median after subtraction. Adding independently calculated medians will generally give a different result.

## How far did the most favorable assumptions go?

**None of the 5,355 results exceeded SPY or QQQ in annualized return.** The saved review reconstructed the original frictionless, reinvested benchmark returns from the baseline return differences. Exposure and trading costs differed from the benchmarks.

Daily mean reversion produced the highest annualized return, 10.4924%, with zero costs and both receivable categories released after 21 sessions. Its maximum drawdown was −31.0590%. With those same assumptions, 21-session mean reversion returned 10.1710% with a −18.8596% drawdown. The highest Sharpe ratio, 0.8051, came from a different portfolio, a daily 50/50 pullback and mean-reversion blend with zero costs and baseline settlement.

The scenarios share strategies and historical observations. These rankings are descriptive and have no independent holdout. Actual payment dates were not verified. Zero trading costs provide a sensitivity test, and the assumed delays do not establish real settlement rules.

## What the headline comparison leaves out

With zero costs and baseline settlement, daily rebalancing had a higher group median annualized return than 21-session rebalancing (3.7614% versus 3.6574%). Pairing each strategy with itself gives a different comparison. Daily won 59 times, lost 60 times and had a median disadvantage of 0.0234 percentage points. The group medians describe two distributions. The paired comparison measures how the same strategies changed.

- [Full-cost leaders](13-full-cost-leaders.csv). Among the three joint settlement delays at full trading costs, all 15 highest Sharpe results used 21-session rebalancing. Six distinct strategies appear because the same strategy can rank at several delays. Standalone mean reversion with a 21-session delay returned 9.3780% annualized with a 0.6842 Sharpe and −18.9545% maximum drawdown. The 42-session delay also displayed a 0.6842 Sharpe at four decimals.
- [Consistency across schedules](13-robustness.csv). With full costs and both receivables released after 21 sessions, the 25% strict trend and 75% risk sector blend led the 119 strategies by median Sharpe across five schedules (0.4865). Its median annualized return was 4.4540%. Only the 20 highest median Sharpe rows were printed. These results measure sensitivity to schedules within the same historical sample.
- [Correlation matrix](13-correlations.csv). Across 595 portfolios in that same scenario, annualized return correlated −0.6923 with order count and −0.6414 with costs. The portfolios share signals and market observations. These associations alone cannot establish causality.
- [Cost burden](13-cost-burden.csv). Median cumulative fees and slippage amounted to 26.8583% of initial capital for daily portfolios and 4.5624% for 21-session portfolios. These percentages measure cumulative costs over 2015–2025 relative to the original $5,000.

## Evidence and reproduction

The source is the saved Stock V4 notebook output for stages 43K.8H.0, 43K.8H and 43K.8H.1, following the historical CRSP study through WRDS. The original run logged 595 final-equity and 595 cost controls passing. Its review recorded successful checksum and readback checks for three private result tables. The original run did not save individual sensitivity curves.

[Download all 5,355 portfolio results](13-portfolios.csv). Each row gives one strategy, rebalance interval and scenario. The CSV preserves all 24 result columns from the original Parquet table. The results, paired comparison and aggregate files matched their SHA-256 manifest. The 595 baseline rows matched [Study 12](12-portfolios.csv) on annualized return, Sharpe, maximum drawdown, total trading costs and ending equity. The 45 scenario-by-frequency groups and all nine daily versus 21-session comparisons agreed with the published tables at displayed precision.

Run `python research/verify-studies-12-13.py` from the repository root with NumPy and pandas installed. The [verification script](verify-studies-12-13.py) checks unique portfolio keys, recalculates annualized returns from ending equity, reconciles trading costs, and compares the paired results and group medians with both reports. These checks use saved simulation results. They do not rerun trades, reconstruct daily paths or independently validate market inputs.

Run [13-analysis.py](13-analysis.py) from the repository with Python 3, pandas, NumPy and Matplotlib using `python research/13-analysis.py`. It reads the nine tables linked here and [Study 12’s baseline](12-frequency.csv) and rebuilds the figure.

| File | Contents |
|---|---|
| [Policies](13-policies.csv) | Cost multipliers and settlement delays. Blank means no release. |
| [Grid](13-grid.csv) | 45 combinations of scenario and frequency, each summarizing 119 strategies |
| [Summary](13-summary.csv) | Matched comparisons, capital shares, benchmark counts and daily versus 21-session results |
| [Effects](13-effects.csv) | Median paired changes and interactions by frequency |
| [Leaders](13-leaders.csv) | Top 15 by return and top 15 by Sharpe, with possible overlap |
| [Full-cost leaders](13-full-cost-leaders.csv) | 15 highest Sharpe results across the three combined settlement delays at full cost |
| [Robustness](13-robustness.csv) | Top 20 strategies by median Sharpe across the five schedules under COMBINED_21 |
| [Correlations](13-correlations.csv) | Pearson correlations across the 595 COMBINED_21 portfolios |
| [Cost burden](13-cost-burden.csv) | Cumulative baseline costs as a percentage of starting capital |

## Loading the simulation policies

[13-simulation.py](13-simulation.py) preserves the original scenario wrapper with two enclosing variables exposed as keyword arguments. It requires the notebook’s targets, engine inputs, halt keys and policy, cost constants, [standard engine](source/10/43K_8B_execution_engine.py) and [halt engine](source/10/43K_8F_halt_accounting.py). It cannot replay the study from the public tables alone.

The policy loader maps the CSV columns to the engine’s dictionary keys, converts delays to integers and maps blank delays to Python’s None. Run this example from the repository root.

```python
import runpy

wrapper = runpy.run_path("research/13-simulation.py")
policies = wrapper["load_policies"]("research/13-policies.csv")
print(policies["COMBINED_21"])
```

For a historical simulation, define the wrapper in the original notebook namespace and pass one converted policy to `simulate_case` with the original halt keys. The loader matched all nine saved policies. Eighteen mock calls checked argument routing through both engine branches without running a backtest.


## Recorded final review checks

The saved 43K.8H.1 review reports capital identity verified, annualization matched with maximum difference of 0.0 percentage points, benchmark comparison completed, original research integrity passed, 5,355 configurations reviewed and 595 matched portfolios. The review ran zero new backtests and submitted zero broker orders. These are original recorded checks; they do not establish actual settlement dates or independent out-of-sample validity.

---

Wharton Research Data Services (WRDS) was used in preparing Quantitative Trading Research (13 stock v4 accounting sensitivity). This service and the data available thereon constitute valuable intellectual property and trade secrets of WRDS and/or its third-party suppliers.
