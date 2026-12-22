# Prospective validation plan · Stock V4

**Status on December 22, 2026** · Proposed simulation. No independent outcome has been observed. This plan preserves the preselected test of cash reinvestment. It does not validate all five portfolios or test stock selection in isolation.

## Primary comparison

Use the first 252 US equity sessions beginning in 2027. Compare the ending wealth of two $5,000 risk-sector portfolios with a six-position limit and MIN_90. Subtract the zero-interest account from the full prior-vintage Treasury account after costs. Keep identical scheduled targets and allow interest to affect subsequent purchases.

- Use the [Study 16 allocation](research/16-stock-v4-position-limits.md) and [Study 17 accounting](research/17-stock-v4-cash.md). Begin with the preceding session's signal after warming indicators. Rebalance every 21 sessions, with 15% stock and 30% industry target caps and no leverage.
- Charge 1 bp fees and 5 bp slippage. Keep the hypothetical 21-session settlement delay, strict terminal treatment and documented halt exception. Use the latest eligible DGS3MO observation dated at least three calendar days before accrual starts and archived strictly before that start.
- Before the first signal, freeze the simulation code, initial state and calendar conventions by checksum. Record point-in-time membership, events, delistings, prices, returns, industry codes, benchmark returns and rate vintages as they arrive. Reject forward-dated or missing required data. If readiness or coverage fails, disclose the gap and do not claim a prospective pass.
- Archive daily security weights, transactions, costs, cash, receivables, interest and equity privately. Reconcile each day's assets to account equity. Save dated signals, input hashes and a run log. Keep broker execution disabled.

Report the signed primary difference even if negative. Secondary measures include annualized growth, drawdown, Treasury-adjusted Sharpe, SPY and QQQ comparisons, interest and costs. Separate actual settlement sensitivities from the primary test. Record deviations without changing the selected portfolio, window or outcome. A single year offers limited evidence about persistence.

[Sources](DATA.md) · [Historical results](BRIEF.md)
