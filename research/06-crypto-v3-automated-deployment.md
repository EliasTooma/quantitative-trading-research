# Crypto V3 — Automated Paper-Trading System Deployment

**Author:** Elias Tooma  
**Initial development period:** November 27–28, 2026  
**Operational review period:** December 2–4, 2026  
**Research category:** Financial Technology, Digital Assets & Algorithmic Trading  
**Environment:** Raspberry Pi / Linux / Python / Alpaca  
**Status:** Infrastructure Deployed — Paper Preview Mode at Latest Documented Snapshot

## 1. Project Objective

Following the development, historical validation, and selection of Crypto V3, the next project phase focused on implementing the strategy within a dedicated automated cryptocurrency paper-trading environment.

The objective was to develop an independent trading infrastructure capable of:

- Retrieving cryptocurrency market data.
- Generating systematic portfolio allocation signals.
- Evaluating market conditions and portfolio exposure.
- Managing allocated strategy capital.
- Preparing and monitoring brokerage transactions.
- Reconciling transaction activity and trading fees.
- Maintaining financial and operational safety controls.
- Recording portfolio performance.
- Supporting controlled automated operation.

The development phase emphasized financial accuracy, execution safety, and operational reliability rather than immediate investment profitability.

## 2. Technology Infrastructure

The cryptocurrency trading system was developed on the Raspberry Pi infrastructure previously established for the ETF trading strategy.

| Component | Technology |
|---|---|
| Hardware | Raspberry Pi |
| Operating System | Linux |
| Programming Language | Python |
| Brokerage Integration | Alpaca API |
| Historical Research | Google Colab |
| Trading Environment | Paper Trading |
| Automated Scheduling | Linux systemd |
| Portfolio Accounting | Persistent Local Ledger |
| Operational Monitoring | Web Dashboard and System Logs |
| Notification System | Automated Email Monitoring |

## 3. Independent Trading Environment

The cryptocurrency trading system was developed independently from the existing ETF trading system.

Although both systems operated on the same physical server, the architecture maintained separate strategy configurations, portfolio accounting, brokerage connections, execution controls, and operational monitoring.

This separation was designed to reduce interference between the two strategies and prevent unauthorized use of capital allocated to another portfolio.

| Component | ETF System | Cryptocurrency System |
|---|---|---|
| Selected Strategy | ETF V3-B | Crypto V3 |
| Initial Allocated Capital | $5,000 | $5,000 |
| Protected Reserve | $95,000 | $95,000 |
| Trading Environment | Paper Trading | Paper Trading |
| Portfolio Accounting | Separate | Separate |
| Execution Controls | Separate | Separate |
| Trading Infrastructure | Shared Server | Shared Server |

All brokerage capital values represent simulated funds.

## 4. System Architecture

![Crypto V3 System Architecture](../Charts/25-crypto-v3-system-architecture.png)

*Figure 1: High-level representation of the cryptocurrency trading infrastructure.*

The system was developed using separate functional components for market data retrieval, strategy signal generation, portfolio management, execution planning, financial reconciliation, monitoring, and safety verification.

The modular architecture supported component-level testing and controlled system development.

Proprietary implementation details are intentionally excluded.

## 5. Capital Allocation and Protection

A dedicated simulated capital allocation was established for Crypto V3.

| Capital Classification | Amount |
|---|---:|
| Initial Paper-Trading Account Balance | $100,000 |
| Allocated Strategy Capital | $5,000 |
| Protected Reserve | $95,000 |
| Initial Capital Utilization | 5% |
| Protected Capital Percentage | 95% |

The protected reserve was excluded from the strategy's available trading capital.

The portfolio accounting system maintained separate records for strategy cash, cryptocurrency holdings, transaction activity, and protected reserves.

The strategy was designed without leverage or short selling.

## 6. Cryptocurrency Strategy Integration

Crypto V3 was transferred from the historical research environment into the operational Python infrastructure.

The strategy integration incorporated:

- Cryptocurrency market data retrieval.
- Relative momentum evaluation.
- Market regime classification.
- Trend-based investment screening.
- Dynamic portfolio exposure.
- Defensive cash allocation.
- Periodic portfolio rebalancing.

The authorized cryptocurrency universe consisted of Bitcoin, Ethereum, and Solana.

Specific signal calculations, indicator parameters, allocation thresholds, and execution settings remain confidential.

## 7. Automated Execution Workflow

