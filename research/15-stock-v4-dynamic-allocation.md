# 15 · Dynamic capital allocation by market regime

Increasing exposure only in favorable regimes raised historical returns for seven of nine standalone strategies under every non-original policy. However, the original mean-reversion strategy retained the highest Sharpe ratio, and none of the 67 simulated target configurations beat either benchmark in annualized return.

## Experiment design

Cell 43K.8I.3 tested nine standalone strategies and ten allocation policies on the Stock V4 historical research framework (2015–2025, 2,766 sessions). Each portfolio started at $5,000 and rebalanced every 21 sessions. The industry cap was 30%; fees and slippage were 1 and 5 basis points per side respectively. Both distribution and terminal settlement used hypothetical 21-session delays. No new security selection or leverage was permitted. Original defensive targets and security selections were preserved; original volatility targets were overridden. Original target objects and engine were not modified.

The [policy table](15-policies.csv) records the requested bull and recovery minimums. Blank means retain the original regime allocation. BULL_60 through BULL_100 change only the bull request; DYNAMIC_A through DYNAMIC_D request bull/recovery pairs of 70/50, 80/60, 90/70 and 100/80 percent. When a scheduled target falls below the requested minimum, the algorithm increases existing positive weights proportionally, subject to stock and industry caps. It leaves empty portfolios unchanged. These limits can keep the target below the request. Actual exposure measures invested value divided by equity each session.

The study annualizes compounded returns over 2,766 sessions using 252 trading sessions per year. Sharpe uses the daily mean return divided by its sample standard deviation, multiplied by the square root of 252, with a zero risk-free rate.

## Timing and capacity

Of 132 scheduled rebalances, 110 were bull, 18 defensive and four recovery. Cell 43K.8I.2 prepared the inputs and reported zero industry-cap violations and zero sessions with missing industry data. Cell 43K.8I.3 checked that preparation summary and reported that signals preceded execution. It assigned bull first, then recovery, then defensive, and confirmed that the reconstructed regimes matched the saved labels.

The position audit covers all 2,766 sessions for each of 119 strategies. It counts target weights above `1e-10` on each signal date, including dates between rebalances. The regime target percentages in the results table use only scheduled rebalances.

| Regime | Sessions per strategy | Scheduled rebalances | Mean target positions | Maximum target positions |
|---|---:|---:|---:|---:|
| Bull | 2,275 | 110 | 5.9703 | 8 |
| Defensive | 387 | 18 | 4.1938 | 6 |
| Recovery | 104 | 4 | 5.3070 | 6 |

Only four recovery rebalances provide little evidence about recovery-specific policies.

## Policy results

![Median annualized return](../Charts/67-dynamic-allocation.svg)
![Median Sharpe](../Charts/68-dynamic-allocation.svg)
![Median maximum drawdown](../Charts/69-dynamic-allocation.svg)
![Median actual exposure](../Charts/70-dynamic-allocation.svg)

| Policy | Median annual return | Median Sharpe | Median drawdown | Median exposure | Improved Sharpe |
|---|---:|---:|---:|---:|---:|
| Original | 4.2326% | 0.3746 | −22.6836% | 47.8958% | 0 |
| Bull 60 | 4.9210% | 0.3751 | −30.2619% | 57.3670% | 2 |
| Bull 70 | 5.3024% | 0.3705 | −31.4079% | 63.5593% | 4 |
| Bull 80 | 5.3602% | 0.3588 | −31.4079% | 69.5876% | 2 |
| Bull 90 | 5.4632% | 0.3513 | −31.4079% | 69.5876% | 2 |
| Bull 100 | 5.4632% | 0.3513 | −31.4079% | 69.5876% | 2 |
| Dynamic A | 5.2555% | 0.3679 | −31.4079% | 64.0637% | 3 |
| Dynamic B | 5.2192% | 0.3518 | −31.4079% | 70.2727% | 2 |
| Dynamic C | 5.2127% | 0.3395 | −31.4079% | 70.5243% | 2 |
| Dynamic D | 5.2127% | 0.3395 | −31.4079% | 70.6754% | 2 |

All nine strategies are included in each policy median, including reused results. The return improvement count is seven for every non-original policy. Median differences are not paired effects.

