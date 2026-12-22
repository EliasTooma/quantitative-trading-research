# 17 · Cash interest and reinvestment

How much of the gap between [Study 16](16-stock-v4-position-limits.md) and SPY could idle cash explain? The strongest six-stock risk-sector portfolio returned 12.9241% annualized with zero interest. Crediting the full three-month Treasury yield lifted it to 13.1757%, still below SPY at 13.4166% and QQQ at 18.4932%. A stricter publication-date test also returned 13.1757% rounded. The best allocation was selected after seeing the results.

![Distribution of annualized return changes for nine cash rules](../Charts/75-study-17-cash.png)

## Three different experiments

1. The [cash overlay](17-overlay.csv) compounded interest separately on 595 historical portfolios across nine policies. All 5,355 evaluations kept trades fixed. [Cash-only controls](17-pure-cash.csv) check compounding on $5,000.
2. The [execution pilot](17-pilot.csv) allowed interest to fund purchases in four portfolios under four cash rules. Both standard and halt-aware engines were also checked with synthetic transactions.
3. The [reinvestment grid](17-results.csv) applied nine policies to 96 Study 16 configurations. Four repeated targets per rule left 828 distinct simulations and 36 reused results. A new full-yield timing test added 92 paths. Each comparison pairs identical scheduled stock targets.

From January 2, 2015 through December 31, 2025 each simulation started with $5,000 and rebalanced every 21 trading sessions. Stock and industry targets were capped at 15% and 30%, with 1 bp fees and 5 bp slippage. Interest on positive prior closing cash accrued for elapsed calendar days on an ACT/365 basis. The engine credited it before settlement and trading. Receivables earned nothing. Distributions and terminal proceeds used a hypothetical 21-session delay. The original rules used zero, fixed rates of 2%, 4% or 5%, half, three quarters or all of the Treasury yield, or that yield less 25 or 50 basis points floored at zero.

All 92 full-yield simulations raised annualized return relative to zero interest. The median gain was 0.61293 percentage points. Median transaction costs rose $19.92 with no change in order counts. Only the hypothetical 4% and 5% fixed rates produced SPY winners, one and four respectively after removing reuses. None beat QQQ.

## A publication-date correction

[The Treasury series](https://fred.stlouisfed.org/series/DGS3MO) is a yield proxy. The original calendar used the latest nonmissing observation at least three calendar days before the accrual start. A check against seven [ALFRED real-time exports](https://alfred.stlouisfed.org/series/downloaddata?seid=DGS3MO) found that all 1,610 distinct values matched their first numeric releases. However, 569 of 2,765 intervals used an observation archived on the start date and 23 used one archived later. Two archive dates were even later than the interval end. Archive dates do not establish intraday availability.

[Interval audit](17-rate-timing.csv) records dates and the change in basis points. PRIOR_VINTAGE_FULL kept the minimum age and required availability strictly before the start, using the most recent eligible observation and its then-valid vintage. This changed 410 rates. Across 92 paired portfolios the median annualized gain over zero cash was 0.61305 percentage points. The largest absolute change versus original full yield was below 0.02 basis points per year. Other Treasury scenarios retain their original timing.

## Interpretation and replication

Annualization uses 252 sessions. Sharpe divides mean daily excess return by its sample standard deviation and scales by the square root of 252. The standard Treasury Sharpe and Sortino columns retain the original daily reference. Only the additional prior-vintage Sharpe uses the stricter reference. Drawdown is measured from the running peak including starting capital.

The reconstruction passed all 864 original summary comparisons and checks on 2,544,720 daily records across 920 paths. All 92 zero-interest paths agreed with Study 16, and five full-yield paths agreed with later saved daily controls. The original grid did not retain daily histories, so identical historical fills cannot be established. No independent holdout has been tested.

Actual broker rates and payment dates remain unverified. For example, [Alpaca’s optional sweep](https://alpaca.markets/support/fdic-sweep-program-faq) credits monthly on eligible swept balances. In a separate fixed-trade approximation on the 92 zero-rate paths, monthly compounding reduced cumulative interest by a median $1.07. Excluding positive net sales for an estimated three, two and one trading sessions across the [2017](https://www.sec.gov/newsroom/press-releases/2017-68-0) and [2024](https://www.sec.gov/resources-for-investors/investor-alerts-bulletins/new-t1-settlement-cycle-what-investors-need-know-investor-bulletin) settlement transitions reduced it by another $9.47. This approximation used the stricter full yield and held purchases fixed. It does not establish actual account earnings.

Run [17-analysis.py](17-analysis.py) with pandas, NumPy and Matplotlib to check the public summaries and rebuild the chart. The original notebook cells for [overlay](17-cell-173-overlay.py), [preflight](17-cell-174-preflight.py), [engine](17-cell-175-engine.py) and [grid](17-cell-176-grid.py) require prior notebook state and licensed inputs. Storage paths are relative and the allocation checksum targets the published Study 16 function. The additional timing comparison is a later audit.

---

Wharton Research Data Services (WRDS) was used in preparing Quantitative Trading Research (17 stock v4 cash). This service and the data available thereon constitute valuable intellectual property and trade secrets of WRDS and/or its third-party suppliers.