The cryptocurrency trading controller was developed to distinguish between portfolio evaluation and authorized order execution.

![Crypto V3 Automated Execution Workflow](../Charts/26-crypto-v3-execution-workflow.png)

*Figure 2: High-level representation of the controlled cryptocurrency execution workflow.*

The execution architecture incorporated portfolio evaluation, capital verification, order preparation, brokerage submission, transaction recovery, and post-execution reconciliation.

The system was designed to prevent duplicate or uncontrolled order submission.

When execution requirements were not satisfied, the controller could remain in Preview mode without submitting transactions.

### 7.1 Scheduled Evaluation

Linux systemd services and timers were implemented to support periodic portfolio evaluation.

The scheduled infrastructure included:

- Cryptocurrency trading controller.
- Portfolio performance recorder.
- Financial fee monitor.
- System health watchdog.
- Automated notification monitor.

Scheduled evaluation did not automatically authorize a brokerage transaction.

## 8. Controlled Brokerage Testing

Before broader automated execution, a controlled cryptocurrency transaction test was conducted within the Alpaca paper-trading environment.

### 8.1 Initial Controlled Purchase

On November 27, 2026, a limited Bitcoin purchase was submitted to evaluate brokerage transaction and settlement behavior.

| Test Parameter | Description |
|---|---|
| Trading Environment | Paper Trading |
| Cryptocurrency | Bitcoin |
| Transaction Type | Controlled Purchase |
| Test Order Amount | $10.00 |
| Initial Strategy Capital | $5,000 |
| Protected Reserve | $95,000 |
| Automatic Resubmission | Prohibited |

The purpose of the test was to investigate actual paper-brokerage order behavior and settlement rather than generate investment returns.

During controlled testing, scheduled cryptocurrency controller and monitoring services were temporarily prevented from running concurrently with the test.

### 8.2 Transaction Records

The subsequent operational dashboard recorded two completed cryptocurrency orders:

- A Bitcoin purchase.
- A Bitcoin sale.

Both transactions were identified as filled and provisionally reconciled.

These records demonstrate controlled interaction with the paper brokerage environment, but do not establish that all final settlement and activation requirements were satisfied.

## 9. Financial Accounting and Fee Reconciliation

Accurate financial accounting represented a significant component of the cryptocurrency infrastructure.

Unlike historical backtesting, brokerage transactions introduced settlement and fee-accounting considerations that required separate operational validation.

![Crypto V3 Fee Accounting and Reconciliation](../Charts/27-crypto-v3-fee-reconciliation.png)

*Figure 3: High-level representation of cryptocurrency financial accounting and reconciliation.*

The accounting architecture incorporated:

- Available strategy cash.
- Cryptocurrency holdings.
- Brokerage transaction records.
- Executed order quantities.
- Trading fees.
- Realized and unrealized profit or loss.
- Protected capital verification.
- Duplicate transaction accounting protection.
- Historical fee reconciliation.

### 9.1 Provisional Transaction Accounting

The cryptocurrency accounting system distinguished between provisionally reconciled brokerage activity and officially confirmed fee attribution.

This distinction was necessary because a reconciled account balance did not independently establish the precise attribution of every brokerage fee.

The system retained separate verification statuses rather than treating provisional accounting as final settlement confirmation.

## 10. Operational Incident and Fee Investigation

### 10.1 December 2 Controller Interruption

On December 2, 2026, the cryptocurrency trading controller encountered an operational failure.

The controller service was subsequently stopped while the accounting and safety conditions were investigated.

The ETF trading environment remained operational independently of the cryptocurrency controller interruption.

### 10.2 Fee Monitor Correction

The historical fee monitor was reviewed and corrected.

The recorded validation produced the following results:

| Validation Parameter | Recorded Result |
|---|---|
| Historical Balance Reconciliation | PASS |
| Blocking Discrepancies | 0 |
| Unresolved Historical Fees | 0 |
| Broker-Confirmed Fee Attribution | Not Confirmed |
| Portfolio Modified During Monitor Repair | No |
| Orders Submitted During Monitor Repair | 0 |

The corrected monitoring status was recorded as:

> HISTORICAL_BALANCE_RECONCILED

This status indicated that the historical account balance had been reconciled, while official brokerage fee attribution remained unconfirmed.

### 10.3 Safety Validation and Recovery

Following the fee monitor correction, additional validation evaluated the portfolio accounting and operational authorization conditions.

