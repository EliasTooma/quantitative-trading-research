# 14 · What happened when Stock V4 invested more cash?

Raising the requested minimum exposure to **80%** improved annualized returns for all seven strategies in this pilot. All seven also experienced deeper drawdowns. Only Recovery and Risk Sector improved their Sharpe ratios.

The tradeoff varied considerably. Recovery gained 3.0492 percentage points of annualized return with a 1.6118-point increase in drawdown depth. Sector Low Volatility gained only 0.4699 points while its drawdown deepened by 20.3453 points.

![Changes in annualized return and drawdown depth at the 80% target for each strategy](../Charts/63-capital-deployment.svg)

## Why did the portfolios hold cash?

[Study 13](13-stock-v4-accounting-sensitivity.md) found that releasing receivables left much of the newly available money in cash. To investigate, the first stage examined 119 strategies over 2,766 sessions. Across 329,154 target observations, the strategies requested 44.1545% exposure on average.

In the original [Study 12](12-stock-v4-rebalancing.md) baseline, the 21-session portfolios averaged a scheduled target of 44.0111%. At the close of scheduled trading days, invested assets represented 35.7828% of total equity but 43.9787% of invested assets plus cash. The latter denominator excludes unsettled receivables. On that basis, the average gap was just 0.0324 percentage points. Low exposure reflected both the allocation rules and the cash unavailable for purchases. Closing values also include price movements after the opening trades.

## Pilot design

The pilot compared **seven standalone strategies across eight policies**, for 56 configurations. Each started with $5,000 and rebalanced every 21 trading sessions from January 2, 2015 through December 31, 2025. The control for each strategy was Study 13’s COMBINED_21 scenario. Fees were 1 basis point one way and slippage was 5 basis points. Both distributions and terminal recoveries became spendable after a hypothetical 21-session delay.

At each of 132 scheduled rebalances, the allocation function increased weights proportionally among stocks already selected. When a position or industry reached its limit, the function redirected the remaining allocation to eligible positions. It left zero-exposure signals and targets already above the requested level unchanged.

- Sector Score and Sector Low Volatility capped individual stocks at 12%. The other five strategies used 15%. All strategies limited each industry to 30% at target construction.
- The simulation used historical industry classifications from the signal date. It prohibited leverage and new selections.
- Increasing weights overrode the original volatility and market-regime exposure decisions wherever the target rose. The pilot therefore changed risk controls as well as cash usage.

## Results across seven strategies

Each column gives the median across strategies. Exposure is the average invested share of equity across all sessions for each portfolio. Attainment measures how often the **scheduled target weights** reached the requested level before execution. Original policies had no minimum.

| Requested minimum | Exposure | Annualized return | Sharpe | Max drawdown | Cumulative costs | Attainment |
|---|---:|---:|---:|---:|---:|---:|
| Original | 47.7267% | 4.2326% | 0.3746 | -22.6836% | $295.77 | — |
| 50% | 53.6813% | 4.8369% | 0.3768 | -29.1411% | $325.26 | 86.36% |
| 60% | 59.1384% | 4.8230% | 0.3563 | -32.8974% | $361.79 | 86.36% |
| 70% | 65.6117% | 5.2041% | 0.3639 | -36.8478% | $411.45 | 83.33% |
| 80% | 72.7976% | 5.2625% | 0.3531 | -38.4564% | $431.28 | 83.33% |
| 90% | 80.5141% | 5.2568% | 0.3408 | -38.4564% | $457.74 | 83.33% |
| 95% | 80.5141% | 5.2568% | 0.3408 | -38.4564% | $457.74 | 0.00% |
| 100% | 80.5141% | 5.2568% | 0.3408 | -38.4564% | $457.74 | 0.00% |

The 80% policy had the highest median annualized return, 5.2625%, versus 4.2326% for the controls. The median change calculated within each strategy was +0.8617 percentage points. Median paired drawdown depth increased by 13.0022 points. These paired changes differ from subtracting the group medians because the strategies occupying the middle rank can change.

**Higher requested exposure stopped changing performance.** No strategy reached a scheduled target of 95% or 100%. For each strategy, the 90%, 95% and 100% policies matched on annualized return, Sharpe, maximum drawdown and ending equity to within 0.0000001. Those rows represent separate requests with overlapping outcomes.

## Which policy had the highest Sharpe ratio?

The original policy led for five strategies. Recovery reached its highest Sharpe of 0.4527 at the 80% request and matched it at higher levels. Risk Sector reached the highest Sharpe in the pilot at 60%.

| Risk Sector policy | Annualized return | Sharpe | Maximum drawdown |
|---|---:|---:|---:|
| Original | 6.4083% | 0.6144 | -15.2547% |
| 60% | 8.4358% | 0.6374 | -18.2823% |
| 90% | 11.2647% | 0.6315 | -26.7427% |

