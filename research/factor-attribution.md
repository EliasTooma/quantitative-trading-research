# What did the portfolios earn after adjusting for risk factors?

[Study 19](19-daily-exposure.md) asks how returns compared with holding a fund at the same daily stock weight. This supplement asks a different question. How much average return remained after accounting for exposure to the market, size, value, profitability, investment and momentum?

**All five estimated intercepts were positive, and all five confidence intervals included zero.** The largest estimate belonged to the six-position mean-reversion rule with a 90% requested minimum. Its annualized arithmetic return above the risk-free rate was 11.25%. The six factors accounted for 6.68 percentage points, leaving an estimated 4.57 points with substantial uncertainty.

## Five portfolios, six factors

The limit is the maximum number of holdings. The percentage is the minimum exposure request on active signals. Alpha and its 95% interval are in annualized percentage points. The p-values are two-sided and unadjusted, using 21 lags.

| Portfolio | Market beta | Momentum beta | Alpha | 95% interval | p | R² |
|---|---:|---:|---:|---:|---:|---:|
| Mean reversion · 6 · 70% | 0.512 | 0.110 | 4.14 | −1.99 to 10.27 | 0.186 | 0.422 |
| Mean reversion · 6 · 80% | 0.552 | 0.113 | 4.48 | −2.25 to 11.21 | 0.192 | 0.417 |
| Mean reversion · 6 · 90% | 0.582 | 0.116 | 4.57 | −2.63 to 11.77 | 0.213 | 0.411 |
| Mean reversion · 15 · 100% | 0.634 | 0.128 | 4.20 | −2.86 to 11.27 | 0.244 | 0.477 |
| Risk sector · 6 · 90% | 0.803 | 0.371 | 2.93 | −6.37 to 12.22 | 0.537 | 0.511 |

Risk sector had the highest annualized arithmetic excess return (12.89%). It also had the largest exposures to market and momentum. The model attributed 9.96 points of that return to factor exposure. Ranking portfolios by their raw excess returns gives a different answer from ranking them by their intercepts.

## Estimation and audit

1. Start with the five full Treasury yield paths in Study 19. Align 2,766 trading dates in 2015–2025. Exclude January 2, 2015 because the simulation began at the open while daily factors run from close to close. Use the remaining 2,765 dates for every fit.
2. Regress each daily portfolio return less the factor library's RF on an intercept and daily factors. Use the market alone for CAPM, the separate three-factor file for FF3, and the five-factor file for FF5 and FF5 plus momentum. The three- and five-factor size series differ.
3. Multiply the daily intercept by 252 and express it in percent. Factor contribution equals the sum of each coefficient times its average factor return, scaled the same way. These are arithmetic quantities. Compounded growth rates in Study 19 measure something different.
4. Use Bartlett HAC standard errors with the sample-size correction n/(n−k), including the intercept in k. Use a normal reference and repeat at 5 and 63 lags. No alpha p-value fell below 0.05 across the 60 model and lag combinations. Changing the lag changes inference while leaving coefficients fixed.

The [independent NumPy implementation](../tools/factors.py) recomputed [60 estimates](factor-estimates.csv) from archived daily inputs. The portfolio paths, factor files and original regression tables passed their saved checksum checks. All reported numerical fields agreed with the original strategy rows within 0.000000001 in the displayed units. [Reproduction guide](../REPRODUCE.md) · [Sources and use](../DATA.md).

The analysis uses selected strategies, a single historical sample and archived factor files whose original real-time vintages have not been established. The regression assumes constant loadings. It cannot identify the individual stocks responsible for performance or prove persistent skill.

---

Wharton Research Data Services (WRDS) was used in preparing Quantitative Trading Research (factor attribution). This service and the data available thereon constitute valuable intellectual property and trade secrets of WRDS and/or its third-party suppliers.
