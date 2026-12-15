# ETF V3-B — Automated Paper-Trading System Deployment

**Author:** Elias Tooma  
**Initial development period:** November 27–28, 2026  
**Research category:** Financial Technology, Algorithmic Trading & Automation  
**Environment:** Raspberry Pi / Linux / Python / Alpaca  
**Status:** Automated Paper-Trading System Deployed

## 1. Project Objective

Following the historical backtesting, validation, and optimization of ETF Strategy V3-B, the next development phase focused on transforming the quantitative research model into an operational automated paper-trading system.

The objective was to develop a self-hosted trading infrastructure capable of performing portfolio analysis, generating investment signals, managing simulated capital, and executing scheduled portfolio rebalancing while maintaining financial and operational controls.

The project combined quantitative finance, software engineering, financial accounting, and automated risk management.

## 2. Technology Infrastructure

An existing Raspberry Pi was repurposed into a dedicated algorithmic trading server.

| Component | Technology |
|---|---|
| Hardware | Raspberry Pi |
| Operating System | Linux |
| Programming Language | Python |
| Brokerage Integration | Alpaca API |
| Trading Environment | Paper Trading |
| Research Environment | Google Colab |
| Automated Scheduling | Linux systemd |
| Portfolio Accounting | Persistent Local Ledger |
| Operational Monitoring | System Logs and Performance Dashboard |

The infrastructure was designed to operate independently of the original Google Colab research environment.

## 3. System Architecture

The trading platform was developed using separate functional components to improve maintainability, operational reliability, and financial controls.

![ETF V3-B System Architecture](../Charts/14-etf-v3b-system-architecture.png)

The architecture integrates historical market data, investment signal generation, portfolio valuation, capital protection, execution planning, brokerage reconciliation, and operational monitoring.

The modular structure supports independent component testing and reduces the risk of uncontrolled execution.

*Figure 1: High-level representation of the automated ETF trading infrastructure. Proprietary implementation details are excluded.*

## 4. Portfolio Capital Management

A dedicated simulated capital allocation was established for the ETF strategy.

| Capital Classification | Amount |
|---|---:|
| Initial Paper-Trading Account Balance | $100,000 |
| Allocated Strategy Capital | $5,000 |
| Protected Reserve | $95,000 |
| Initial Capital Utilization | 5% |
| Protected Capital Percentage | 95% |

The protected reserve was excluded from the strategy's available trading capital.

The system maintained separate accounting for the strategy's allocated capital, portfolio holdings, and protected reserve.

All amounts represent simulated brokerage capital rather than actual invested funds.

![ETF V3-B Risk and Capital Controls](../Charts/16-etf-v3b-risk-and-capital-controls.png)

*Figure 2: High-level representation of portfolio capital protection, execution controls, and financial reconciliation.*

## 5. Strategy Signal Integration

The selected V3-B strategy was integrated into the automated infrastructure.

The signal generation component was responsible for:

- Retrieving historical ETF market data.
- Evaluating market conditions.
- Calculating portfolio allocation signals.
- Identifying defensive investment conditions.
- Validating portfolio allocation constraints.
- Determining scheduled rebalancing opportunities.

Historical research logic was transferred into the operational environment without publishing the underlying proprietary calculations.

### 5.1 Initial Signal Validation

On November 27, 2026, the strategy signal generator successfully evaluated 253 historical observations.

| Validation Parameter | Result |
|---|---|
| Strategy | V3-B |
| Evaluation Date | November 27, 2026 |
| Most Recent Signal Date | November 25, 2026 |
| Historical Observations | 253 |
| Defensive Allocation Test | PASS |
| Risky Allocation Test | PASS |
| Budget Validation | PASS |
| Zero Cash Test | PASS |
| Missing Data Test | PASS |
| Orders Submitted During Signal Test | 0 |

The signal generator successfully completed its validation without submitting brokerage orders.

## 6. Automated Portfolio Rebalancing

A portfolio rebalancing engine was developed to manage transitions between existing holdings and updated target allocations.

The system incorporated portfolio valuation, transaction planning, execution scheduling, and order reconciliation.

### 6.1 Rebalancing Workflow