| Safety Check | Recorded Result |
|---|---|
| Fee Reconciliation | PASS |
| Strategy Cash | PASS |
| Protected Reserve | PASS |
| Paper-Trading Mode | PASS |
| No Pending Orders | PASS |
| No Pending Rebalances | PASS |
| No Open Holdings | PASS |
| Emergency Stop Status | PASS |
| Autonomous Authorization | PASS |

The initial combined safety check did not pass.

After further investigation, a subsequent safety check passed and the cryptocurrency controller and fee-monitoring timers were restarted.

An automated controller cycle was subsequently recorded in autonomous paper-trading mode.

This earlier recovery event should not be interpreted as confirmation that all later activation requirements remained satisfied.

## 11. Safety Controls and Activation Requirements

The cryptocurrency infrastructure incorporated explicit activation restrictions intended to prevent premature execution.

![Crypto V3 Safety Controls and Activation Requirements](../Charts/28-crypto-v3-safety-and-activation.png)

*Figure 4: High-level representation of the cryptocurrency system's safety controls and execution authorization requirements.*

The safety architecture incorporated:

- Paper-trading environment verification.
- Protected capital verification.
- Authorized cryptocurrency validation.
- Emergency stop controls.
- Pending transaction detection.
- Duplicate order prevention.
- Brokerage settlement verification.
- Execution authorization.
- Financial accounting validation.
- Recovery procedures.

### 11.1 Latest Documented Activation Blockers

The December 4 operational dashboard displayed the following activation blockers:

| Activation Requirement | Recorded Status |
|---|---|
| Actual Settlement Verification | Not Verified |
| Production Order Submission | Not Enabled |
| Fresh Order Preflight Verification | Not Verified |
| Controlled Paper Trade Completion | Not Completed |
| Final Safety Testing | Not Completed |

The displayed controlled trade completion requirement refers to the system's final activation criteria.

It does not invalidate the earlier recorded brokerage test transactions.

Similarly, the term production submission refers to the operational paper-trading controller rather than a live-capital trading environment.

The latest documented dashboard displayed autonomous trading and order execution as disabled.

## 12. Operational Dashboard and Performance Monitoring

A dedicated cryptocurrency dashboard was developed to provide visibility into portfolio accounting, cryptocurrency holdings, transaction history, performance observations, and operational safety conditions.

![Crypto V3 Operational Paper-Trading Dashboard](../Charts/24-crypto-v3-paper-trading-dashboard.png)

*Figure 5: Original Crypto V3 operational dashboard screenshot captured on December 4, 2026.*

### 12.1 Recorded Portfolio Snapshot

| Monitoring Metric | Recorded Value |
|---|---:|
| Initial Strategy Capital | $5,000.00 |
| Current Portfolio Value | $4,999.93 |
| Available Strategy Cash | $4,999.93 |
| Total Profit or Loss | -$0.07 |
| Realized Profit or Loss | -$0.07 |
| Unrealized Profit or Loss | $0.00 |
| Displayed Trading Fees | $0.05 |
| Protected Reserve | $95,000.00 |
| Cash Allocation | 100% |
| Open Cryptocurrency Positions | 0 |
| Completed Orders | 2 |
| Displayed Performance Snapshots | 2,016 |

The dashboard reflects recorded paper-trading observations rather than live streaming investment prices.

Performance snapshots do not represent individual trades or independent trading sessions.

### 12.2 Recorded System Status

| Operational Parameter | Recorded Status |
|---|---|
| Trading Environment | PAPER |
| Controller Mode | PREVIEW |
| Autonomous Trading | Disabled |
| Order Execution | Disabled |
| Fee Accounting | Provisional — Already Included |
| Official Fee Confirmation | Pending |
| Fee Monitor | Historical Balance Reconciled |
| Emergency Stop | Clear |
| Pending Order | No |
| Active Rebalance | No |

The dashboard provides evidence of the implemented monitoring and accounting infrastructure while transparently displaying unresolved activation requirements.

### 12.3 Performance Interpretation

The recorded portfolio value was $0.07 below its initial simulated capital allocation.

The small negative result is retained for research transparency.

The purpose of this operational snapshot is to demonstrate portfolio accounting, brokerage interaction, monitoring, and safety controls rather than establish investment profitability.

No live investment returns are represented.

## 13. Automated Monitoring and Notifications

