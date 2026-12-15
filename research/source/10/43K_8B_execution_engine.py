# ============================================================
# CELL 43K.8B - EXPANDED HISTORICAL EXECUTION ENGINE
# STOCK V4 EXTENDED RESEARCH
# ============================================================

import pandas as pd
import numpy as np
import json
import time
import gc

started43K8B = time.perf_counter()

print("STOCK V4 - EXPANDED HISTORICAL EXECUTION ENGINE")
print("Broker execution: DISABLED")

# ============================================================
# 1. PREFLIGHT
# ============================================================

assert summary43K8["status"] == (
    "ACCOUNTING_FOUNDATION_PASS"
)

assert summary43K7C["status"] == (
    "EXECUTION_READINESS_AUDIT_PASS"
)

assert len(TARGETS43K7B) == 119
assert len(TERMINAL_ANCHORS43K8) == 168
assert len(ACCOUNTING_INPUTS43K8) == 13

assert len(UNIVERSE43C) == 119
assert len(CURVES43G) == 119
assert len(RETURNS43C) == 627

integrity43J5()

print("Accounting prerequisites: PASS")
print("Original research integrity: PASS")

# ============================================================
# 2. EXECUTION ENGINE POLICY
# ============================================================

ENGINE_POLICY43K8B = {

    "initial_capital":
        float(CAPITAL38),

    "fee_rate":
        float(FEE38),

    "slippage_rate":
        float(SLIPPAGE38),

    "baseline_frequency":
        10,

    "frequency_sensitivity":
        [1, 3, 5, 10, 21],

    "ordinary_execution":
        "ORIGINAL_EXECUTE38",

    "position_representation":
        "ECONOMIC_DOLLAR_VALUE",

    "missing_target_open":
        "SKIP_WITHOUT_RENORMALIZATION",

    "held_unresolved_price":
        "STOP_WITH_EXPLICIT_EXCEPTION",

    "membership_exit":
        "FIRST_AVAILABLE_OPEN_AFTER_OBSERVED_REMOVAL",

    "terminal_return":
        "OBSERVED_REFERENCE_ANCHOR",

    "missing_terminal_return":
        "STRICT",

    "distribution_accounting":
        "SEPARATE_ECONOMIC_RECEIVABLE",

    "distribution_settlement_sessions":
        None,

    "terminal_settlement_sessions":
        None,

    "receivables_spendable_before_settlement":
        False,

    "target_budget":
        "AVAILABLE_CASH_PLUS_TRADABLE_HOLDINGS",

    "cash_interest":
        "ZERO_BASELINE",

    "broker_execution":
        False
}

print("\n===== ENGINE POLICY =====")

print(
    json.dumps(
        ENGINE_POLICY43K8B,
        indent=2
    )
)

# ============================================================
# 3. PREPARE HISTORICAL ENGINE INPUTS
# ============================================================

ENGINE_DATES43K8B = pd.DatetimeIndex(
    EXECUTION_DATES43K7B
)

ENGINE_SIGNALS43K8B = pd.DatetimeIndex(
    SIGNAL_DATES43K7B
)

ENGINE_ASSETS43K8B = pd.Index(
    RAW_OPEN43K6B.columns
)

assert len(ENGINE_DATES43K8B) == 2766
assert len(ENGINE_ASSETS43K8B) == 782

assert (
    ENGINE_SIGNALS43K8B
    < ENGINE_DATES43K8B
).all()

def accounting_array43K8B(name):

    frame = ACCOUNTING_INPUTS43K8[name]

    assert frame.columns.equals(
        ENGINE_ASSETS43K8B
    )

    return frame.loc[
        ENGINE_DATES43K8B
    ].to_numpy(dtype=float)

ENGINE_TERMINAL_EVENTS43K8B = {}

numeric_assets43K8B = pd.Index(

    pd.to_numeric(
        ENGINE_ASSETS43K8B,
        errors="raise"
    ).astype(int)
)

for record in TERMINAL_ANCHORS43K8.to_dict(
    orient="records"
):

    event_date = pd.Timestamp(
        record["Event Date"]
    )

    if event_date not in ENGINE_DATES43K8B:
        continue

    asset_index = numeric_assets43K8B.get_loc(
        int(record["PERMNO"])
    )

    ENGINE_TERMINAL_EVENTS43K8B.setdefault(

        event_date,

        []

    ).append({

        "asset":
            int(asset_index),

        "reference_date":
            pd.Timestamp(
                record["Reference Date"]
            ),

        "reference_price":
            abs(float(
                record["Reference Price"]
            )),

        "return":
            float(
                record["Observed Terminal Return"]
            )
    })

assert sum(

    len(events)

    for events in ENGINE_TERMINAL_EVENTS43K8B.values()

) == 157