![ETF V3-B Automated Rebalancing Workflow](../Charts/15-etf-v3b-rebalancing-workflow.png)

*Figure 3: High-level representation of the automated portfolio rebalancing process.*

The staged architecture was designed to prevent uncontrolled order submission and support reconciliation before completing a portfolio adjustment.

### 6.2 Execution Controls

The rebalancing workflow incorporated:

- Market session verification.
- Scheduled trading date verification.
- Duplicate session protection.
- Pending order recovery.
- Portfolio capital validation.
- Holdings verification.
- Controlled execution authorization.

The system was designed to distinguish between a valid investment signal and authorization to execute a transaction.

## 7. Controlled Testing and Validation

Before autonomous operation, individual system components were evaluated using controlled tests.

| Validation Test | Recorded Result |
|---|---|
| Strategy Signal Generation | PASS |
| Portfolio Valuation | PASS |
| Automatic Allocation | PASS |
| Schedule Verification | PASS |
| Rebalance Session Creation | PASS |
| Duplicate Session Protection | PASS |
| Unscheduled Trading Protection | PASS |
| Production Ledger Preservation During Preview | PASS |

The recorded preview tests submitted zero brokerage orders.

This testing approach reduced the risk of unintended transactions during system development.

## 8. Automated Execution Scheduling

Linux systemd services and timers were implemented to support automated operation.

The trading controller was configured to periodically evaluate portfolio conditions rather than requiring continuous manual interaction.

The controller distinguished between:

- Scheduled trading opportunities.
- Unscheduled trading sessions.
- Market closures.
- Existing portfolio allocations.
- Pending execution or reconciliation requirements.

When no scheduled portfolio adjustment was required, the controller could return a HOLD decision without submitting unnecessary orders.

## 9. Financial Accounting and Reconciliation

The trading infrastructure maintained an internal portfolio ledger to track strategy capital and brokerage activity.

The accounting system incorporated:

- Available strategy cash.
- Portfolio holdings.
- Transaction activity.
- Dividend accounting.
- Regulatory fee accounting.
- Protected capital reserves.
- Duplicate transaction protection.

Brokerage account information was reconciled against the internal portfolio ledger to identify unexplained discrepancies.

## 10. Operational Incident and Resolution

### 10.1 Cash Reconciliation Failure

On November 28, 2026, the automated ETF trading service encountered an unexpected brokerage cash discrepancy.

The accounting system identified the discrepancy and terminated the affected execution cycle.

Recorded system error:

> RuntimeError: Unexplained broker cash difference

The failure demonstrated the importance of reconciling actual brokerage account activity against internally maintained financial records.

### 10.2 Root Cause Investigation

The investigation identified a $0.01 regulatory fee that had not been incorporated into the existing portfolio accounting logic.

Although the discrepancy was financially small, it prevented the internal accounting records from matching the brokerage account.

The accounting component was updated to recognize regulatory fees while maintaining existing capital protection and duplicate deduction controls.

### 10.3 Post-Correction Validation

| Validation Parameter | Recorded Result |
|---|---|
| Integrated Accounting | PASS |
| Regulatory Fee Reconciled | $0.01 |
| Protected Reserve | $95,000 |
| Duplicate Deduction Protection | PASS |
| Holdings Unchanged During Test | PASS |
| Production Ledger Unchanged During Test | PASS |
| Orders Submitted During Test | 0 |

Following successful accounting validation, the automated trading service was restarted.

## 11. Successful Service Recovery

The November 28 service recovery produced the following recorded results:

| Operational Parameter | Result |
|---|---|
| Trading Environment | PAPER |
| Autonomous Operation | Enabled |
| Linux Service Result | Success |
| Process Exit Status | 0 |
| Portfolio Value | Approximately $4,999.99 |
| Controller Decision | HOLD |
| Decision Reason | Rebalance Not Scheduled |

The successful recovery demonstrated that the controller could resume automated evaluation following an accounting correction.

The HOLD decision demonstrated that the system did not need to submit orders simply because an automated evaluation cycle had occurred.

## 12. Operational Dashboard and Performance Monitoring

A monitoring dashboard provides visibility into the automated ETF paper-trading system.

