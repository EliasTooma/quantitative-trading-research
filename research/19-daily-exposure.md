# 19 · Matching stock exposure day by day

All five selected portfolios earned more than SPY when the benchmark followed their daily stock and cash weights. **All five also had lower Sharpe ratios and deeper drawdowns than their SPY comparisons.** Each trailed its QQQ comparison on return and Sharpe while losing less at its worst point.

[Study 18](18-average-exposure.md) used full-sample average weights. This study uses the initial allocation target from the prior signal, then the previous closing weights in stocks, available cash and receivables. This removes the need to know average exposure in advance. From January 2, 2015 through December 31, 2025, the matched fund earned its weighted return plus the cash weight times the daily Treasury factor. Receivables earned zero. Rebalancing the comparison was frictionless, while the portfolios paid modeled costs.

## Where the SPY gap came from

The table shows differences in annualized percentage points. Adding the change from the static to daily benchmark to the portfolio’s advantage over the daily benchmark gives its advantage over the static benchmark, subject to rounding.

| Strategy | Limit | Floor | Daily minus static benchmark | Portfolio minus daily benchmark | Winning years vs daily |
|---|---:|---:|---:|---:|---:|
| Mean reversion | 6 | 70% | +0.468 | +2.196 | 6 of 11 |
| Mean reversion | 6 | 80% | +0.437 | +2.377 | 6 of 11 |
| Mean reversion | 6 | 90% | +0.343 | +2.400 | 6 of 11 |
| Mean reversion | 15 | 100% | +1.211 | +0.266 | 7 of 11 |
| Risk sector | 6 | 90% | −0.308 | +1.243 | 4 of 11 |

For mean reversion with 15 holdings, switching from a static to a daily match accounted for 1.211 points of the 1.476-point lead over static SPY. The six-stock 90% mean-reversion portfolio retained a much larger lead after daily matching. The remaining difference can reflect security selection, industry exposures, costs and execution. This arithmetic cannot isolate skill.

![Annual portfolio return less the daily matched SPY and QQQ return for each configuration](../Charts/77-study-19-annual.png)

## Limits and verification

The five portfolios were chosen after examining historical results. They are a subset of the same 92 allocations, with no independent holdout. The original run used full Treasury interest. A [prior-vintage comparison](19-prior-vintage.csv) using the stricter rule from [Study 17](17-stock-v4-cash.md) preserved all ten return, Sharpe and drawdown rankings.

The audit matched five portfolio histories to the Study 17 replay, checked lagged weights and reconciled 27,660 matched daily records with 110 annual comparisons. Index fund returns were recovered from the saved comparisons and checked against the benchmark controls described in Study 18. The results share inputs with that study. Each annual comparison compounds daily returns within the calendar year. Annualized tracking error is the sample standard deviation of daily return differences times the square root of 252. The information ratio scales their mean by that same annualization convention.

[Full comparisons](19-results.csv) · [Annual results](19-annual.csv) · [Consistency by portfolio](19-consistency.csv)

Run [19-analysis.py](19-analysis.py) with NumPy, pandas and Matplotlib to reconcile annual returns to ending capital, verify rankings and rebuild the figure. The [notebook cell](19-dynamic-cell.py) requires the original research environment, prior cells and licensed inputs. Storage paths are relative and the allocation checksum references the public Study 16 function.

---

Wharton Research Data Services (WRDS) was used in preparing Quantitative Trading Research (19 daily exposure). This service and the data available thereon constitute valuable intellectual property and trade secrets of WRDS and/or its third-party suppliers.