ENGINE_INPUTS43K8B = {

    "dates":
        ENGINE_DATES43K8B,

    "assets":
        ENGINE_ASSETS43K8B,

    "open":
        accounting_array43K8B("Raw Open"),

    "close":
        accounting_array43K8B("Raw Close"),

    "overnight":
        accounting_array43K8B(
            "Overnight Capital Gross"
        ),

    "intraday":
        accounting_array43K8B(
            "Intraday Capital Gross"
        ),

    "distribution":
        accounting_array43K8B(
            "Distribution Economic Residual"
        ),

    "member_previous":

        MEMBERSHIP43K6C.loc[
            ENGINE_SIGNALS43K8B
        ].to_numpy(dtype=bool),

    "events":
        ENGINE_TERMINAL_EVENTS43K8B
}

for key in [

    "open",
    "close",
    "overnight",
    "intraday",
    "distribution",
    "member_previous"

]:

    assert ENGINE_INPUTS43K8B[key].shape == (
        2766, 782
    )

print("\n===== HISTORICAL ENGINE INPUTS =====")

print("Execution sessions: 2766")
print("Historical securities: 782")
print("Research-period terminal events: 157")
print("Input alignment: PASS")

# ============================================================
# 4. EXPLICIT UNRESOLVED ACCOUNTING EXCEPTION
# ============================================================

class UnresolvedAccounting43K8B(RuntimeError):

    pass

# ============================================================
# 5. EXPANDED SIMULATION ENGINE
# ============================================================

