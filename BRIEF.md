# Research brief · What does a benchmark measure?

**Elias Tooma** · US equities · January 2, 2015 to December 31, 2025 · 2,766 trading sessions

The same portfolio can lose to a fully invested index and beat a fund that follows its cash allocation. I tested how much the benchmark choice changes the conclusion, then examined the risk behind the difference.

## The experiment

I tested two stock selection rules, six position limits and eight exposure rules. Four configurations repeated identical targets, leaving 92 distinct paths. I then varied how idle cash earned interest. I selected five portfolios after reviewing historical outcomes for detailed daily comparisons.

Each simulated account began with $5,000. Rebalancing occurred every 21 sessions. A stock could receive up to 15% and an industry up to 30% at allocation. The model charged 1 basis point in fees and 5 in slippage. The matched fund traded without costs. Unsettled receivables earned nothing.

## How the comparison changes

For the six-position mean-reversion rule with a 90% requested minimum, annualized growth was 12.49%. The comparator determines the question.

| Comparison | Comparator CAGR | Portfolio gap | Interpretation |
|---|---:|---:|---|
| Fully invested SPY | 13.42% | −0.92 pp | Opportunity cost of the whole strategy |
| SPY at average exposure | 9.75% | +2.74 pp | Retrospective comparison using full-sample weights |
| SPY at daily exposure | 10.10% | +2.40 pp | Comparison using the prior signal initially, then prior closing weights |

Calculations use unrounded values. The daily comparison reduced the apparent lead by 0.34 points. It also exposed a risk tradeoff. The portfolio's worst decline was 21.85% versus 19.46% for matched SPY. Its Treasury-adjusted Sharpe was 0.656 versus 0.721.

![Calendar-year return gaps against both daily benchmarks](Charts/77-study-19-annual.png)

## What could overturn the result?

- **Cash timing.** A stricter archived-rate availability rule changed 410 accrual rates. Across 92 full-yield portfolios the largest change in annualized growth was below 0.02 basis points. Real broker terms and settlement timing remain unverified.
- **Sampling variation.** The 95% block bootstrap interval for the 2.40-point gap included zero. The result survived omitting any one year, but six of 55 two-year omissions erased the lead.
- **Risk exposure.** [Factor attribution](research/factor-attribution.md) found positive six-factor intercepts for all five portfolios. Each confidence interval included zero.
- **Selection.** Correcting ten comparisons cannot address every strategy tried earlier. A [prospective test](FORWARD.md) is needed before drawing conclusions about new data.

**Research decision** · Keep the strategies in simulation. Preserve daily evidence and track the predeclared comparison before changing the rules.

[Study 16](research/16-stock-v4-position-limits.md) · [Study 17](research/17-stock-v4-cash.md) · [Study 18](research/18-average-exposure.md) · [Study 19](research/19-daily-exposure.md) · [Study 20](research/20-statistical-robustness.md) · [Sources and WRDS acknowledgment](DATA.md) · [Home](README.md)

---

Wharton Research Data Services (WRDS) was used in preparing Quantitative Trading Research (BRIEF). This service and the data available thereon constitute valuable intellectual property and trade secrets of WRDS and/or its third-party suppliers.