The cryptocurrency system incorporated automated monitoring services designed to detect operational abnormalities and maintain visibility into portfolio conditions.

Monitoring capabilities included:

- Portfolio performance recording.
- Brokerage transaction monitoring.
- Fee-accounting verification.
- Controller health monitoring.
- Automated notifications.
- Emergency stop status monitoring.
- Portfolio allocation reporting.
- Historical performance visualization.

The monitoring infrastructure was designed to support operational review independently from investment signal generation.

## 14. Development Milestones

| Date | Development Milestone |
|---|---|
| November 27, 2026 | Crypto V3 selected through historical strategy research |
| November 27, 2026 | Independent cryptocurrency infrastructure developed |
| November 27, 2026 | Capital allocation and protection controls implemented |
| November 27, 2026 | Controlled Bitcoin paper purchase submitted |
| November 27–28, 2026 | Cryptocurrency controller and execution safeguards developed |
| November 28, 2026 | Autonomous paper-trading evaluation recorded |
| December 2, 2026 | Controller interruption and fee-accounting investigation |
| December 2, 2026 | Historical fee monitor corrected |
| December 2, 2026 | Subsequent safety validation and controller recovery recorded |
| December 4, 2026 | Operational dashboard and Preview-mode restrictions documented |

## 15. Key Engineering Accomplishments

- Expanded the existing Raspberry Pi trading infrastructure into a multi-strategy platform.
- Developed an independent cryptocurrency trading environment.
- Transferred quantitative cryptocurrency research into operational Python components.
- Integrated cryptocurrency market data and paper brokerage services.
- Established dedicated capital allocation and protected reserves.
- Implemented controlled transaction submission and recovery mechanisms.
- Developed cryptocurrency portfolio accounting and fee reconciliation.
- Investigated and corrected historical fee-monitoring discrepancies.
- Implemented automated performance monitoring and system notifications.
- Established explicit execution authorization and activation requirements.
- Developed a dedicated cryptocurrency operational dashboard.

## 16. Skills Demonstrated

- Quantitative Finance
- Cryptocurrency Trading Research
- Algorithmic Trading
- Financial Technology
- Python Programming
- API Integration
- Linux System Administration
- Financial Accounting
- Transaction Reconciliation
- Portfolio Risk Management
- Process Automation
- Operational Risk Controls
- Software Testing and Debugging
- System Monitoring
- Data Visualization
- Financial Infrastructure Development

## 17. Development Conclusion

The Crypto V3 deployment phase expanded the original ETF trading infrastructure into an independent multi-strategy paper-trading platform.

The development process demonstrated that implementing a historical trading strategy requires more than generating investment signals.

Accurate brokerage accounting, execution authorization, capital protection, operational monitoring, and recovery procedures are essential components of automated financial infrastructure.

The controlled brokerage transactions and recorded system evaluations established operational evidence of the developed components.

However, unresolved final settlement and activation requirements remained visible in the latest documented dashboard.

Continued controlled testing and financial verification are necessary before broader automated execution can be considered fully validated.

## 18. Research and Operational Limitations

- The system operates exclusively within a simulated brokerage environment.
- Paper-trading execution may differ from actual cryptocurrency market execution.
- Controlled brokerage transactions do not establish investment profitability.
- Official brokerage fee attribution remained pending in the latest documented snapshot.
- Historical balance reconciliation is not equivalent to complete settlement verification.
- The latest documented controller status was Preview mode.
- Final activation requirements remained unresolved.
- Recorded component tests cover specific development scenarios.
- Long-term forward-testing evidence remains necessary.
- Independent system and security audits have not been established.
- No live-capital trading or actual investment performance is claimed.

## 19. Development Sources

Original Python development records, controlled brokerage transaction records, component validation results, cryptocurrency portfolio accounting records, Linux system logs, and financial reconciliation reports from November and December 2026.

The operational dashboard screenshot was captured on December 4, 2026.

Figures 1 through 4 were created as high-level representations of the implemented infrastructure and safety framework.

Figure 5 represents the original operational cryptocurrency dashboard.

The original source code, brokerage identifiers, authentication credentials, and sensitive infrastructure details are excluded from this public repository.

## Intellectual Property

Copyright © 2026 Elias Tooma. All rights reserved.

Proprietary trading algorithms, source code, signal calculations, strategy parameters, authentication credentials, and sensitive execution logic are intentionally excluded from this public documentation.