def simulate43K8B(

    data,

    targets,

    frequency=10,

    initial_cash=5000.0,

    fee_rate=.0001,

    slip_rate=.0005,

    missing_terminal_policy="STRICT",

    distribution_settlement_lag=None,

    terminal_settlement_lag=None,

    schedule_offset=0
):

    dates = pd.DatetimeIndex(
        data["dates"]
    )

    assets = pd.Index(
        data["assets"]
    )

    targets = np.asarray(
        targets,
        dtype=np.float64
    )

    n_dates = len(dates)
    n_assets = len(assets)

    assert targets.shape == (
        n_dates,
        n_assets
    )

    assert n_dates > 0
    assert frequency >= 1
    assert initial_cash > 0

    assert 0 <= fee_rate < .10
    assert 0 <= slip_rate < .10

    assert np.isfinite(targets).all()
    assert (targets >= 0).all()

    assert (
        targets.sum(axis=1)
        <= 1.0 + 1e-9
    ).all()

    for lag in [

        distribution_settlement_lag,

        terminal_settlement_lag

    ]:

        assert (

            lag is None

            or

            (
                isinstance(lag, int)
                and lag >= 1
            )
        )

    missing_terminal_scenarios = {

        "STRICT":
            None,

        "ZERO_RECOVERY":
            -1.0,

        "PARTIAL_30":
            -.30,

        "FULL_RECOVERY":
            0.0
    }

    assert missing_terminal_policy in (
        missing_terminal_scenarios
    )

    cash = float(initial_cash)

    holdings = np.zeros(
        n_assets,
        dtype=float
    )

    last_mark_date = np.full(

        n_assets,

        np.datetime64("NaT"),

        dtype="datetime64[ns]"
    )

    last_raw_close = np.full(

        n_assets,

        np.nan
    )

    permanently_terminal = np.zeros(

        n_assets,

        dtype=bool
    )

    receivables = []

    rows = []

    previous_equity = float(
        initial_cash
    )

    def receivable_value(kind=None):

        return float(sum(

            item["amount"]

            for item in receivables

            if kind is None
            or item["kind"] == kind
        ))

    def add_receivable(
        index,
        amount,
        kind,
        lag
    ):

        assert np.isfinite(amount)

        if abs(amount) <= 1e-12:
            return

        due = (

            None

            if lag is None

            else index + lag
        )

        receivables.append({

            "amount":
                float(amount),

            "kind":
                kind,

            "due":
                due
        })

    # ========================================================
    # DAILY PORTFOLIO SIMULATION
    # ========================================================

    for i, date in enumerate(dates):

        open_prices = data["open"][i]

        close_prices = data["close"][i]

        overnight = data["overnight"][i]

        intraday = data["intraday"][i]

        distributions = data[
            "distribution"
        ][i]

        previous_membership = data[
            "member_previous"
        ][i].astype(bool)

        # ----------------------------------------------------
        # A. Settle only previously recognized receivables.
        # ----------------------------------------------------

        unsettled = []
        settlement_today = 0.0

        for item in receivables:

            if (

                item["due"] is not None

                and

                item["due"] <= i
            ):

                settlement_today += item[
                    "amount"
                ]

            else:

                unsettled.append(item)

        receivables = unsettled

        cash += settlement_today

        assert cash >= -1e-7

        prior_holdings = holdings.copy()

        prior_held = prior_holdings > 1e-10

        valid_open = (

            np.isfinite(open_prices)

            &

            (open_prices > 0)
        )

        valid_close = (

            np.isfinite(close_prices)

            &

            (close_prices > 0)
        )

        opening_held = (

            prior_held

            & valid_open
        )

        # ----------------------------------------------------
        # B. Apply ordinary overnight movement.
        # ----------------------------------------------------

        invalid_overnight = (

            opening_held

            &

            (

                ~np.isfinite(overnight)

                |

                (overnight <= 0)
            )
        )

        if invalid_overnight.any():

            affected = assets[
                invalid_overnight
            ].tolist()

            raise UnresolvedAccounting43K8B(

                f"{date.date()} | "

                f"Unresolved overnight valuation | "

                f"{affected}"
            )

        holdings[opening_held] *= (
            overnight[opening_held]
        )

        overnight_pnl = float(

            holdings.sum()

            - prior_holdings.sum()
        )

        opening_equity = (

            cash

            + holdings.sum()

            + receivable_value()
        )

        assert np.isclose(

            opening_equity,

            previous_equity + overnight_pnl,

            atol=1e-7,

            rtol=1e-10
        )

        # Missing opens are not fabricated.
        # Existing holdings with no open remain inaccessible.

        blocked_holdings = (

            (holdings > 1e-10)

            & ~valid_open
        )

        # ----------------------------------------------------
        # C. Determine scheduled rebalancing.
        # ----------------------------------------------------

        scheduled = (

            (i + schedule_offset)

            % frequency == 0
        )

        target = targets[i].copy()

        assert not np.any(

            (target > 1e-10)

            & ~previous_membership
        )

        blocked_targets = int(

            (

                (target > 1e-10)

                & ~valid_open

            ).sum()

        ) if scheduled else 0

        target[~valid_open] = 0.0

        # A terminated security cannot be purchased again.

        target[permanently_terminal] = 0.0

        forced_exit_mask = (

            (holdings > 1e-10)

            & ~previous_membership

            & valid_open
        )

        target[forced_exit_mask] = 0.0

        orders = 0
        fees = 0.0
        slippage = 0.0
        traded = 0.0

        # ----------------------------------------------------
        # D. Execute using the original order engine.
        # ----------------------------------------------------

        if scheduled:

            tradable_holdings = holdings.copy()

            tradable_holdings[
                blocked_holdings
            ] = 0.0

            # Dollar-valued positions represented with
            # unit execution price. Fees and slippage
            # remain proportional to original notional.

            result = execute38(

                cash,

                tradable_holdings,

                np.ones(
                    n_assets,
                    dtype=float
                ),

                target,

                fee_rate,

                slip_rate
            )

            cash = float(
                result["cash"]
            )

            holdings[~blocked_holdings] = (

                result["quantity"][
                    ~blocked_holdings
                ]
            )

            orders += int(
                result["orders"]
            )

            fees += float(
                result["fees"]
            )

            slippage += float(
                result["slippage"]
            )

            traded += float(
                result["traded"]
            )

        # ----------------------------------------------------
        # E. Forced membership exits outside scheduled dates.
        # ----------------------------------------------------

        elif forced_exit_mask.any():

            sell_reference = holdings[
                forced_exit_mask
            ].copy()

            sell_gross = (

                sell_reference

                * (1 - slip_rate)
            )

            sell_fees = (

                sell_gross

                * fee_rate
            )

            cash += float(

                (

                    sell_gross

                    - sell_fees

                ).sum()
            )

            fees += float(
                sell_fees.sum()
            )

            slippage += float(

                (

                    sell_reference

                    - sell_gross

                ).sum()
            )

            traded += float(
                sell_reference.sum()
            )

            orders += int(
                forced_exit_mask.sum()
            )

            holdings[
                forced_exit_mask
            ] = 0.0

        post_trade_equity = (

            cash

            + holdings.sum()

            + receivable_value()
        )

        assert np.isclose(

            opening_equity - post_trade_equity,

            fees + slippage,

            atol=1e-7,

            rtol=1e-10
        )

        assert cash >= -1e-7

        assert (
            holdings >= -1e-10
        ).all()

        # ----------------------------------------------------
        # F. Apply ordinary intraday movement.
        # ----------------------------------------------------

        current_held = holdings > 1e-10

        ordinary_held = (

            current_held

            & valid_open
        )

        invalid_intraday = (

            ordinary_held

            &

            (

                ~valid_close

                |

                ~np.isfinite(intraday)

                |

                (intraday <= 0)
            )
        )

        if invalid_intraday.any():

            affected = assets[
                invalid_intraday
            ].tolist()

            raise UnresolvedAccounting43K8B(

                f"{date.date()} | "

                f"Unresolved intraday valuation | "

                f"{affected}"
            )

        before_intraday = float(
            holdings.sum()
        )

        holdings[ordinary_held] *= (
            intraday[ordinary_held]
        )

        intraday_pnl = (

            float(holdings.sum())

            - before_intraday
        )

        # ----------------------------------------------------
        # G. Economic distribution entitlement.
        # ----------------------------------------------------

        # Prior-close holders receive the residual.
        # New opening buyers do not receive prior entitlement.

        entitled = (

            prior_held

            & np.isfinite(distributions)
        )

        distribution_today = float(

            np.dot(

                prior_holdings[entitled],

                distributions[entitled]
            )
        )

        add_receivable(

            i,

            distribution_today,

            "DISTRIBUTION",

            distribution_settlement_lag
        )

        # ----------------------------------------------------
        # H. Process terminal events at session close.
        # ----------------------------------------------------

        terminal_events_today = 0

        terminal_recovery_today = 0.0

        terminal_pnl = 0.0

        missing_terminal_scenarios_used = 0

        for event in data["events"].get(
            date,
            []
        ):

            j = event["asset"]

            assert not permanently_terminal[j]

            permanently_terminal[j] = True

            if holdings[j] <= 1e-10:
                continue

            if valid_open[j]:

                raise UnresolvedAccounting43K8B(

                    f"{date.date()} | "

                    "Terminal event with tradable open"
                )

            reference_date = np.datetime64(

                event["reference_date"],

                "ns"
            )

            # Do not invent a bridge over an unverified
            # reference date or a missing last mark.

            if (

                last_mark_date[j]
                != reference_date

                or

                not np.isfinite(
                    last_raw_close[j]
                )

                or

                last_raw_close[j] <= 0
            ):

                raise UnresolvedAccounting43K8B(

                    f"{date.date()} | "

                    f"Terminal reference requires "

                    f"additional bridge | {assets[j]}"
                )

            observed_return = event[
                "return"
            ]

            if not np.isfinite(
                observed_return
            ):

                scenario_return = (

                    missing_terminal_scenarios[
                        missing_terminal_policy
                    ]
                )

                if scenario_return is None:

                    raise UnresolvedAccounting43K8B(

                        f"{date.date()} | "

                        f"Missing terminal return | "

                        f"{assets[j]}"
                    )

                observed_return = (
                    scenario_return
                )

                missing_terminal_scenarios_used += 1

            assert observed_return >= -1

            assert event[
                "reference_price"
            ] > 0

            reference_value = (

                holdings[j]

                *

                event["reference_price"]

                /

                last_raw_close[j]
            )

            recovery = (

                reference_value

                * (1 + observed_return)
            )

            assert np.isfinite(recovery)
            assert recovery >= 0

            terminal_pnl += (

                recovery

                - holdings[j]
            )

            holdings[j] = 0.0

            add_receivable(

                i,

                recovery,

                "TERMINAL",

                terminal_settlement_lag
            )

            terminal_events_today += 1

            terminal_recovery_today += recovery

        # ----------------------------------------------------
        # I. Reject unresolved positions at the close.
        # ----------------------------------------------------

        unresolved_held = (

            (holdings > 1e-10)

            &

            (

                ~valid_open

                |

                ~valid_close
            )
        )

        if unresolved_held.any():

            affected = assets[
                unresolved_held
            ].tolist()

            raise UnresolvedAccounting43K8B(

                f"{date.date()} | "

                f"Unresolved held position | "

                f"{affected}"
            )

        # Update the most recent known closing valuation.

        closing_held = holdings > 1e-10

        last_raw_close[closing_held] = (
            close_prices[closing_held]
        )

        last_mark_date[closing_held] = (

            np.datetime64(
                date,
                "ns"
            )
        )

        # ----------------------------------------------------
        # J. Portfolio accounting reconciliation.
        # ----------------------------------------------------

        distribution_receivable = (

            receivable_value(
                "DISTRIBUTION"
            )
        )

        terminal_receivable = (

            receivable_value(
                "TERMINAL"
            )
        )

        invested = float(
            holdings.sum()
        )

        equity = (

            cash

            + invested

            + distribution_receivable

            + terminal_receivable
        )

        expected_equity = (

            previous_equity

            + overnight_pnl

            - fees

            - slippage

            + intraday_pnl

            + distribution_today

            + terminal_pnl
        )

        assert np.isclose(

            equity,

            expected_equity,

            atol=1e-7,

            rtol=1e-10

        ), (

            date,

            equity,

            expected_equity
        )

        assert equity >= -1e-7

        assert cash >= -1e-7

        daily_return = (

            equity / previous_equity - 1

            if previous_equity > 0

            else np.nan
        )

        rows.append({

            "Date":
                date,

            "Equity":
                equity,

            "Cash":
                cash,

            "Invested":
                invested,

            "Distribution Receivable":
                distribution_receivable,

            "Terminal Receivable":
                terminal_receivable,

            "Total Receivables":
                (
                    distribution_receivable
                    + terminal_receivable
                ),

            "Daily Return":
                daily_return,

            "Exposure":

                invested / equity

                if equity > 0

                else np.nan,

            "Positions":
                int(closing_held.sum()),

            "Orders":
                orders,

            "Fees":
                fees,

            "Slippage":
                slippage,

            "Traded Notional":
                traded,

            "Turnover":

                traded / opening_equity

                if opening_equity > 0

                else np.nan,

            "Scheduled Rebalance":
                bool(scheduled),

            "Blocked Targets":
                blocked_targets,

            "Forced Exits":
                int(forced_exit_mask.sum()),

            "Terminal Events":
                terminal_events_today,

            "Terminal Economic Recovery":
                terminal_recovery_today,

            "Distribution Economic Residual":
                distribution_today,

            "Settled Receivables":
                settlement_today,

            "Missing Terminal Scenarios Used":
                missing_terminal_scenarios_used,

            "Accounting Error":
                equity - expected_equity
        })

        previous_equity = equity

    result = pd.DataFrame(
        rows
    ).set_index("Date")

    assert len(result) == n_dates

    return result