The highest annualized return in the pilot came from Risk Sector at 90% and above. The 60% policy had a shallower maximum drawdown and a higher Sharpe ratio. The seven strategies share the same historical period. The study used no independent holdout and did not verify actual settlement dates. These results cannot establish a production allocation rule.

## Evidence and reproduction

The original simulation used CRSP data through WRDS. The public files contain portfolio-level outputs. The first notebook stage audited baseline exposure, the second ran the pilot in memory, and the following stage saved and read back the four result tables. All four original Parquet files matched their SHA-256 manifest. The CSV exports preserved every field and row in a round-trip check.

| Table | Contents |
|---|---|
| [Pilot results](14-results.csv) | 56 portfolios with return, risk, costs, capital shares and paired changes |
| [Policy summaries](14-aggregate.csv) | Eight sets of medians |
| [Target audit](14-target-audit.csv) | Intended exposure and stock concentration for 119 strategies |
| [Execution audit](14-execution-audit.csv) | Scheduled and actual exposure for the 595 original portfolios |

From the repository root, run the following commands with Python 3, NumPy, pandas and Matplotlib installed.

```bash
python research/14-allocation.py
python research/14-analysis.py
```

The [allocation code](14-allocation.py) runs five synthetic tests. The [analysis script](14-analysis.py) checks the exposure audit against Study 12, compares all seven controls with Study 13, recalculates each annualized return from ending equity, verifies paired changes and policy medians, and rebuilds the chart. Annualized return uses 252 trading sessions per year. Sharpe uses daily simple returns, sample standard deviation and a zero risk-free rate. Maximum drawdown includes starting capital in the running peak.

The [diagnostic code](source/14/43K_8I_0_diagnostic.py) omits notebook environment inspection. The [pilot function](source/14/43K_8I_1_pilot.py) omits the automatic invocation. Both require the original notebook state, including strategy targets, historical industry classifications, portfolio curves, accounting results and the [execution engine](source/10/43K_8B_execution_engine.py). The publication checks used saved results and synthetic inputs. No historical simulations were rerun.

## Extended exposure diagnostics

Across all 119 strategies and 2,766 sessions, mean intended cash was 55.8455%. Across the 595 original portfolios, mean actual exposure was 37.1454%, cash 46.7031%, and receivables 16.1515%. These are means, not the policy medians above.

![Annual intended exposure](../Charts/64-capital-annual-exposure.svg)

The annual mean intended exposure peaked in 2017 (53.6989%) and reached its lowest level in 2022 (33.3494%). The annual table is transcribed at four-decimal precision from the saved diagnostic output.

![Target exposure distribution](../Charts/65-capital-exposure-distribution.svg)

The original diagnostic counted 329,154 strategy-session observations. The 30–40% and 40–50% buckets contained 166,268 observations together (50.51%). Only 28 observations fell in the final 90–100% bucket. Bucket labels follow the original right-closed pandas cut intervals; the approximately-zero bucket includes values up to 0.000001 in fractional weights.

| Rebalance sessions | Mean scheduled target | Actual scheduled close | Deployable exposure at scheduled close |
|---:|---:|---:|---:|
| 1 | 44.1545% | 36.9257% | 44.0987% |
| 3 | 44.2083% | 38.6853% | 44.1631% |
| 5 | 44.2577% | 37.3524% | 44.2080% |
| 10 | 44.2793% | 36.9351% | 44.2402% |
| 21 | 44.0111% | 35.7828% | 43.9787% |

Each row averages 119 portfolios. Deployable exposure excludes receivables but can include temporarily nontradable holdings.

![Scheduled target attainment by strategy](../Charts/66-capital-target-attainment.svg)

At the 80% request, four strategies reached the target on 83.3333% of scheduled rebalances; Sector Score, Sector Low Volatility and Recovery never reached it. Recovery reached the 70% request on every scheduled rebalance. These are target construction results, not realized invested fractions.

### Recorded validation

The original pilot output reports zero missing signal dates or assets in the historical industry alignment (2,766 by 782), five of five synthetic allocation tests passed, 56 of 56 configurations completed, zero blocked configurations and seven of seven baseline controls passed. It reports preservation of stock and industry caps, original selections and zero-exposure signals. Original volatility targeting was not preserved when allocation increased. No broker orders, leverage or production approval were reported. These are saved-run checks, not a new historical replay.

### Additional evidence

- [Annual exposure](14-annual-exposure.csv) — 11 annual rows, transcribed from the original diagnostic.
- [Exposure distribution](14-exposure-distribution.csv) — 11 buckets, original counts and recomputed percentages.
- [Frequency exposure](14-frequency-exposure.csv) — five means derived from the published execution audit.
- [Target attainment](14-attainment.csv) — seven strategies and seven requested minimums, derived from the published pilot results.

The supplemental SVGs visualize these tables. The original diagnostic source generates the annual and distribution tables from the private runtime; the published aggregate CSVs alone cannot reconstruct those two tables independently.
