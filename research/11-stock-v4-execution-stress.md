# Stock V4 — Execution and transaction cost stress testing

## Scope

This report documents original notebook Cell 43B, an earlier 45-candidate stress experiment, not the later 119-strategy historical grid. Results are historical simulations, not live performance.

## Method

The baseline executes at the next session open, rebalances every 10 sessions and assumes approximately 0.12% round-trip costs. Sixteen unique scenarios vary cost multipliers (1, 2, 3, 5, 10), additional delays (0–3 sessions), rebalance frequency (5, 10, 15, 20 sessions) and combined adverse conditions. Four period evaluations per candidate and scenario produce 2,880 execution scenarios, with three cash-policy evaluations per scenario. 2,700 new backtests and 180 reused baseline curves are distinct from the 180 wrapper reconciliation backtests.

## Results

Recent diagnostic 2025–2026, TREASURY_NET25 cash policy, means across 45 candidates:

| Scenario | Annual return % | Sharpe | Qualified |
|---|---:|---:|---:|
| Baseline | 17.2675 | 1.4132 | 34 |
| 2x cost | 16.5710 | 1.3617 | 29 |
| 5x cost | 14.5150 | 1.2069 | 16 |
| 10x cost | 11.1975 | 0.9489 | 0 |
| One additional session delay | 11.1953 | 0.9564 | 0 |
| Combined severe | 9.0886 | 0.7779 | 0 |

The one-session delay reduced mean annual return by 6.0722 percentage points, similar to the 10x cost stress (6.0700 points). Under the zero-interest cash policy, 45/45 candidates remained profitable across all tested periods at 5x costs, 44/45 at 10x costs, and 39/45 under combined severe stress. Profitability does not imply qualification or future profitability.

## Validation

Saved output reports 180 exact baseline wrapper reconciliations (maximum difference zero), 540 baseline metric reconciliations, 543,060 delay allocation checks, 540 delay prefix checks, and 2,156,400 daily curve integrity checks. Original execution engine preserved, no leverage, no broker orders. These are original notebook-reported checks, not a fresh independent replay.

## Aggregate results and figures

[All 16 scenario summaries](11-execution-stress-results.csv)

![Annual return](../Charts/52-stock-v4-execution-stress.svg)

![Sharpe](../Charts/53-stock-v4-execution-stress.svg)

![Drawdown](../Charts/54-stock-v4-execution-stress.svg)

![Trading costs](../Charts/55-stock-v4-execution-stress.svg)

![Qualified strategies](../Charts/56-stock-v4-execution-stress.svg)

## Source and reproducibility

[Original Cell 43B](source/11/43B_execution_stress.py) is an exact source export. It depends on earlier notebook cells (including backtest38, execute38, TARGETS43, REFERENCE_CURVES43 and OUT43). It is not a standalone runnable backtest. The aggregate CSV is transcribed from the saved rounded scenario table; it does not contain individual security data or daily curves. No licensed data, credentials or private output paths are published. Full independent replay, real-world fills and out-of-sample performance are not established.

## Additional saved evidence

- [Original saved robustness tables](11-saved-robustness-tables.txt): cost survival across all three cash policies, delay and frequency sensitivity, displayed robustness leaders, and all 45 preliminary qualification rows.
- [Machine-readable qualification results](11-preliminary-qualification.csv): 34 of 45 preliminary passes, verified against saved Cell 43B output.
- [Scenario parameters](11-stress-parameters.csv), [execution functions](source/11/38_execution_functions.py), [aggregate analysis notebook](../notebooks/11-execution-stress.ipynb), and [chart reproduction script](11-execution-charts.py).

Saved Cell 43B summary reports 8,573 profitable evaluations and 1,187 qualified evaluations out of 8,640. These are historical simulation evaluations, not independent trades or live performance. The saved notebook prints selected robustness leaders rather than the complete 8,640-row results. The full per-period and per-policy results were subsequently recovered from the original saved CSV and are linked below; reproducing the underlying historical trades still requires the upstream research environment and an authorized replay. No independent historical replay has been performed for this publication.

## Recovered full evaluation artifact

The original saved results CSV was recovered and independently inspected: 8,640 rows, 39 columns, no missing values, no duplicate strategy/scenario/period/cash-policy keys, and finite numeric values. Counts independently reconcile to 8,573 profitable and 1,187 research-target passes. [Period and cash-policy counts](11-period-policy-summary.csv) cover all 12 period/policy combinations. The [full source CSV](11-full-stress-results.csv) is now published; historical replay remains unverified.

## Independent full CSV verification — December 15, 2026

The original 4,886,484-byte CSV was recovered again and parsed independently. SHA-256: `a94ed02ba2613acb654306124886939e84637559f0d2ac1e6521e8336ef5964a`. All 8,640 rows and 39 columns were present, with no missing values, duplicate evaluation keys or nonfinite numeric values. Each of 192 scenario/period/cash-policy combinations contained 45 strategies. The profitability and qualification counts matched the reported 8,573 and 1,187. All five text columns contained research labels; no path or credential-like strings were found by the text screening. The original Parquet file was also recovered but not compared because the available runtime lacked a Parquet reader.

The [full-results verification script](11-verify-full-results.py) checks these structural and count invariants when supplied the original CSV: `python research/11-verify-full-results.py research/11-full-stress-results.csv` (requires pandas and NumPy). The [original CSV](11-full-stress-results.csv) is published unchanged. Its Git blob SHA `43e75fa6870eb696e4e6112e0f4ec65a3f25e456` and byte length match the recovered local original exactly. These checks do not independently replay historical trades.