# ============================================================
# 6. HISTORICAL STRATEGY WRAPPER
# ============================================================

def simulate_strategy43K8B(

    strategy,

    frequency=10,

    initial_cash=5000.0,

    cost_multiplier=1.0,

    missing_terminal_policy="STRICT",

    distribution_settlement_lag=None,

    terminal_settlement_lag=None
):

    assert strategy in TARGETS43K7B

    assert cost_multiplier >= 0

    target = TARGETS43K7B[strategy]

    assert target.index.equals(
        ENGINE_SIGNALS43K8B
    )

    assert target.columns.equals(
        ENGINE_ASSETS43K8B
    )

    return simulate43K8B(

        ENGINE_INPUTS43K8B,

        target.to_numpy(
            dtype=float
        ),

        frequency=frequency,

        initial_cash=initial_cash,

        fee_rate=FEE38 * cost_multiplier,

        slip_rate=SLIPPAGE38 * cost_multiplier,

        missing_terminal_policy=missing_terminal_policy,

        distribution_settlement_lag=distribution_settlement_lag,

        terminal_settlement_lag=terminal_settlement_lag
    )

print("\nExpanded simulation functions: CONSTRUCTED")

# ============================================================
# 7. SYNTHETIC TEST DATA
# ============================================================

def synthetic_data43K8B(
    sessions=3,
    securities=2
):

    dates = pd.bdate_range(

        "2020-01-02",

        periods=sessions
    )

    shape = (
        sessions,
        securities
    )

    return {

        "dates":
            dates,

        "assets":
            pd.Index(
                range(securities)
            ),

        "open":
            np.full(shape, 10.0),

        "close":
            np.full(shape, 10.0),

        "overnight":
            np.ones(shape),

        "intraday":
            np.ones(shape),

        "distribution":
            np.zeros(shape),

        "member_previous":
            np.ones(shape, dtype=bool),

        "events":
            {}
    }