## Strategy-level findings

Risk sector BULL_90 and BULL_100 both displayed 10.9964% annualized return, 0.6261 Sharpe and −25.1622% maximum drawdown, compared with original 6.4083%, 0.6144 and −15.2547%. BULL_60 had the highest risk-sector Sharpe (0.6364) and 8.1790% return. Original mean reversion had the highest overall Sharpe (0.6842), 9.3780% annualized return and −18.9545% drawdown. All nine alternative policies reused its original target result; the same occurred for pullback. Reuse is based on original logged target identity, not equality of rounded metrics. Some separately simulated configurations display identical metrics.

SPY and QQQ annualized returns were 13.416631% and 18.493213% respectively. Neither benchmark was exceeded. The cell recovered each benchmark from the median of portfolio annual return minus annual excess return across the 595 rows of the 43K.8G grid. The benchmarks are frictionless and do not match portfolio risk.

## Daily equity and drawdowns · December 16, 2026

BULL_90 increased annualized returns for seven of the nine strategies. Six of those seven also had deeper maximum drawdowns. The recovery strategy was the exception. Its maximum drawdown narrowed from 30.83% to 30.55%. Mean reversion and pullback reused their original targets.

The charts compare each strategy with its own original policy. BULL_90 is shown because it tied BULL_100 for the highest displayed median annualized return while keeping the original recovery allocation. This comparison was selected after reviewing the results.

![Daily portfolio values from 2015 through 2025 for all nine strategies under the original and BULL_90 policies](../Charts/71-study-15-equity.png)

Risk sector ended at $15,714 under BULL_90 versus $9,887 under the original policy. Both series reached the peak preceding their deepest decline on September 27, 2018. BULL_90 lost more from that peak, yet regained it 28 trading sessions sooner.

![Daily drawdowns for nine strategies. Sector growth, balanced, low volatility and score show pronounced declines under BULL_90 in 2024.](../Charts/72-study-15-drawdown.png)

### How long did recovery take?

| Strategy | Policy | Maximum drawdown | Trough | Regained prior peak | Sessions from peak to recovery |
|---|---|---:|---|---|---:|
| Risk sector | Original | −15.25% | 2018-12-24 | 2020-11-24 | 544 |
| Risk sector | BULL_90 | −25.16% | 2020-03-16 | 2020-10-15 | 516 |
| Sector growth | Original | −28.39% | 2024-08-05 | 2025-07-18 | 1,091 |
| Sector growth | BULL_90 | −44.09% | 2024-08-05 | 2025-12-09 | 1,191 |
| Sector low volatility | BULL_90 | −39.10% | 2024-08-05 | Still below peak | — |
| Sector score | BULL_90 | −35.39% | 2024-08-05 | Still below peak | — |

Across all ten policies, the deepest loss was 45.39% for sector growth under DYNAMIC_C and DYNAMIC_D. Those two paths were effectively identical. They fell from a March 15, 2021 peak to an August 5, 2024 trough and regained the peak on December 10, 2025.

All nine original strategies recovered from their deepest drawdown by December 31, 2025. Under every alternative policy, sector low volatility and sector score remained below the peak preceding their largest loss. These 18 configurations share strategies and dates, so they do not represent 18 independent events.

The [drawdown table for all 90 configurations](15-drawdown-episodes.csv) reports the deepest episode for each policy. Drawdown equals closing equity divided by the highest equity reached so far, minus one. The starting $5,000 counts as the first peak. The episode starts on the last date at that peak before the first deepest trough. Recovery is the first subsequent close at or above the peak. Session counts exclude the starting date. An open episode has no observed recovery date or completed recovery duration.

### Reconstruction checks

The original pilot saved summaries. The December 16 reconstruction produced 67 simulated paths across 2,766 sessions, totaling 185,322 daily records. The other 23 configurations reused target results. All 90 summaries matched the archived results. Recomputing 13 metrics per simulated path yielded 871 matches within an absolute tolerance of 1e-8.

Seven original-policy paths matched the Study 14 comparison files exactly across 23 daily fields. Four comparison files were Study 14 reconstructions and three were later zero-interest controls.