![ETF V3-B Operational Paper-Trading Dashboard](../Charts/13-etf-v3b-paper-trading-dashboard.png)

*Figure 4: Original operational dashboard screenshot captured in December 2026.*

### 12.1 Recorded Dashboard Snapshot

| Monitoring Metric | Recorded Value |
|---|---:|
| Initial Strategy Capital | $5,000.00 |
| Current Portfolio Value | $4,988.08 |
| Total Portfolio Return | -0.2383% |
| Protected Reserve | $95,000.00 |
| Recorded Performance Snapshots | 2,089 |
| Trading Environment | Paper Trading |

### 12.2 Monitoring Capabilities

The operational dashboard provides visibility into:

- Portfolio valuation.
- Realized and unrealized performance.
- Historical portfolio observations.
- Protected capital reserves.
- Trading activity.
- Automated service status.
- Performance recording.
- Scheduled system operation.

The dashboard screenshot provides operational evidence of the implemented paper-trading infrastructure.

The recorded negative portfolio return is retained for research transparency.

The purpose of this snapshot is to demonstrate monitoring and operational functionality rather than establish investment profitability.

The recorded observations represent performance snapshots, not individual trades or independent trading sessions.

## 13. Development Milestones

| Date | Development Milestone |
|---|---|
| November 26, 2026 | ETF V3-B selected through historical strategy optimization |
| November 27, 2026 | Strategy signal generator integrated and validated |
| November 27, 2026 | Portfolio valuation and automated allocation tested |
| November 27, 2026 | Rebalancing workflow and execution controls developed |
| November 28, 2026 | Automated trading controller operation recorded |
| November 28, 2026 | Brokerage cash discrepancy identified |
| November 28, 2026 | Regulatory fee accounting corrected and validated |
| November 28, 2026 | Successful automated service recovery recorded |
| December 2026 | Operational dashboard snapshot documented |

## 14. Key Engineering Accomplishments

- Repurposed existing hardware into a dedicated trading server.
- Transferred quantitative research into an operational Python environment.
- Integrated brokerage account and historical market data.
- Established a dedicated simulated capital allocation.
- Developed protected reserve controls.
- Implemented automated portfolio evaluation and rebalancing infrastructure.
- Developed financial accounting and reconciliation controls.
- Validated duplicate session and transaction protections.
- Investigated and resolved an operational accounting discrepancy within the paper-trading environment.
- Verified successful automated service recovery.
- Established automated portfolio monitoring and performance recording.

## 15. Skills Demonstrated

- Quantitative Finance
- Algorithmic Trading
- Portfolio Management
- Financial Risk Management
- Python Programming
- API Integration
- Linux System Administration
- Process Automation
- Financial Accounting
- Transaction Reconciliation
- Operational Risk Controls
- Software Testing and Debugging
- Performance Monitoring
- Financial Technology Infrastructure

## 16. Development Conclusion

The deployment of ETF Strategy V3-B represented the transition from historical quantitative research into an operational financial technology system.

Beyond investment strategy development, this phase demonstrated the importance of capital protection, accurate financial accounting, execution controls, and operational reliability.

The successful deployment established the infrastructure necessary for continued paper-trading evaluation, performance monitoring, and future strategy development.

## 17. Limitations

- The system operated exclusively within a simulated brokerage environment.
- Paper-trading execution may differ from actual market execution.
- Successful software validation does not establish future investment profitability.
- Recorded operational tests cover specific development scenarios.
- The dashboard represents a point-in-time observation.
- Long-term forward-testing results remain necessary.
- Independent system and security audits have not been established.
- No live-capital performance claims are made.

## 18. Development Sources

Original Python development records, Linux terminal output, Alpaca paper-trading records, component validation results, and system service logs from November 27–28, 2026.

The operational dashboard screenshot was captured in December 2026.

Architecture, rebalancing, and capital protection diagrams were created as high-level representations of the implemented system.

These diagrams do not reproduce proprietary source code.

## Intellectual Property

Copyright © 2026 Elias Tooma. All rights reserved.

Proprietary trading algorithms, source code, signal calculations, authentication credentials, and sensitive infrastructure details are intentionally excluded from this public documentation.