test_rows43K8B = []

def record_test43K8B(
    name,
    passed
):

    passed = bool(passed)

    test_rows43K8B.append({

        "Test":
            name,

        "Passed":
            passed
    })

    assert passed, name

# ============================================================
# 8. ORIGINAL ENGINE EQUIVALENCE TEST
# ============================================================

test_quantity43K8B = np.array([
    10.0, 20.0, 0.0
])

test_prices43K8B = np.array([
    17.0, 23.0, 31.0
])

test_target43K8B = np.array([
    .30, .20, .15
])

original_execution43K8B = execute38(

    1000.0,

    test_quantity43K8B,

    test_prices43K8B,

    test_target43K8B,

    FEE38,

    SLIPPAGE38
)

dollar_execution43K8B = execute38(

    1000.0,

    test_quantity43K8B
    * test_prices43K8B,

    np.ones(3),

    test_target43K8B,

    FEE38,

    SLIPPAGE38
)

np.testing.assert_allclose(

    original_execution43K8B["quantity"]

    * test_prices43K8B,

    dollar_execution43K8B["quantity"],

    rtol=0,

    atol=1e-9
)

for key in [

    "cash",

    "fees",

    "slippage",

    "traded",

    "equity_after"
]:

    np.testing.assert_allclose(

        original_execution43K8B[key],

        dollar_execution43K8B[key],

        rtol=0,

        atol=1e-9
    )

record_test43K8B(

    "ORIGINAL_EXECUTION_EQUIVALENCE",

    True
)

# ============================================================
# 9. ORDINARY MARK-TO-MARKET TEST
# ============================================================

data = synthetic_data43K8B()

data["overnight"][1, 0] = 1.10