Nine disjoint pairs of simulated paths differed by less than one cent on every session. Grouping those pairs leaves **58 distinguishable equity paths** at this threshold. This comparison measures daily balances. The original count of 67 simulations uses scheduled target weights. Policy medians retain all nine strategies.

The [daily analysis script](15-daily-analysis.py) checks the reconstruction archive and generates both charts and the episode table. It requires the private archive. The original daily histories were unavailable for direct comparison, so summary agreement cannot establish identical historical paths or fills. The reconstruction used the same historical sample and hypothetical settlement assumptions.

## Validation and limitations

The original run reported 90 completed configurations, 67 actual simulations, 23 identical-target reuses, zero blockers and nine original controls passed. The four saved Parquet tables (90 results, 10 aggregate, 67 unique results, 357 position-count rows) reportedly passed exact readback. Original research integrity passed. No production approval, broker orders, independent holdout, verified settlement timing or automatic research pointer advancement was reported. The original pilot did not save individual equity curves. The related strategies and policies share the same historical sample; no independent significance claim is made.

## Evidence and reproduction

A December 16, 2026 audit matched the four full-precision CSVs to the original Parquet values and reproduced all ten policy summaries. All nine original controls matched the 21-session COMBINED_21 results from Study 13 across 11 metrics each. That initial audit checked saved summaries only. The policy charts use full-precision medians and round labels once.

The initial public tables are rounded transcriptions of the December 14, 2026 Cell 43K.8I.3 output. Full-precision CSV exports and the recovered source are now also available below.

- [All 90 logged configurations](15-results.csv) — displayed return, Sharpe, drawdown, exposure and simulation/reuse status.
- [Ten policy aggregates](15-aggregate.csv) — original four-decimal medians and counts.
- [Risk sector and mean reversion details](15-detailed.csv) — 20 rows.
- [Top 15 by return](15-top-return.csv), [top 15 by Sharpe](15-top-sharpe.csv), [best Sharpe per strategy](15-best-sharpe.csv) — original displayed rankings.
- [Regime diagnostics](15-regimes.csv), [policy definitions](15-policies.csv), [sanitized final validation summary](15-validation.json).
- [Shared execution engine](source/10/43K_8B_execution_engine.py) and [prior allocation pilot](source/14/43K_8I_1_pilot.py) provide upstream context, not the exact Cell 43K.8I.3 implementation.

The four original Parquet artifacts were recovered on December 15, 2026 and converted to CSV in Colab. The original manifest is retained for provenance; it refers to the original files, not the converted CSVs. The later daily reconstruction is documented above.

Run [15-analysis.py](15-analysis.py) with `python research/15-analysis.py` to check the rounded public tables, regime counts and full-precision medians; add `--output dynamic_charts` with Matplotlib installed to regenerate four charts (styling differs). This is newly authored aggregate analysis, not the original trading logic.

The recovered specification confirms stock caps of 12% for SINGLE_SECTOR_SCORE and SINGLE_SECTOR_LOW_VOL, and 15% for the other seven strategies, with STRICT missing-terminal handling. The public receipt and original source have been sanitized to remove private runtime paths.

## Recovered original artifacts

- [15-original-source.py](15-original-source.py)
- [15-full-aggregate.csv](15-full-aggregate.csv)
- [15-full-results.csv](15-full-results.csv)
- [15-unique-results.csv](15-unique-results.csv)
- [15-experiment-receipt.json](15-experiment-receipt.json)
- [15-original-manifest.json](15-original-manifest.json)
- [15-position-count-audit.csv](15-position-count-audit.csv)
- [15-publication-manifest.json](15-publication-manifest.json)
- [15-specification.json](15-specification.json)

The original source requires notebook state, including the 43K.8I.2 preparation summary, signal dates, target weights, industry classifications, execution inputs and prior results. The public files support summary verification. Repeating the historical simulations requires those additional inputs. The original Parquet binaries are not published here; the CSV exports contain the 524 recovered rows. The publication manifest records the supplied content checksums under the renamed filenames.

---

Wharton Research Data Services (WRDS) was used in preparing Quantitative Trading Research (15 stock v4 dynamic allocation). This service and the data available thereon constitute valuable intellectual property and trade secrets of WRDS and/or its third-party suppliers.
