# 18 · What happens when SPY and QQQ hold the same average stock weight?

[Study 17](17-stock-v4-cash.md) compared portfolios with fully invested funds. Here each fund holds the same **average stock, cash and receivable weights** as the portfolio it is compared with. Under the full Treasury yield assumption, 51 of 92 portfolios earned more than their SPY comparison. None beat the matched SPY Sharpe ratio or the matched QQQ return.

![Annualized return gaps at different stock weights for both benchmarks](../Charts/76-study-18-exposure.png)

| Full Treasury scenario | SPY | QQQ |
|---|---:|---:|
| Portfolios ahead on annualized return | 51 | 0 |
| Median return gap, percentage points | +0.457 | −3.268 |
| Mean return gap, percentage points | −0.780 | −4.427 |
| Higher Treasury-adjusted Sharpe | 0 | 0 |
| Smaller maximum drawdown | 74 | 83 |
| Ahead on all three measures | 0 | 0 |

The positive SPY median hides large shortfalls. The worst portfolio trailed by 5.19 annualized percentage points and the strongest led by 2.81. Under the [stricter vintage rule](18-prior-vintage.csv) the return and Sharpe winner counts stayed the same.

## Construction and checks

The 92 distinct allocations each use six cash rules, zero and five Treasury variants. Comparing 552 portfolios with two funds gives [1,104 observations](18-results.csv). The fixed 2%, 4% and 5% scenarios are outside this study. Each day the comparison earns the average invested weight times the fund return plus the average cash weight times the matching cash factor. Receivables earn zero. The weights reset daily without fees or slippage. Strategy results include costs.

The initial benchmark search stopped without a match. The reconciliation traced the difference to January 2, 2015. Entry at the open captures the first open-to-close return. Using the previous close instead would include an overnight return before entry. Through December 31, 2025, annualized returns were 13.4166% for SPY and 18.4932% for QQQ. Each series starts at $5,000. Returns annualize over 2,766 sessions using 252 per year. Sharpe divides the mean return above the daily Treasury reference by its sample standard deviation and scales by the square root of 252. Drawdown includes starting capital in the running peak.

For the follow-up audit, fund returns were recovered from later saved daily comparisons by removing the weighted cash contribution and dividing by positive equity weights. The five paths per fund agreed wherever invested. The fund series matched the original opening return, annual return, ending capital, drawdown and Sharpe controls. All 1,104 pairs then matched the original performance tables. This cross-check uses related saved records and cannot validate the underlying market data independently.

The weights use the full sample. An investor could not know them in advance. These comparisons describe historical exposure and cannot establish tradable alpha. The original Treasury series retains the timing limitations in Study 17. The separate sensitivity uses the prior-vintage return for cash and the Sharpe reference.

## Reproduction

Run [18-analysis.py](18-analysis.py) with NumPy, pandas and Matplotlib to verify [all 12 groups](18-summary.csv) and regenerate the chart. The [benchmark cell](18-benchmark-cell.py) and [reconciliation cell](18-reconciliation-cell.py) preserve the notebook logic with relative storage paths. They require upstream Stock V4 state, licensed inputs and the original benchmark series.

---

Wharton Research Data Services (WRDS) was used in preparing Quantitative Trading Research (18 average exposure). This service and the data available thereon constitute valuable intellectual property and trade secrets of WRDS and/or its third-party suppliers.