data["intraday"][1, 0] = 1.05

target = np.zeros((3, 2))
target[0, 0] = .50

curve = simulate43K8B(

    data,

    target,

    frequency=10,

    initial_cash=1000,

    fee_rate=0,

    slip_rate=0
)

record_test43K8B(

    "ORDINARY_PRICE_MOVEMENT",

    np.isclose(

        curve["Equity"].iloc[-1],

        1077.50
    )
)

# ============================================================
# 10. DISTRIBUTION ENTITLEMENT TEST
# ============================================================

data = synthetic_data43K8B()

data["overnight"][1] = .98

data["distribution"][1] = .02

target = np.zeros((3, 2))

target[0, 0] = .50

target[1:, 1] = .50

curve = simulate43K8B(

    data,

    target,

    frequency=1,

    initial_cash=1000,

    fee_rate=0,

    slip_rate=0
)

record_test43K8B(

    "PRIOR_HOLDER_DISTRIBUTION_ENTITLEMENT",

    np.isclose(

        curve["Distribution Receivable"].iloc[1],

        10.0
    )
)

record_test43K8B(

    "NO_DOUBLE_DISTRIBUTION_FOR_NEW_BUYER",

    np.isclose(

        curve["Equity"].iloc[1],

        1000.0
    )
)

# ============================================================
# 11. TERMINAL EVENT TEST DATA
# ============================================================

def terminal_test_data43K8B(
    terminal_return=-.30,
    reference_price=10.0
):

    data = synthetic_data43K8B()

    data["open"][1:, 0] = np.nan

    data["close"][1:, 0] = np.nan

    data["overnight"][1:, 0] = np.nan

    data["intraday"][1:, 0] = np.nan

    data["distribution"][1:, 0] = np.nan

    data["member_previous"][2:, 0] = False

    data["events"] = {

        data["dates"][1]: [

            {

                "asset":
                    0,

                "reference_date":
                    data["dates"][0],

                "reference_price":
                    reference_price,

                "return":
                    terminal_return
            }
        ]
    }

    target = np.zeros((3, 2))

    target[0, 0] = .50

    target[2, 1] = 1.00

    return data, target

# ============================================================
# 12. TERMINAL LOSS AND CASH SEPARATION
# ============================================================

data, target = terminal_test_data43K8B()

curve = simulate43K8B(

    data,

    target,

    frequency=1,

    initial_cash=1000,

    fee_rate=0,

    slip_rate=0
)

record_test43K8B(

    "TERMINAL_OBSERVED_RETURN",

    np.isclose(

        curve["Equity"].iloc[1],

        850.0
    )
)

record_test43K8B(

    "TERMINAL_RECEIVABLE_SEPARATION",

    np.isclose(

        curve["Terminal Receivable"].iloc[1],

        350.0
    )
)

record_test43K8B(

    "NONSPENDABLE_TERMINAL_CAPITAL",

    np.isclose(

        curve["Invested"].iloc[2],

        500.0
    )
)

record_test43K8B(

    "NO_RECOGNIZED_TERMINAL_DOUBLE_COUNT",

    curve["Terminal Events"].sum() == 1
)

# ============================================================
# 13. ALTERNATIVE TERMINAL ANCHOR
# ============================================================

data, target = terminal_test_data43K8B(

    terminal_return=-.50,

    reference_price=9.8
)

curve = simulate43K8B(

    data,

    target,

    frequency=1,

    initial_cash=1000,

    fee_rate=0,

    slip_rate=0
)

record_test43K8B(

    "ALTERNATIVE_REFERENCE_PRICE",

    np.isclose(

        curve["Terminal Receivable"].iloc[1],

        245.0
    )
)

# ============================================================
# 14. EXPLICIT SETTLEMENT SENSITIVITY SCENARIO
# ============================================================

data, target = terminal_test_data43K8B()

curve = simulate43K8B(

    data,

    target,

    frequency=1,

    initial_cash=1000,

    fee_rate=0,

    slip_rate=0,

    terminal_settlement_lag=1
)

record_test43K8B(

    "PREDECLARED_DELAYED_SETTLEMENT",

    np.isclose(

        curve["Settled Receivables"].iloc[2],

        350.0
    )
)

record_test43K8B(

    "SETTLED_TERMINAL_CAPITAL_AVAILABLE",

    np.isclose(

        curve["Invested"].iloc[2],

        850.0
    )
)

# ============================================================
# 15. MISSING TERMINAL RETURN STRICT REJECTION
# ============================================================

data, target = terminal_test_data43K8B(

    terminal_return=np.nan
)

strict_rejected = False

try:

    simulate43K8B(

        data,

        target,

        frequency=1,

        initial_cash=1000,

        fee_rate=0,

        slip_rate=0,

        missing_terminal_policy="STRICT"
    )

