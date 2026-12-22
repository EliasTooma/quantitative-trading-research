# 16 · Stock V4 position limits and capital allocation

**Does investing more of the available cash improve returns enough to justify the larger losses?** From January 2, 2015 through December 31, 2025, the dynamic allocation rule increased annualized return and deepened the worst drawdown in all 12 comparisons with the same strategy and position limit. The median return gain was 2.37 percentage points. The median increase in drawdown depth was 6.62 points. Only one comparison improved the Sharpe ratio.

Across all 84 alternatives to original exposure, 78 raised annualized return and all 78 experienced deeper drawdowns. Sharpe improved in 38 and fell in 40. Six mean-reversion portfolios with a 60% minimum stayed within one cent of their respective baselines every day. Counts include four reused results and describe correlated historical comparisons.

![Annualized return, Sharpe and drawdown for every strategy, holding limit and exposure rule](../Charts/73-study-16-grid.png)

## How the portfolios were built

[Study 15](15-stock-v4-dynamic-allocation.md) kept the selected stocks fixed. Cell 43K.8I.5 retained the original selections and added eligible stocks in descending signal order up to 6, 8, 10, 12, 15 or 20 holdings. Each of two strategies used eight exposure rules at each limit. The baseline retained the original exposure request while using the same expanded selection process.

- On active signals, fixed rules requested at least 60%, 70%, 80%, 90%, 95% or 100% exposure. The dynamic rule requested at least 90% in bull markets and 70% in recovery and preserved defensive exposure. Zero signals stayed at zero. These floors could override volatility targeting.
- The allocator split available weight equally and redistributed the remainder subject to 15% per stock, 30% per industry and no leverage. A request could exceed capacity. Six holdings could absorb at most 90%, so both strategies reused their 90% results for the two higher requests.
- Each portfolio started with $5,000, rebalanced every 21 trading sessions and earned zero cash interest. Fees were 1 basis point and slippage 5 basis points. Distribution and terminal proceeds used hypothetical 21-session settlement. Missing terminal returns triggered strict checks.
- Annualized return compounds the ending wealth ratio over 2,766 sessions using 252 sessions per year. Sharpe uses mean daily return divided by its sample standard deviation, scaled by the square root of 252, with a zero reference rate.

## Two examples selected after reviewing the grid

| Strategy | Holdings limit | Exposure rule | Annualized return | Sharpe | Maximum drawdown | Ending equity |
|---|---:|---|---:|---:|---:|---:|
| Risk sector | 6 | Original | 6.4470% | 0.6299 | −15.7430% | $9,926.36 |
| Risk sector | 6 | 90% floor | 12.9241% | 0.6630 | −33.6785% | $18,983.10 |
| Mean reversion | 15 | Original | 8.2259% | 0.7529 | −18.0453% | $11,906.84 |
| Mean reversion | 15 | 90% floor | 11.3375% | 0.7573 | −21.9534% | $16,252.32 |

Six-stock risk sector had the highest annualized return. It trailed both SPY (13.4166%) and QQQ (18.4932%). Mean reversion with a 15-stock limit had the highest Sharpe. Its 90% request was met on 72.58% of active rebalance dates.

![Reconstructed equity and drawdown histories comparing original exposure and a 90% floor](../Charts/74-study-16-daily.png)

The deepest loss was 38.7756% for risk sector with eight holdings and a 100% request. Equity peaked January 26, 2018, bottomed March 20, 2020 and recovered November 16, 2020. The longest recovery from a maximum drawdown took 1,193 sessions for dynamic risk sector with a 20-stock limit. Each simulation recovered its deepest decline by the end of 2025, although all ended below a subsequent high.

Drawdown compares closing equity with the running peak including initial capital. Recovery runs from the last matching peak before the first deepest trough through the first close back at or above that peak, excluding the peak day.

## Verification and limits

The original experiment retained summary tables. A later reconstruction covered 92 simulations and 254,472 daily observations. All 1,104 recalculated metrics matched within 0.00000001 absolute tolerance. The 12 baseline controls agreed with Study 10. All 96 scheduled-target hashes agreed with later zero-interest records. The 16 halt-aware simulations carried one stale position on June 9, 2015 and reflected the June 10 reopening.

The original daily histories and individual fills were unavailable for direct comparison. Matching summaries cannot establish identical daily execution. The study is retrospective, with no independent out-of-sample test or live trading.

## Data and code

- [Full grid](16-results.csv) and [reconstructed drawdown dates](16-drawdowns.csv)
- [Experiment specification](16-specification.json) and [original receipt with local path removed](16-receipt.json)
- [Original notebook cell with a relative output directory](16-original-source.py) requires the upstream Stock V4 notebook state and licensed inputs.
- [Public analysis script](16-analysis.py) checks the tables and regenerates the grid chart. From the repository root, run `python research/16-analysis.py` with NumPy, pandas and Matplotlib installed and assertions enabled. The daily chart uses private reconstructed series and cannot be regenerated from summary tables alone.

---

Wharton Research Data Services (WRDS) was used in preparing Quantitative Trading Research (16 stock v4 position limits). This service and the data available thereon constitute valuable intellectual property and trade secrets of WRDS and/or its third-party suppliers.
