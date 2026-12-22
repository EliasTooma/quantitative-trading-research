# 10 — Stock V4 Portfolio Diversification

## Research objective

Evaluate whether increasing the number of holdings improves diversification and risk-adjusted performance without changing the original target exposure.

## Experiment design

The diversification pilot (43K.8I.4) tested two strategies: SINGLE_MEAN_REVERSION and SINGLE_RISK_SECTOR. Each used six position limits (6, 8, 10, 12, 15 and 20), an original control and a reweight-only control, for 16 configurations. Starting capital was $5,000, with rebalancing every 21 trading sessions, a 15% individual stock cap and a 30% industry cap. Original holdings were retained in targets and additional candidates were signal-ranked. Allocation used constrained equal weighting. Leverage was disabled.

## Results

The following historical mean-reversion results are rounded as reported in the experiment output.

| Policy | Annual return (%) | Sharpe | Maximum drawdown (%) |
|---|---:|---:|---:|
| Original | 9.378 | 0.684 | -18.95 |
| Reweight only | 9.378 | 0.684 | -18.95 |
| Max 6 | 9.400 | 0.741 | -19.91 |
| Max 8 | 8.387 | 0.703 | -18.60 |
| Max 10 | 8.329 | 0.723 | -17.38 |
| Max 12 | 7.819 | 0.703 | -18.73 |
| Max 15 | 8.226 | 0.753 | -18.05 |
| Max 20 | 7.450 | 0.711 | -18.34 |

The 15-position variant had the highest reported Sharpe among these mean-reversion configurations, while the 10-position variant had the smallest maximum drawdown. Increasing holdings did not monotonically improve returns.

## Accounting reconciliation

The initial run completed 14 of 16 configurations. Two risk-sector configurations (maximum 15 and 20 holdings) stopped on unresolved held-position accounting. The subsequent reconciliation reported all 16 configurations completed, reproduction of all 14 previously completed configurations with zero maximum final-equity difference, and resolution of both blocked cases.

## Limitations

Distribution and terminal settlement were modeled at 21 sessions; these timings are hypothetical, not verified historical payment dates. No out-of-sample validation or production approval was reported. The results are historical simulations, not live returns or evidence of future performance. Broker execution was disabled.

Source: saved Stock V4 diversification experiment output and reconciliation summary, December 14, 2026. This report summarizes aggregate results; underlying licensed data and private runtime paths are excluded.

## Complete risk-sector results

| Policy | Annual return (%) | Sharpe | Maximum drawdown (%) |
|---|---:|---:|---:|
| ORIGINAL | 6.4083 | 0.6144 | -15.2547 |
| REWEIGHT_ONLY | 6.4083 | 0.6144 | -15.2547 |
| MAX_6 | 6.4470 | 0.6299 | -15.7430 |
| MAX_8 | 4.9933 | 0.5235 | -15.5061 |
| MAX_10 | 4.7475 | 0.5169 | -13.8121 |
| MAX_12 | 4.7667 | 0.5310 | -14.8942 |
| MAX_15 | 4.4849 | 0.5190 | -16.2867 |
| MAX_20 | 3.7553 | 0.4639 | -17.6922 |

Both strategies achieved their highest annual return with the six-position limit. Neither strategy beat SPY or QQQ in any of these 16 configurations. Volatility fell as position limits increased, but returns generally declined. Mean exposure stayed near 51% for mean reversion and 48% for risk sector. The input matrices covered 2,766 sessions and 782 securities; allocation unit tests passed. The two blocked cases were resolved using an existing verified halt-aware accounting route, without imputing missing prices or synthetic execution prices.

## Supporting artifacts

- [Complete aggregate results (CSV)](10-diversification-results.csv), transcribed at the precision displayed in the reconciled log.
- [Analysis notebook](../notebooks/10-stock-v4-diversification.ipynb)
- [Python chart analysis](10-diversification-charts.py)

The notebook and script are newly authored analysis of the aggregate results, not the original strategy implementation. The original diversification and reconciliation cells are now included below.

![sharpe](../Charts/42-stock-v4-diversification-sharpe.svg)

![drawdown](../Charts/43-stock-v4-diversification-drawdown.svg)

![reconciliation](../Charts/44-stock-v4-diversification-reconciliation.svg)

![annual-return](../Charts/45-stock-v4-diversification-annual-return.svg)

![exposure](../Charts/46-stock-v4-diversification-exposure.svg)

![final-equity](../Charts/47-stock-v4-diversification-final-equity.svg)

## Additional diagnostics

![Annualized volatility (%)](../Charts/48-stock-v4-diversification-volatility.svg)

![Mean actual holdings](../Charts/49-stock-v4-diversification-holdings.svg)

![Total costs ($)](../Charts/50-stock-v4-diversification-costs.svg)

![Order count](../Charts/51-stock-v4-diversification-orders.svg)

## Reproducing the aggregate analysis

From the repository root, install Python 3, pandas and matplotlib (`python -m pip install pandas matplotlib`), then run `python research/10-diversification-charts.py --output diversification_charts`. This regenerates ten diagnostic charts from the canonical CSV (styling may differ from the published SVGs). The notebook is a standalone aggregate analysis snapshot. Full backtest reproduction requires the original notebook runtime, upstream research state, and authorized historical data access. Exact benchmark returns and sample start/end dates were not established from the recovered diversification log and are not invented here.

## Original research source

- [43K_8I_4_diversification.py](source/10/43K_8I_4_diversification.py)
- [43K_8I_4B_reconciliation.py](source/10/43K_8I_4B_reconciliation.py)
- [43K_8B_execution_engine.py](source/10/43K_8B_execution_engine.py)
- [43K_8_accounting_foundation.py](source/10/43K_8_accounting_foundation.py)
- [43K_7B_portfolio_construction.py](source/10/43K_7B_portfolio_construction.py)
- [43K_7_signal_reconstruction.py](source/10/43K_7_signal_reconstruction.py)
- [43K_8F_halt_accounting.py](source/10/43K_8F_halt_accounting.py)

These are notebook-cell exports, not standalone programs. Private storage paths and the private raw-data filename were replaced with relative placeholders. The signal and portfolio correction cells require their original upstream source or verified checkpoint and notebook namespace; they are not complete standalone signal implementations. Licensed input data and notebook outputs are not included. Full historical replay has not been independently performed for this publication.


## Recorded reconciliation evidence

The saved 43K.8I.4B output reports 14 previously completed configurations reproduced, two halt-aware configurations completed, zero remaining blockers, exact portfolio result readback and maximum final-equity reconciliation error of zero. The original private results artifact was reported with SHA-256 `ca62821db11eec509725e08023cd987247e3b158f37eeaad52e0847a4d319e04`. This hash identifies the original artifact, not the rounded public CSV. No automatic checkpoint advancement was reported.

Both strategies had their shallowest maximum drawdown at MAX_10: −17.3833% for mean reversion and −13.8121% for risk sector. The corresponding mean actual position counts were 7.6381 and 9.9935. A position limit is a ceiling, not a guaranteed holding count.

---

Wharton Research Data Services (WRDS) was used in preparing Quantitative Trading Research (10 stock v4 portfolio diversification). This service and the data available thereon constitute valuable intellectual property and trade secrets of WRDS and/or its third-party suppliers.