except UnresolvedAccounting43K8B as error:

    strict_rejected = (
        "Missing terminal return" in str(error)
    )

record_test43K8B(

    "MISSING_TERMINAL_RETURN_REJECTED",

    strict_rejected
)

# Explicit sensitivity only, not observed historical data.

curve = simulate43K8B(

    data,

    target,

    frequency=1,

    initial_cash=1000,

    fee_rate=0,

    slip_rate=0,

    missing_terminal_policy="ZERO_RECOVERY"
)

record_test43K8B(

    "ZERO_RECOVERY_SENSITIVITY",

    np.isclose(

        curve["Equity"].iloc[-1],

        500.0
    )

    and

    curve[
        "Missing Terminal Scenarios Used"
    ].sum() == 1
)

# ============================================================
# 16. UNRESOLVED ORDINARY PRICE LINK TEST
# ============================================================

data = synthetic_data43K8B()

data["overnight"][1, 0] = np.nan

target = np.zeros((3, 2))

target[0, 0] = .50

unresolved_rejected = False

try:

    simulate43K8B(

        data,

        target,

        frequency=10,

        initial_cash=1000,

        fee_rate=0,

        slip_rate=0
    )

except UnresolvedAccounting43K8B as error:

    unresolved_rejected = (

        "Unresolved overnight valuation"

        in str(error)
    )

record_test43K8B(

    "UNRESOLVED_PRICE_LINK_REJECTED",

    unresolved_rejected
)

# ============================================================
# 17. MISSING TARGET OPEN TEST
# ============================================================

data = synthetic_data43K8B()

data["open"][0, 0] = np.nan

target = np.zeros((3, 2))

target[0, 0] = .50

curve = simulate43K8B(

    data,

    target,

    frequency=10,

    initial_cash=1000,

    fee_rate=0,

    slip_rate=0
)

record_test43K8B(

    "MISSING_OPEN_TARGET_NOT_FILLED",

    curve["Orders"].sum() == 0

    and

    curve["Blocked Targets"].sum() == 1

    and

    np.isclose(

        curve["Equity"].iloc[-1],

        1000.0
    )
)

# ============================================================
# 18. MEMBERSHIP EXIT TEST
# ============================================================

data = synthetic_data43K8B()

data["member_previous"][1:, 0] = False

target = np.zeros((3, 2))

target[0, 0] = .50

curve = simulate43K8B(

    data,

    target,

    frequency=10,

    initial_cash=1000,

    fee_rate=0,

    slip_rate=0
)

record_test43K8B(

    "FORCED_MEMBERSHIP_EXIT",

    curve["Forced Exits"].sum() == 1

    and

    np.isclose(

        curve["Invested"].iloc[-1],

        0.0
    )
)

# ============================================================
# 19. REBALANCING FREQUENCY CONTROLS
# ============================================================

frequency_rows43K8B = []

for frequency in [

    1, 3, 5, 10, 21

]:

    data = synthetic_data43K8B(
        sessions=42
    )

    target = np.zeros((42, 2))

    target[:, 0] = .50

    curve = simulate43K8B(

        data,

        target,

        frequency=frequency,

        initial_cash=1000,

        fee_rate=0,

        slip_rate=0
    )

    expected = len(
        range(0, 42, frequency)
    )

    actual = int(

        curve["Scheduled Rebalance"].sum()
    )

    assert actual == expected

    frequency_rows43K8B.append({

        "Frequency":
            frequency,

        "Synthetic Sessions":
            42,

        "Expected Rebalances":
            expected,

        "Actual Rebalances":
            actual,

        "Historical Rebalances":

            len(

                range(
                    0,
                    2766,
                    frequency
                )
            ),

        "Status":
            "PASS"
    })

    record_test43K8B(

        f"FREQUENCY_{frequency}_SESSIONS",

        actual == expected
    )

FREQUENCY_CONTROLS43K8B = pd.DataFrame(

    frequency_rows43K8B
)

print("\n===== REBALANCING FREQUENCY CONTROLS =====")

print(

    FREQUENCY_CONTROLS43K8B.to_string(
        index=False
    )
)

# ============================================================
# 20. PREFIX INVARIANCE CONTROL
# ============================================================

data = synthetic_data43K8B(
    sessions=12
)

data["overnight"][:, 0] = 1.01

target = np.zeros((12, 2))

target[:, 0] = .50

full_curve = simulate43K8B(

    data,

    target,

    frequency=3,

    initial_cash=1000,

    fee_rate=FEE38,

    slip_rate=SLIPPAGE38
)

prefix_data = {

    key:

        value[:6].copy()

        if key in [

            "open",

            "close",

            "overnight",

            "intraday",

            "distribution",

            "member_previous"
        ]

        else

        value[:6]

        if key == "dates"

        else value

    for key, value in data.items()
}

