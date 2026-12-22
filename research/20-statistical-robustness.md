# 20 · How reliable were the historical return differences?

**None of the ten selected comparisons reached statistical significance at 5%.** The five positive return gaps against daily exposure-matched SPY in [Study 19](19-daily-exposure.md) came with substantial uncertainty. All ten primary bootstrap intervals included zero. These data remain compatible with both underperformance and outperformance.

![Observed differences and 95% paired circular bootstrap intervals for five portfolios against SPY and QQQ](../Charts/78-study-20-intervals.png)

## A portfolio that illustrates the uncertainty

Mean reversion with six holdings and a 90% exposure floor beat matched SPY by 2.400 annualized percentage points from January 2015 through December 2025. Its 95% bootstrap interval stretched from −4.682 to +10.195 points. It stayed ahead after removing any one calendar year, yet only 49 of 55 two-year omissions preserved the lead. The portfolio won 46.36% of overlapping one-year windows and 81.22% of five-year windows. Several windows cover much of the same history.

## Two questions, two estimates

1. **Was average daily active return different from zero?** Subtract each daily matched return from its strategy return and fit an intercept. Use heteroskedasticity and autocorrelation consistent (HAC) standard errors with Bartlett weights and a small-sample correction. The primary lag was 21 sessions. Two-sided normal-reference p-values ranged from 0.252 to 0.808. Holm adjustment across the ten primary comparisons gave 1.000 for each. The alternative 5- and 63-session lags also produced no rejection.
2. **How variable was the compounded annual return gap?** Resample paired strategy and benchmark returns in circular blocks, preserving their alignment. Each of 10,000 draws per comparison and block length has 2,766 sessions. Compound each leg separately, annualize at 252 sessions and subtract. The 2.5th and 97.5th percentiles form the interval. All 30 intervals across 5-, 21- and 63-session blocks included zero. The generator uses seed 431203 plus block length. A positive resample share cannot be read as the probability of future success.

The first test concerns arithmetic daily differences. The second concerns compounded annualized performance. The [stricter Treasury timing comparison](20-prior-vintage.csv) repeated both tests using the prior-vintage histories for each strategy and benchmark, preserving the conclusion.

## Sensitivity and scope

The analysis also evaluated 30 rolling comparisons using 252, 756 and 1,260 sessions, 110 single-year exclusions, 550 two-year exclusions and 50 subperiod comparisons. Exclusions remove dates from existing return series. Portfolio decisions were never refitted on the shortened samples. Subperiods overlap.

Selection came after inspecting the same historical sample. The Holm adjustment covers only the ten primary tests. It cannot account for the wider strategy search. Matched benchmarks rebalance without costs. These results do not establish factor-adjusted alpha or performance on an untouched sample.

## Tables and reproduction

- [Primary tests](20-statistical_summary.csv), [HAC estimates](20-hac_tests.csv) and [bootstrap intervals](20-bootstrap_tests.csv)
- [Rolling windows](20-rolling_tests.csv), [single-year exclusions](20-leave_one_year_out.csv), [two-year exclusions](20-leave_two_years_out.csv) and [subperiods](20-subperiod_tests.csv)

Run [20-analysis.py](20-analysis.py) with pandas, NumPy and Matplotlib to verify the published tables and rebuild the chart. The [test implementation](20-tests.py) adapts cell 43K.8K.3 to take a private paired daily Parquet file and a new output directory as arguments. It also needs PyArrow, statsmodels and [19-results.csv](19-results.csv) alongside the script. The original seven saved tables matched the recomputation. Independent calculations also checked the HAC standard errors and p-values.

---

Wharton Research Data Services (WRDS) was used in preparing Quantitative Trading Research (20 statistical robustness). This service and the data available thereon constitute valuable intellectual property and trade secrets of WRDS and/or its third-party suppliers.
