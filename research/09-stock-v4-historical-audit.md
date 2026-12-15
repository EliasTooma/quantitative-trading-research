# Stock V4 — From eight stocks to 50

How much can a single price screen change which stocks a strategy can buy? Removing a $5 minimum added **1,166 eligible stock-days** from January 2015 through November 2026. NVDA alone accounted for 976 of them. By 2025, the two versions of the screen produced identical daily stock lists.

## Building the expanded universe

After the [eight-stock study](08-stock-v4-strategy-research.md), I expanded Stock V4 to 50 companies across 11 sectors. I kept SPY and QQQ as benchmarks and corrected PLTR’s classification from Industrials to Information Technology during the review.

![The 50 stock tickers grouped by sector](../Charts/40-stock-v4-sector-coverage.png)

## Checking the price history

I compared daily data downloaded through yfinance against 5,512 New York Stock Exchange sessions from January 3, 2005 through November 30, 2026. Both benchmarks covered the full calendar. For individual stocks, I checked for gaps between each stock’s first and last observations. That distinction matters for companies that listed after 2005.

The audit found zero missing or unexpected sessions within those windows. It also checked price ranges, trading volume and corporate actions. I left missing prices empty so a return calculation could not silently bridge a gap.

Of 44 daily adjusted price moves of at least 25% in either direction, two exceeded 50%.

| Stock | Date | Adjusted daily return |
|---|---|---:|
| Morgan Stanley (MS) | October 13, 2008 | +86.98% |
| AMD | April 22, 2016 | +52.29% |

I retained both observations for review. At this stage, independent checks of the events and corporate histories were still pending.

## Testing the $5 screen

The original rule required 252 consecutive valid sessions, average daily dollar volume of at least $20 million over 20 sessions, and a closing price of at least $5 using the vendor’s close as a proxy. I applied each decision at the next session’s open. For the comparison, I removed only the price requirement.

One stock-day means one stock eligible at the open on one trading day.

| Research period | Sessions | Average eligible stocks with screen | Without screen | Added stock-days |
|---|---:|---:|---:|---:|
| Training · 2015–2019 | 1,258 | 46.905 | 47.794 | 1,119 |
| Validation · 2020–2022 | 756 | 48.570 | 48.615 | 34 |
| Secondary validation · 2023–2024 | 502 | 49.974 | 50.000 | 13 |
| Diagnostic · Jan 2025–Nov 2026 | 479 | 50.000 | 50.000 | 0 |

![Additional eligible stock-days by ticker and research period](../Charts/41-stock-v4-price-screen.png)

Looking only at the most recent period would have hidden the entire effect. In the training period, the price screen excluded nearly one stock per day on average. Across all four periods, just five stocks accounted for every difference.

## What the audit established

The audit measured which stocks could enter the selection process. Testing whether those extra opportunities improved returns requires a portfolio backtest. This stage ran no new strategy backtests.

A fixed list of 50 companies still carries survivorship bias. Checking listing dates prevents premature inclusion, but it cannot recover companies omitted from the original list. That limitation motivated a later review of historical membership.

## Python notebook

[Open the Stock V4 historical audit notebook](../notebooks/09-stock-v4-historical-audit.ipynb)

The notebook includes the daily audit and eligibility functions, rechecks the two flagged moves using rounded prices, and reconciles all 52 saved audit rows. The table above uses the original run. Repeating the full scan requires the daily price files and exchange calendar.

Copyright © 2026 Elias Tooma. All rights reserved.


## Additional audit evidence

The saved historical audit reported 52 dataset checksum passes, 50 PASS and two REVIEW statuses, zero hard data failures, 3,560 corporate action events, and 16 research matrices saved and verified. Stock and benchmark matrices had shapes (5,512, 50) and (5,512, 2). Eligibility lag, pre-listing protection and prefix invariance checks passed at five dates (2015-12-31, 2019-12-31, 2022-12-30, 2024-12-31 and 2025-12-31). These are original recorded checks, not a fresh download or independent verification of vendor data.

| Ticker | Added eligible stock-days |
|---|---:|
| NVDA | 976 |
| AMD | 112 |
| SOFI | 46 |
| FCX | 19 |
| NFLX | 13 |
| Total | 1,166 |

NVDA accounts for 83.7% of the additions. The counts reconcile to the four period totals and the saved audit notebook. Vendor-level hindsight bias remains unresolved.