prefix_curve = simulate43K8B(

    prefix_data,

    target[:6],

    frequency=3,

    initial_cash=1000,

    fee_rate=FEE38,

    slip_rate=SLIPPAGE38
)

pd.testing.assert_frame_equal(

    full_curve.iloc[:6],

    prefix_curve,

    check_exact=True
)

record_test43K8B(

    "ENGINE_PREFIX_INVARIANCE",

    True
)

# ============================================================
# 21. FINAL UNIT TEST RECONCILIATION
# ============================================================

ENGINE_TESTS43K8B = pd.DataFrame(

    test_rows43K8B
)

assert ENGINE_TESTS43K8B[
    "Passed"
].all()

print("\n===== EXPANDED ENGINE UNIT TESTS =====")

print(

    ENGINE_TESTS43K8B.to_string(
        index=False
    )
)

print(

    "\nEngine tests passed:",

    int(

        ENGINE_TESTS43K8B[
            "Passed"
        ].sum()
    ),

    "/",

    len(ENGINE_TESTS43K8B)
)

# ============================================================
# 22. HISTORICAL BASELINE SCHEDULE RECONCILIATION
# ============================================================

baseline_schedule43K8B = (

    np.arange(
        len(ENGINE_DATES43K8B)
    )

    % 10 == 0
)

assert np.array_equal(

    baseline_schedule43K8B,

    EXECUTION_SCHEDULE43K7C[
        "Scheduled Rebalance"
    ].to_numpy(dtype=bool)
)

assert baseline_schedule43K8B.sum() == 277

print("\nOriginal 10-session schedule: PASS")

# ============================================================
# 23. ORIGINAL RESEARCH INTEGRITY
# ============================================================

assert len(TARGETS43K7B) == 119
assert len(UNIVERSE43C) == 119

assert len(CURVES43G) == 119
assert len(RETURNS43C) == 627

integrity43J5()

gc.collect()

print("Original execution engine unchanged: PASS")
print("Original research integrity: PASS")

# ============================================================
# 24. FINAL SUMMARY
# ============================================================

summary43K8B = {

    "status":
        "EXPANDED_ENGINE_SYNTHETIC_PASS",

    "historical_securities":
        782,

    "historical_execution_sessions":
        2766,

    "expanded_strategies_available":
        119,

    "original_order_engine_reused":
        True,

    "original_execution_equivalence_passed":
        True,

    "engine_tests_passed":

        int(

            ENGINE_TESTS43K8B[
                "Passed"
            ].sum()
        ),

    "engine_tests_total":
        len(ENGINE_TESTS43K8B),

    "frequency_controls_passed":
        len(FREQUENCY_CONTROLS43K8B),

    "supported_test_frequencies":
        [1, 3, 5, 10, 21],

    "original_frequency":
        10,

    "original_scheduled_rebalances":
        277,

    "ordinary_price_accounting_implemented":
        True,

    "terminal_reference_accounting_implemented":
        True,

    "distribution_receivable_accounting_implemented":
        True,

    "terminal_receivable_accounting_implemented":
        True,

    "missing_price_rejection_implemented":
        True,

    "missing_terminal_rejection_implemented":
        True,

    "forced_membership_exit_implemented":
        True,

    "missing_open_target_skip_implemented":
        True,

    "prefix_invariance_passed":
        True,

    "terminal_engine_synthetic_integration_passed":
        True,

    "historical_terminal_engine_integration_verified":
        False,

    "actual_distribution_payment_timing_verified":
        False,

    "actual_terminal_settlement_timing_verified":
        False,

    "alternative_date_bridges_fully_verified":
        False,

    "default_immediate_settlement_assumed":
        False,

    "historical_full_portfolio_backtests":
        0,

    "original_engine_modified":
        False,

    "original_strategy_targets_modified":
        False,

    "original_research_integrity_passed":
        True,

    "survivorship_bias_removed":
        False,

    "raw_wrds_data_copied":
        False,

    "derived_wrds_tables_copied":
        False,

    "new_strategy_designs":
        0,

    "production_approved":
        False,

    "broker_execution":
        False,

    "next_research_stage":
        "43K.8C",

    "elapsed_seconds":

        round(

            time.perf_counter()

            - started43K8B,

            2
        )
}

print("\n===== FINAL CELL 43K.8B SUMMARY =====")

print(

    json.dumps(

        summary43K8B,

        indent=2
    )
)

print("\nExpanded execution engine: CONSTRUCTED")
print("Synthetic execution tests: PASS")
print("Original execution equivalence: PASS")
print("Rebalancing frequency controls: PASS")
print("Original research preserved: PASS")
print("Automatic checkpoint: AWAITING POST-EXECUTION")
print("Next research stage: 43K.8C")
print("Broker orders submitted: 0")
print("CELL 43K.8B: COMPLETE")