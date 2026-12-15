# 10 — Stock V4 Portfolio Diversification

## Research objective

Evaluate whether increasing the number of holdings improves diversification and risk-adjusted performance without changing the original target exposure.

## Experiment design

The diversification pilot (43K.8I.4) tested two strategies: SINGLE_MEAN_REVERSION and SINGLE_RISK_SECTOR. Each used six position limits (6, 8, 10, 12, 15 and 20), an original control and a reweight-only control, for 16 configurations. Starting capital was $5,000, with rebalancing every 21 trading sessions, a 15% individual stock cap and a 30% industry cap. Original holdings were retained in targets and additional candidates were signal-ranked. Allocation used constrained equal weighting. Leverage was disabled.

## Results

The following historical mean-reversion results are rounded as reported in the experiment output.

| Policy | Reported return (%) | Sharpe | Maximum drawdown (%) |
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
