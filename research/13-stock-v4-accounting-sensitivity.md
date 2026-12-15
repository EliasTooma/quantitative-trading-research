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

## Evidence and reproduction

The source is the saved Stock V4 notebook output for stages 43K.8H and 43K.8H.1, following the historical CRSP study through WRDS. The original run logged 595 final-equity and 595 cost controls passing. Its review recorded successful checksum and readback checks for three private result tables. The original run did not save individual sensitivity curves.

For publication, the aggregate checks matched 40 baseline fields against Study 12, verified the 45 scenario and frequency medians against ending equity, and checked counts and capital shares. The original 5,355-row table was unavailable for independent recalculation. No new historical simulation was run.

Run [13-analysis.py](13-analysis.py) from the repository with Python 3, pandas, NumPy and Matplotlib using `python research/13-analysis.py`. It reads the five tables below and [Study 12’s baseline](12-frequency.csv) and rebuilds the figure.

| File | Contents |
|---|---|
| [Policies](13-policies.csv) | Cost multipliers and settlement delays. Blank means no release. |
| [Grid](13-grid.csv) | 45 combinations of scenario and frequency, each summarizing 119 strategies |
| [Summary](13-summary.csv) | Matched comparisons, capital shares, benchmark counts and daily versus 21-session results |
| [Effects](13-effects.csv) | Median paired changes and interactions by frequency |
| [Leaders](13-leaders.csv) | Top 15 by return and top 15 by Sharpe, with possible overlap |

[13-simulation.py](13-simulation.py) preserves the original scenario wrapper with two enclosing variables exposed as keyword arguments. It requires the notebook’s targets, engine inputs, halt keys and policy, cost constants, [standard engine](source/10/43K_8B_execution_engine.py) and [halt engine](source/10/43K_8F_halt_accounting.py). It cannot replay the study from the public tables alone.
