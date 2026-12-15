
# ============================================================
# CELL 43B - EXECUTION AND TRANSACTION COST STRESS TESTING
# ============================================================

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import time
import json
import hashlib
import inspect

from pathlib import Path
from datetime import datetime, timezone

started43B = time.perf_counter()

print("=" * 70)
print("STOCK V4 - EXECUTION AND TRANSACTION COST STRESS")
print("=" * 70)

# ------------------------------------------------------------
# 1. Runtime verification
# ------------------------------------------------------------

assert summary43A["status"] == "PASS"
assert summary43A2["status"] == "PASS"

assert len(TARGETS43) == 45
assert len(REFERENCE_CURVES43) == 180
assert len(BASELINE_REPORT43) == 540

assert len(REPORT41) == 7936
assert len(REPORT42) == 1404
assert len(CURVES42) == 468

assert FREQUENCY39 == 10

ORIGINAL_STOCK_CAP43B = STOCK_CAP38

ORIGINAL_ENGINE_HASH43B = hashlib.sha256(
    inspect.getsource(backtest38).encode()
).hexdigest()

ORIGINAL_EXECUTION_HASH43B = hashlib.sha256(
    inspect.getsource(execute38).encode()
).hexdigest()

print("Runtime availability: PASS")
print("Preflight recovery: PASS")
print("Original execution engine: AVAILABLE")
print("Broker execution: DISABLED")

# ------------------------------------------------------------
# 2. Create separate stress research directory
# ------------------------------------------------------------

OUT43B = (

    OUT43

    / "execution_stress"

    / datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S"
    )
)

OUT43B.mkdir(
    parents=True,
    exist_ok=False
)

STRESS_CURVE_DIR43B = (
    OUT43B / "stress_curves"
)

STRESS_CURVE_DIR43B.mkdir()

# ------------------------------------------------------------
# 3. Define unique stress scenarios
# ------------------------------------------------------------

SCENARIOS43B = {}

def add_scenario43B(
    name,
    category,
    cost,
    delay,
    frequency
):

    configuration = (

        int(cost),

        int(delay),

        int(frequency)
    )

    assert configuration not in [

        (
            row["Cost Multiplier"],
            row["Additional Delay"],
            row["Frequency"]
        )

        for row in SCENARIOS43B.values()
    ]

    SCENARIOS43B[name] = {

        "Category": category,

        "Cost Multiplier": int(cost),

        "Additional Delay": int(delay),

        "Frequency": int(frequency)
    }


add_scenario43B(
    "BASELINE",
    "BASELINE",
    1, 0, 10
)

# Transaction cost sensitivity.

for cost in [2, 3, 5, 10]:

    add_scenario43B(

        f"COST_{cost}X",

        "COST",

        cost, 0, 10
    )

# Additional execution delay.
# Delay zero already executes next session open.

for delay in [1, 2, 3]:

    add_scenario43B(

        f"DELAY_{delay}",

        "DELAY",

        1, delay, 10
    )

# Rebalancing sensitivity.

for frequency in [5, 15, 20]:

    add_scenario43B(

        f"FREQUENCY_{frequency}",

        "FREQUENCY",

        1, 0, frequency
    )

# Combined adverse scenarios.

add_scenario43B(
    "COMBINED_MODERATE",
    "COMBINED",
    2, 1, 10
)

add_scenario43B(
    "COMBINED_HIGH",
    "COMBINED",
    3, 2, 10
)

add_scenario43B(
    "COMBINED_SEVERE",
    "COMBINED",
    5, 3, 10
)

add_scenario43B(
    "COMBINED_FAST",
    "COMBINED",
    3, 1, 5
)

add_scenario43B(
    "COMBINED_SLOW",
    "COMBINED",
    5, 2, 20
)

assert len(SCENARIOS43B) == 16

SCENARIO_REPORT43B = pd.DataFrame([

    {
        "Scenario": name,
        **configuration
    }

    for name, configuration
    in SCENARIOS43B.items()
])

SCENARIO_REPORT43B[
    "Approx Round Trip Cost %"
] = (

    2

    * (FEE38 + SLIPPAGE38)

    * SCENARIO_REPORT43B["Cost Multiplier"]

    * 100
)

print("\n===== STRESS SCENARIOS =====")

print(
    SCENARIO_REPORT43B.to_string(
        index=False
    )
)

SCENARIO_REPORT43B.to_csv(

    OUT43B / "scenario_configurations.csv",

    index=False
)

# ------------------------------------------------------------
# 4. Construct delayed targets
# ------------------------------------------------------------

# Original engine already shifts targets by one session.
#
# Additional delay:
# 0 = signal at close, next session open
# 1 = signal at close, second session open
# 2 = signal at close, third session open
# 3 = signal at close, fourth session open
#
# Current eligibility remains mandatory.
# Removed allocations remain in cash.
# Missing historical signals remain in cash.

def delayed_targets43B(
    target,
    delay
):

    assert delay in [0, 1, 2, 3]

    if delay == 0:

        return target.copy(deep=True)

    aligned = target.reindex(
        C38.index
    ).fillna(0.0)

    eligibility = E38.reindex(

        index=aligned.index,

        columns=aligned.columns

    ).fillna(False).astype(bool)

    delayed = aligned.shift(

        delay,

        fill_value=0.0
    )

    # Filter using information available
    # at the latest close before execution.

    delayed = delayed.where(
        eligibility,
        0.0
    )

    return delayed.reindex(
        target.index
    )


DELAYED_TARGETS43B = {}

DELAY_AUDIT43B = []

delay_checks43B = 0

for name, target in TARGETS43.items():

    for delay in [0, 1, 2, 3]:

        delayed = delayed_targets43B(

            target,

            delay
        )

        values = delayed.to_numpy(
            dtype=np.float64
        )

        assert np.isfinite(values).all()

        assert (
            values >= -1e-10
        ).all()

        assert (
            values <= CAPS43[name] + 1e-10
        ).all()

        assert (
            values.sum(axis=1)
            <= 1.0 + 1e-10
        ).all()

        positions = (
            values > 1e-10
        ).sum(axis=1)

        assert (
            positions <= POSITION_LIMITS43[name]
        ).all()

        eligibility = E38.reindex(

            index=delayed.index,

            columns=delayed.columns

        ).fillna(False).astype(bool)

        assert not (

            (delayed > 1e-10)

            & ~eligibility

        ).any().any()

        for sector in set(SECTOR38.values()):

            symbols = [

                symbol

                for symbol in delayed.columns

                if SECTOR38[symbol] == sector
            ]

            if symbols:

                assert (

                    delayed[symbols].sum(axis=1)

                    <= 0.30 + 1e-10

                ).all()

        if delay == 0:

            pd.testing.assert_frame_equal(

                delayed,

                target
            )

        else:

            raw_delayed = target.reindex(

                C38.index

            ).fillna(0.0).shift(

                delay,

                fill_value=0.0

            ).reindex(target.index)

            assert (

                delayed.to_numpy()

                <= raw_delayed.to_numpy() + 1e-10

            ).all()

        DELAYED_TARGETS43B[
            (name, delay)
        ] = delayed

        delay_checks43B += len(delayed)

        DELAY_AUDIT43B.append({

            "Strategy": name,

            "Additional Delay": delay,

            "Average Target Exposure %":

                float(
                    values.sum(axis=1).mean()
                    * 100
                ),

            "Maximum Positions":
                int(positions.max()),

            "Maximum Stock Weight %":
                float(values.max() * 100)
        })

assert len(DELAYED_TARGETS43B) == 180

DELAY_REPORT43B = pd.DataFrame(
    DELAY_AUDIT43B
)

print("\n===== DELAYED TARGET AUDIT =====")

print("Delayed target matrices:", len(DELAYED_TARGETS43B))
print("Allocation checks:", delay_checks43B)
print("Eligibility checks: PASS")
print("Position limits: PASS")
print("Stock and sector caps: PASS")
print("No leverage: PASS")

# ------------------------------------------------------------
# 5. Validate delay timing using historical prefixes
# ------------------------------------------------------------

prefix_checks43B = 0

for name, target in TARGETS43.items():

    for delay in [1, 2, 3]:

        full = DELAYED_TARGETS43B[
            (name, delay)
        ]

        for cutoff in [

            "2017-12-29",

            "2020-12-31",

            "2023-12-29",

            "2025-12-31"
        ]:

            prefix = delayed_targets43B(

                target.loc[:cutoff],

                delay
            )

            pd.testing.assert_frame_equal(

                prefix,

                full.loc[:cutoff]
            )

            prefix_checks43B += 1

assert prefix_checks43B == 540

print("Delay prefix tests:", prefix_checks43B)
print("Delay transformation future isolation: PASS")

# ------------------------------------------------------------
# 6. Preserve original execution engine
# ------------------------------------------------------------

# Use the existing backtest38 and execute38.
# Only change permitted scenario inputs.
# Restore the original global cap after every run.

def stress_backtest43B(

    target,

    start,

    end,

    stock_cap,

    frequency,

    cost_multiplier
):

    global STOCK_CAP38

    original_cap = STOCK_CAP38

    try:

        STOCK_CAP38 = stock_cap

        curve = backtest38(

            target,

            start,

            end,

            frequency,

            cost_multiplier=cost_multiplier
        )

    finally:

        STOCK_CAP38 = original_cap

    return curve


# ------------------------------------------------------------
# 7. Validate stress wrapper against baseline
# ------------------------------------------------------------

print("\n===== STRESS ENGINE RECONCILIATION =====")

wrapper_checks43B = 0

for name in TARGETS43:

    for period, bounds in PERIODS38.items():

        start, end = bounds

        reproduced = stress_backtest43B(

            DELAYED_TARGETS43B[(name, 0)],

            start,

            end,

            CAPS43[name],

            10,

            1
        )

        reference = REFERENCE_CURVES43[
            (name, period)
        ]

        pd.testing.assert_frame_equal(

            reproduced,

            reference,

            check_exact=True
        )

        wrapper_checks43B += 1

assert wrapper_checks43B == 180

assert STOCK_CAP38 == ORIGINAL_STOCK_CAP43B

print("Exact baseline reconciliations:", wrapper_checks43B)
print("Maximum numerical difference: 0.0")
print("Stress wrapper validation: PASS")

# ------------------------------------------------------------
# 8. Prepare benchmark reference metrics
# ------------------------------------------------------------

BENCHMARK_METRICS43B = {}

for symbol in ["SPY", "QQQ"]:

    for period in PERIODS38:

        curve = BENCHMARK_CURVES38[
            (symbol, period)
        ]

        growth = growth_factors41D(

            curve.index,

            RATE_POLICIES41["CASH_ZERO"]
        )

        adjusted = cash_overlay_fast41D(

            curve,

            growth
        )

        BENCHMARK_METRICS43B[
            (symbol, period)
        ] = overlay_metrics41(
            adjusted
        )

print("Benchmark references:", len(BENCHMARK_METRICS43B))

# ------------------------------------------------------------
# 9. Define risk-free-adjusted Sharpe
# ------------------------------------------------------------

# Conventional Sharpe remains unchanged.
# Additional Sharpe subtracts the lagged historical
# Treasury yield accrued between trading sessions.

def risk_free_sharpe43B(curve):

    equity = curve["Equity"].to_numpy(
        dtype=np.float64
    )

    previous = np.concatenate([

        [CAPITAL43],

        equity[:-1]
    ])

    returns = equity / previous - 1

    growth = growth_factors41D(

        curve.index,

        RATE_POLICIES41["TREASURY_100"]
    )

    risk_free_returns = growth - 1.0

    excess = returns - risk_free_returns

    volatility = np.std(
        excess,
        ddof=1
    )

    if volatility <= 1e-12:

        return np.nan

    return float(

        np.mean(excess)

        / volatility

        * np.sqrt(252)
    )

# ------------------------------------------------------------
# 10. Define curve integrity checks
# ------------------------------------------------------------

def validate_curve43B(
    curve,
    name,
    scenario
):

    assert curve.index.is_unique

    assert curve.index.is_monotonic_increasing

    numeric = curve.select_dtypes(
        include=[np.number]
    )

    assert np.isfinite(
        numeric.to_numpy()
    ).all()

    assert (
        curve["Equity"] > 0
    ).all()

    assert (
        curve["Cash"] >= -1e-7
    ).all()

    assert (
        curve["Invested"] >= -1e-7
    ).all()

    assert (
        curve["Exposure"] <= 1.0 + 1e-8
    ).all()

    assert (
        curve["Fees"] >= 0
    ).all()

    assert (
        curve["Slippage"] >= 0
    ).all()

    assert (
        curve["Orders"] >= 0
    ).all()

    assert (

        curve["Positions"]

        <= POSITION_LIMITS43[name]

    ).all(), (
        f"Position limit failure: {name} | {scenario}"
    )

    np.testing.assert_allclose(

        curve["Cash"] + curve["Invested"],

        curve["Equity"],

        rtol=1e-10,

        atol=1e-7
    )

    return len(curve)

# ------------------------------------------------------------
# 11. Run all stress scenarios
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("STARTING FULL STRESS SIMULATIONS")
print("=" * 70)

RESULTS43B = []

CURVES43B = {}

execution_runs43B = 0

baseline_reused43B = 0

curve_checks43B = 0

simulation_start43B = time.perf_counter()

total_runs43B = (

    len(TARGETS43)

    * len(PERIODS38)

    * len(SCENARIOS43B)
)

completed_runs43B = 0

for number, name in enumerate(

    TARGETS43,

    start=1
):

    candidate_results = []

    candidate_curves = []

    for scenario, config in (
        SCENARIOS43B.items()
    ):

        cost = config["Cost Multiplier"]

        delay = config["Additional Delay"]

        frequency = config["Frequency"]

        target = DELAYED_TARGETS43B[
            (name, delay)
        ]

        for period, bounds in PERIODS38.items():

            start, end = bounds

            if scenario == "BASELINE":

                curve = REFERENCE_CURVES43[
                    (name, period)
                ].copy(deep=True)

                baseline_reused43B += 1

            else:

                curve = stress_backtest43B(

                    target,

                    start,

                    end,

                    CAPS43[name],

                    frequency,

                    cost
                )

                execution_runs43B += 1

            curve_checks43B += validate_curve43B(

                curve,

                name,

                scenario
            )

            CURVES43B[
                (name, scenario, period)
            ] = curve

            # Preserve complete base curves.
            # Cash overlays can be reconstructed.

            saved_curve = curve.copy()

            saved_curve["Scenario"] = scenario

            saved_curve["Period"] = period

            candidate_curves.append(

                saved_curve.reset_index()
            )

            trading_costs = float(

                curve["Fees"].sum()

                + curve["Slippage"].sum()
            )

            for policy in CASH_POLICIES43:

                growth = GROWTH43[
                    (policy, period)
                ]

                adjusted = cash_overlay_fast41D(

                    curve,

                    growth
                )

                metrics = overlay_metrics41(
                    adjusted
                )

                spy = BENCHMARK_METRICS43B[
                    ("SPY", period)
                ]

                qqq = BENCHMARK_METRICS43B[
                    ("QQQ", period)
                ]

                row = {

                    "Strategy": name,

                    "Scenario": scenario,

                    "Period": period,

                    "Cash Policy": policy,

                    "Stock Cap": CAPS43[name],

                    "Position Limit":
                        POSITION_LIMITS43[name],

                    **config,

                    "Trading Costs":
                        trading_costs,

                    "Orders":
                        int(curve["Orders"].sum()),

                    "Annual Turnover %":

                        float(
                            curve["Turnover"].mean()
                            * 252 * 100
                        ),

                    "Average Positions":

                        float(
                            curve["Positions"].mean()
                        ),

                    "Risk Free Adjusted Sharpe":

                        risk_free_sharpe43B(
                            adjusted
                        ),

                    "Excess SPY Annual %":

                        metrics["Annual Return %"]

                        - spy["Annual Return %"],

                    "Excess QQQ Annual %":

                        metrics["Annual Return %"]

                        - qqq["Annual Return %"],

                    **metrics
                }

                RESULTS43B.append(row)

                candidate_results.append(row)

            completed_runs43B += 1

    # Save each completed candidate separately.
    # This preserves progress if Colab disconnects.

    pd.DataFrame(

        candidate_results

    ).to_parquet(

        STRESS_CURVE_DIR43B
        / f"{name}_results.parquet",

        index=False
    )

    pd.concat(

        candidate_curves,

        ignore_index=True

    ).to_parquet(

        STRESS_CURVE_DIR43B
        / f"{name}_curves.parquet",

        index=False
    )

    elapsed = (

        time.perf_counter()

        - simulation_start43B
    )

    remaining = (

        elapsed / completed_runs43B

        * (total_runs43B - completed_runs43B)
    )

    print(

        f"{number:02d}/{len(TARGETS43)} | "

        f"{name} | "

        f"{completed_runs43B}/{total_runs43B} | "

        f"Elapsed: {elapsed/60:.2f} min | "

        f"Remaining estimate: {remaining/60:.2f} min"
    )

assert execution_runs43B == 2700

assert baseline_reused43B == 180

assert completed_runs43B == 2880

assert len(CURVES43B) == 2880

assert len(RESULTS43B) == 8640

REPORT43B = pd.DataFrame(
    RESULTS43B
)

print("\n===== SIMULATION COMPLETION =====")

print("New execution backtests:", execution_runs43B)
print("Reused baseline curves:", baseline_reused43B)
print("Total execution scenarios:", completed_runs43B)
print("Cash policy evaluations:", len(REPORT43B))
print("Daily curve integrity checks:", curve_checks43B)

# ------------------------------------------------------------
# 12. Apply research qualification standards
# ------------------------------------------------------------

REPORT43B["Profitable"] = (

    REPORT43B["Final Equity"]

    > CAPITAL43
)

REPORT43B["Drawdown Within 15%"] = (

    REPORT43B["Maximum Drawdown %"]

    >= -15
)

REPORT43B["Sharpe Above 1.25"] = (

    REPORT43B["Sharpe"]

    >= 1.25
)

REPORT43B["Research Target Pass"] = (

    (REPORT43B["Annual Return %"] >= 15)

    & REPORT43B["Drawdown Within 15%"]

    & REPORT43B["Sharpe Above 1.25"]

    & (REPORT43B["Excess SPY Annual %"] > 0)

    & (REPORT43B["Excess QQQ Annual %"] > 0)
)

# ------------------------------------------------------------
# 13. Reconcile baseline results
# ------------------------------------------------------------

baseline43B = REPORT43B.loc[

    REPORT43B["Scenario"] == "BASELINE"

].copy()

baseline_check43B = baseline43B.merge(

    BASELINE_REPORT43,

    on=[

        "Strategy",

        "Period",

        "Cash Policy"
    ],

    suffixes=("_Stress", "_Original"),

    validate="one_to_one"
)

assert len(baseline_check43B) == 540

for metric in [

    "Final Equity",

    "Annual Return %",

    "Maximum Drawdown %",

    "Sharpe",

    "Interest Earned",

    "Trading Costs"
]:

    np.testing.assert_allclose(

        baseline_check43B[
            f"{metric}_Stress"
        ],

        baseline_check43B[
            f"{metric}_Original"
        ],

        rtol=1e-10,

        atol=1e-7
    )

print("\nBaseline metric reconciliations: 540/540")
print("Baseline accounting: PASS")

# ------------------------------------------------------------
# 14. Measure deterioration against baseline
# ------------------------------------------------------------

comparison_columns43B = [

    "Strategy",

    "Period",

    "Cash Policy",

    "Annual Return %",

    "Maximum Drawdown %",

    "Sharpe",

    "Final Equity",

    "Trading Costs"
]

baseline_lookup43B = baseline43B[
    comparison_columns43B
].rename(

    columns={

        metric: f"Baseline {metric}"

        for metric in comparison_columns43B[3:]
    }
)

REPORT43B = REPORT43B.merge(

    baseline_lookup43B,

    on=[

        "Strategy",

        "Period",

        "Cash Policy"
    ],

    validate="many_to_one"
)

for metric in comparison_columns43B[3:]:

    REPORT43B[
        f"Change {metric}"
    ] = (

        REPORT43B[metric]

        - REPORT43B[
            f"Baseline {metric}"
        ]
    )

# ------------------------------------------------------------
# 15. Summarize recent stress performance
# ------------------------------------------------------------

RECENT_STRESS43B = REPORT43B.loc[

    (REPORT43B["Period"] == RECENT43)

    & (
        REPORT43B["Cash Policy"]
        == "TREASURY_NET25"
    )

].copy()

SCENARIO_SUMMARY43B = (

    RECENT_STRESS43B.groupby(

        ["Scenario", "Category"],

        as_index=False

    ).agg(

        Mean_Annual_Return=(
            "Annual Return %", "mean"
        ),

        Mean_Sharpe=(
            "Sharpe", "mean"
        ),

        Mean_Risk_Free_Sharpe=(
            "Risk Free Adjusted Sharpe", "mean"
        ),

        Mean_Drawdown=(
            "Maximum Drawdown %", "mean"
        ),

        Mean_Return_Change=(
            "Change Annual Return %", "mean"
        ),

        Mean_Sharpe_Change=(
            "Change Sharpe", "mean"
        ),

        Mean_Trading_Costs=(
            "Trading Costs", "mean"
        ),

        Profitable_Strategies=(
            "Profitable", "sum"
        ),

        Qualified_Strategies=(
            "Research Target Pass", "sum"
        )
    )
)

scenario_order43B = {

    name: i

    for i, name in enumerate(
        SCENARIOS43B
    )
}

SCENARIO_SUMMARY43B[
    "Order"
] = SCENARIO_SUMMARY43B[
    "Scenario"
].map(scenario_order43B)

SCENARIO_SUMMARY43B = (

    SCENARIO_SUMMARY43B.sort_values(
        "Order"
    ).drop(columns="Order")
)

print("\n===== RECENT STRESS SCENARIO SUMMARY =====")

print(

    SCENARIO_SUMMARY43B.round(4)

    .to_string(index=False)
)

# ------------------------------------------------------------
# 16. Transaction cost survival
# ------------------------------------------------------------

cost_names43B = [

    "BASELINE",

    "COST_2X",

    "COST_3X",

    "COST_5X",

    "COST_10X"
]

COST_REPORT43B = REPORT43B.loc[

    REPORT43B["Scenario"].isin(
        cost_names43B
    )
].copy()

COST_SURVIVAL43B = (

    COST_REPORT43B.groupby(

        [

            "Strategy",

            "Cash Policy",

            "Cost Multiplier"
        ],

        as_index=False

    ).agg(

        Profitable_Periods=(
            "Profitable", "sum"
        ),

        Qualified_Periods=(
            "Research Target Pass", "sum"
        ),

        Mean_Annual_Return=(
            "Annual Return %", "mean"
        ),

        Worst_Annual_Return=(
            "Annual Return %", "min"
        ),

        Mean_Sharpe=(
            "Sharpe", "mean"
        ),

        Worst_Sharpe=(
            "Sharpe", "min"
        ),

        Worst_Drawdown=(
            "Maximum Drawdown %", "min"
        ),

        Mean_Trading_Costs=(
            "Trading Costs", "mean"
        )
    )
)

print("\n===== 5X AND 10X COST SURVIVAL =====")

for multiplier in [5, 10]:

    for policy in CASH_POLICIES43:

        subset = COST_SURVIVAL43B.loc[

            (
                COST_SURVIVAL43B["Cost Multiplier"]
                == multiplier
            )

            & (
                COST_SURVIVAL43B["Cash Policy"]
                == policy
            )
        ]

        survivors = int(

            (
                subset["Profitable_Periods"] == 4
            ).sum()
        )

        print(

            f"{multiplier}X | {policy} | "

            f"Profitable all periods: "

            f"{survivors}/{len(TARGETS43)}"
        )

# ------------------------------------------------------------
# 17. Delay sensitivity
# ------------------------------------------------------------

DELAY_SENSITIVITY43B = REPORT43B.loc[

    REPORT43B["Scenario"].isin([

        "BASELINE",

        "DELAY_1",

        "DELAY_2",

        "DELAY_3"
    ])
].copy()

DELAY_SUMMARY43B = (

    DELAY_SENSITIVITY43B.groupby(

        [

            "Additional Delay",

            "Period",

            "Cash Policy"
        ],

        as_index=False

    ).agg(

        Mean_Annual_Return=(
            "Annual Return %", "mean"
        ),

        Mean_Sharpe=(
            "Sharpe", "mean"
        ),

        Mean_Return_Change=(
            "Change Annual Return %", "mean"
        ),

        Mean_Sharpe_Change=(
            "Change Sharpe", "mean"
        ),

        Profitable_Strategies=(
            "Profitable", "sum"
        ),

        Qualified_Strategies=(
            "Research Target Pass", "sum"
        )
    )
)

print("\n===== RECENT EXECUTION DELAY SENSITIVITY =====")

print(

    DELAY_SUMMARY43B.loc[

        (DELAY_SUMMARY43B["Period"] == RECENT43)

        & (
            DELAY_SUMMARY43B["Cash Policy"]
            == "TREASURY_NET25"
        )

    ].round(4).to_string(index=False)
)

# ------------------------------------------------------------
# 18. Rebalancing frequency sensitivity
# ------------------------------------------------------------

FREQUENCY_SENSITIVITY43B = REPORT43B.loc[

    REPORT43B["Scenario"].isin([

        "BASELINE",

        "FREQUENCY_5",

        "FREQUENCY_15",

        "FREQUENCY_20"
    ])
].copy()

FREQUENCY_SUMMARY43B = (

    FREQUENCY_SENSITIVITY43B.groupby(

        [

            "Frequency",

            "Period",

            "Cash Policy"
        ],

        as_index=False

    ).agg(

        Mean_Annual_Return=(
            "Annual Return %", "mean"
        ),

        Mean_Sharpe=(
            "Sharpe", "mean"
        ),

        Mean_Drawdown=(
            "Maximum Drawdown %", "mean"
        ),

        Mean_Trading_Costs=(
            "Trading Costs", "mean"
        ),

        Mean_Annual_Turnover=(
            "Annual Turnover %", "mean"
        ),

        Qualified_Strategies=(
            "Research Target Pass", "sum"
        )
    )
)

print("\n===== RECENT REBALANCING SENSITIVITY =====")

print(

    FREQUENCY_SUMMARY43B.loc[

        (FREQUENCY_SUMMARY43B["Period"] == RECENT43)

        & (
            FREQUENCY_SUMMARY43B["Cash Policy"]
            == "TREASURY_NET25"
        )

    ].round(4).to_string(index=False)
)

# ------------------------------------------------------------
# 19. Cross-scenario robustness ranking
# ------------------------------------------------------------

ROBUSTNESS43B = (

    REPORT43B.groupby(

        ["Strategy", "Cash Policy"],

        as_index=False

    ).agg(

        Total_Evaluations=(
            "Scenario", "size"
        ),

        Profitable_Evaluations=(
            "Profitable", "sum"
        ),

        Qualified_Evaluations=(
            "Research Target Pass", "sum"
        ),

        Drawdown_Within_15_Evaluations=(
            "Drawdown Within 15%", "sum"
        ),

        Mean_Annual_Return=(
            "Annual Return %", "mean"
        ),

        Worst_Annual_Return=(
            "Annual Return %", "min"
        ),

        Mean_Sharpe=(
            "Sharpe", "mean"
        ),

        Worst_Sharpe=(
            "Sharpe", "min"
        ),

        Mean_Risk_Free_Sharpe=(
            "Risk Free Adjusted Sharpe", "mean"
        ),

        Worst_Drawdown=(
            "Maximum Drawdown %", "min"
        ),

        Mean_Trading_Costs=(
            "Trading Costs", "mean"
        )
    )
)

assert (

    ROBUSTNESS43B["Total_Evaluations"]

    == 64

).all()

ROBUSTNESS43B[
    "Profitable Evaluation %"
] = (

    ROBUSTNESS43B["Profitable_Evaluations"]

    / ROBUSTNESS43B["Total_Evaluations"]

    * 100
)

ROBUSTNESS43B[
    "Qualified Evaluation %"
] = (

    ROBUSTNESS43B["Qualified_Evaluations"]

    / ROBUSTNESS43B["Total_Evaluations"]

    * 100
)

ROBUSTNESS43B = ROBUSTNESS43B.sort_values(

    [

        "Profitable_Evaluations",

        "Worst_Sharpe",

        "Qualified_Evaluations",

        "Mean_Sharpe"
    ],

    ascending=False
)

print("\n===== CROSS-SCENARIO ROBUSTNESS LEADERS =====")

print(

    ROBUSTNESS43B.loc[

        ROBUSTNESS43B["Cash Policy"]
        == "TREASURY_NET25"

    ].head(20).round(4).to_string(index=False)
)

print("\n===== ZERO-INTEREST ROBUSTNESS LEADERS =====")

print(

    ROBUSTNESS43B.loc[

        ROBUSTNESS43B["Cash Policy"]
        == "CASH_ZERO"

    ].head(15).round(4).to_string(index=False)
)

# ------------------------------------------------------------
# 20. Combined adverse scenario survival
# ------------------------------------------------------------

COMBINED_REPORT43B = REPORT43B.loc[

    REPORT43B["Category"] == "COMBINED"

].copy()

COMBINED_SURVIVAL43B = (

    COMBINED_REPORT43B.groupby(

        ["Strategy", "Cash Policy"],

        as_index=False

    ).agg(

        Total_Evaluations=(
            "Scenario", "size"
        ),

        Profitable_Evaluations=(
            "Profitable", "sum"
        ),

        Qualified_Evaluations=(
            "Research Target Pass", "sum"
        ),

        Mean_Annual_Return=(
            "Annual Return %", "mean"
        ),

        Worst_Annual_Return=(
            "Annual Return %", "min"
        ),

        Mean_Sharpe=(
            "Sharpe", "mean"
        ),

        Worst_Sharpe=(
            "Sharpe", "min"
        ),

        Worst_Drawdown=(
            "Maximum Drawdown %", "min"
        )
    )
)

assert (

    COMBINED_SURVIVAL43B["Total_Evaluations"]

    == 20

).all()

COMBINED_SURVIVAL43B = (

    COMBINED_SURVIVAL43B.sort_values(

        [

            "Profitable_Evaluations",

            "Worst_Sharpe",

            "Mean_Sharpe"
        ],

        ascending=False
    )
)

print("\n===== COMBINED ADVERSE SCENARIO LEADERS =====")

print(

    COMBINED_SURVIVAL43B.loc[

        COMBINED_SURVIVAL43B["Cash Policy"]

        == "CASH_ZERO"

    ].head(15).round(4).to_string(index=False)
)

# ------------------------------------------------------------
# 21. Build preliminary survival qualification
# ------------------------------------------------------------

SURVIVAL_RESULTS43B = []

for name in TARGETS43:

    subset = REPORT43B.loc[

        REPORT43B["Strategy"] == name
    ]

    zero_baseline = subset.loc[

        (subset["Scenario"] == "BASELINE")

        & (subset["Cash Policy"] == "CASH_ZERO")
    ]

    zero_cost5 = subset.loc[

        (subset["Scenario"] == "COST_5X")

        & (subset["Cash Policy"] == "CASH_ZERO")
    ]

    zero_cost10 = subset.loc[

        (subset["Scenario"] == "COST_10X")

        & (subset["Cash Policy"] == "CASH_ZERO")
    ]

    zero_severe = subset.loc[

        (subset["Scenario"] == "COMBINED_SEVERE")

        & (subset["Cash Policy"] == "CASH_ZERO")
    ]

    recent_baseline = subset.loc[

        (subset["Scenario"] == "BASELINE")

        & (subset["Period"] == RECENT43)

        & (
            subset["Cash Policy"]
            == "TREASURY_NET25"
        )
    ].iloc[0]

    assert len(zero_baseline) == 4
    assert len(zero_cost5) == 4
    assert len(zero_cost10) == 4
    assert len(zero_severe) == 4

    profitable_zero = int(
        zero_baseline["Profitable"].sum()
    )

    profitable_cost5 = int(
        zero_cost5["Profitable"].sum()
    )

    profitable_cost10 = int(
        zero_cost10["Profitable"].sum()
    )

    profitable_severe = int(
        zero_severe["Profitable"].sum()
    )

    SURVIVAL_RESULTS43B.append({

        "Strategy": name,

        "Recent Baseline Qualified":

            bool(
                recent_baseline["Research Target Pass"]
            ),

        "Zero Interest Profitable Periods":
            profitable_zero,

        "5X Cost Zero Interest Profitable Periods":
            profitable_cost5,

        "10X Cost Zero Interest Profitable Periods":
            profitable_cost10,

        "Severe Zero Interest Profitable Periods":
            profitable_severe,

        "Worst 5X Zero Interest Annual Return %":

            float(
                zero_cost5["Annual Return %"].min()
            ),

        "Worst Severe Zero Interest Drawdown %":

            float(
                zero_severe[
                    "Maximum Drawdown %"
                ].min()
            ),

        "Preliminary Stress Pass":

            bool(

                recent_baseline[
                    "Research Target Pass"
                ]

                and profitable_zero == 4

                and profitable_cost5 == 4
            )
    })

SURVIVAL_REPORT43B = pd.DataFrame(
    SURVIVAL_RESULTS43B
)

SURVIVAL_REPORT43B = (

    SURVIVAL_REPORT43B.sort_values(

        [

            "Preliminary Stress Pass",

            "Severe Zero Interest Profitable Periods",

            "10X Cost Zero Interest Profitable Periods",

            "Worst 5X Zero Interest Annual Return %"
        ],

        ascending=False
    )
)

print("\n===== PRELIMINARY STRESS QUALIFICATION =====")

print(

    SURVIVAL_REPORT43B.round(4)

    .to_string(index=False)
)

# ------------------------------------------------------------
# 22. Save all research reports
# ------------------------------------------------------------

print("\n===== SAVING STRESS RESEARCH =====")

reports43B = {

    "stress_results":
        REPORT43B,

    "scenario_summary":
        SCENARIO_SUMMARY43B,

    "delayed_target_audit":
        DELAY_REPORT43B,

    "cost_survival":
        COST_SURVIVAL43B,

    "delay_sensitivity":
        DELAY_SUMMARY43B,

    "frequency_sensitivity":
        FREQUENCY_SUMMARY43B,

    "cross_scenario_robustness":
        ROBUSTNESS43B,

    "combined_adverse_survival":
        COMBINED_SURVIVAL43B,

    "preliminary_stress_qualification":
        SURVIVAL_REPORT43B
}

for filename, frame in reports43B.items():

    frame.to_csv(

        OUT43B / f"{filename}.csv",

        index=False
    )

REPORT43B.to_parquet(

    OUT43B / "stress_results.parquet",

    index=False
)

# ------------------------------------------------------------
# 23. Chart: cost sensitivity
# ------------------------------------------------------------

plot_cost43B = COST_REPORT43B.loc[

    (COST_REPORT43B["Period"] == RECENT43)

    & (
        COST_REPORT43B["Cash Policy"]
        == "TREASURY_NET25"
    )

].groupby(

    "Cost Multiplier"

)["Annual Return %"].agg(

    ["mean", "median", "min", "max"]
)

plt.figure(figsize=(11, 6))

plt.plot(

    plot_cost43B.index,

    plot_cost43B["mean"],

    marker="o",

    label="Mean annual return"
)

plt.plot(

    plot_cost43B.index,

    plot_cost43B["median"],

    marker="s",

    label="Median annual return"
)

plt.fill_between(

    plot_cost43B.index,

    plot_cost43B["min"],

    plot_cost43B["max"],

    alpha=0.15,

    label="Candidate range"
)

plt.axhline(
    0,
    linestyle="--",
    linewidth=1
)

plt.axhline(
    15,
    linestyle=":",
    label="15% research target"
)

plt.xticks([1, 2, 3, 5, 10])

plt.xlabel("Transaction cost multiplier")

plt.ylabel("Annual return (%)")

plt.title(
    "Stock V4 - Recent Transaction Cost Sensitivity"
)

plt.legend()

plt.grid(alpha=0.2)

plt.tight_layout()

plt.savefig(

    OUT43B / "cost_sensitivity.png",

    dpi=160
)

plt.show()

plt.close()

# ------------------------------------------------------------
# 24. Chart: execution delay sensitivity
# ------------------------------------------------------------

plot_delay43B = DELAY_SUMMARY43B.loc[

    (DELAY_SUMMARY43B["Period"] == RECENT43)

    & (
        DELAY_SUMMARY43B["Cash Policy"]
        == "TREASURY_NET25"
    )

].sort_values("Additional Delay")

plt.figure(figsize=(10, 5))

plt.plot(

    plot_delay43B["Additional Delay"],

    plot_delay43B["Mean_Sharpe"],

    marker="o",

    linewidth=2
)

plt.axhline(

    1.25,

    linestyle="--",

    label="Sharpe target"
)

plt.xticks([0, 1, 2, 3])

plt.xlabel("Additional signal delay (sessions)")

plt.ylabel("Mean Sharpe ratio")

plt.title(
    "Stock V4 - Execution Delay Sensitivity"
)

plt.grid(alpha=0.2)

plt.legend()

plt.tight_layout()

plt.savefig(

    OUT43B / "delay_sensitivity.png",

    dpi=160
)

plt.show()

plt.close()

# ------------------------------------------------------------
# 25. Chart: rebalancing sensitivity
# ------------------------------------------------------------

plot_frequency43B = FREQUENCY_SUMMARY43B.loc[

    (FREQUENCY_SUMMARY43B["Period"] == RECENT43)

    & (
        FREQUENCY_SUMMARY43B["Cash Policy"]
        == "TREASURY_NET25"
    )

].sort_values("Frequency")

plt.figure(figsize=(10, 5))

plt.bar(

    plot_frequency43B["Frequency"].astype(str),

    plot_frequency43B["Mean_Annual_Return"]
)

plt.axhline(

    15,

    linestyle="--",

    label="Annual return target"
)

plt.xlabel("Rebalance interval (trading sessions)")

plt.ylabel("Mean annual return (%)")

plt.title(
    "Stock V4 - Rebalancing Frequency Sensitivity"
)

plt.legend()

plt.grid(
    axis="y",
    alpha=0.2
)

plt.tight_layout()

plt.savefig(

    OUT43B / "frequency_sensitivity.png",

    dpi=160
)

plt.show()

plt.close()

# ------------------------------------------------------------
# 26. Chart: strategy stress survival
# ------------------------------------------------------------

plot_survival43B = ROBUSTNESS43B.loc[

    ROBUSTNESS43B["Cash Policy"] == "CASH_ZERO"

].head(15).sort_values(

    "Worst_Sharpe"
)

plt.figure(figsize=(12, 8))

plt.barh(

    plot_survival43B["Strategy"],

    plot_survival43B["Worst_Sharpe"]
)

plt.axvline(

    1.25,

    linestyle="--",

    label="Sharpe target"
)

plt.axvline(
    0,
    linewidth=1
)

plt.xlabel("Worst Sharpe across stress scenarios")

plt.title(
    "Stock V4 - Zero Interest Stress Resilience"
)

plt.legend()

plt.tight_layout()

plt.savefig(

    OUT43B / "stress_resilience.png",

    dpi=160
)

plt.show()

plt.close()

# ------------------------------------------------------------
# 27. Verify original research integrity
# ------------------------------------------------------------

assert STOCK_CAP38 == ORIGINAL_STOCK_CAP43B

assert hashlib.sha256(

    inspect.getsource(backtest38).encode()

).hexdigest() == ORIGINAL_ENGINE_HASH43B

assert hashlib.sha256(

    inspect.getsource(execute38).encode()

).hexdigest() == ORIGINAL_EXECUTION_HASH43B

assert len(REPORT41) == 7936

assert len(REPORT42) == 1404

assert len(CURVES42) == 468

assert len(TARGETS43) == 45

assert len(REFERENCE_CURVES43) == 180

assert len(REPORT43B) == 8640

# Verify saved candidate results.

saved_rows43B = 0

saved_curves43B = 0

for name in TARGETS43:

    saved = pd.read_parquet(

        STRESS_CURVE_DIR43B

        / f"{name}_results.parquet"
    )

    assert len(saved) == 192

    saved_rows43B += len(saved)

    saved_curve = pd.read_parquet(

        STRESS_CURVE_DIR43B

        / f"{name}_curves.parquet"
    )

    assert len(

        saved_curve[

            ["Scenario", "Period"]

        ].drop_duplicates()

    ) == 64

    saved_curves43B += 64

assert saved_rows43B == 8640

assert saved_curves43B == 2880

print("\nOriginal execution engine unchanged: PASS")
print("Original stock cap restored: PASS")
print("Saved candidate results: PASS")
print("Saved execution curves: PASS")

# ------------------------------------------------------------
# 28. Final summary
# ------------------------------------------------------------

summary43B = {

    "status": "PASS",

    "candidate_strategies":
        len(TARGETS43),

    "stress_configurations":
        len(SCENARIOS43B),

    "new_execution_backtests":
        execution_runs43B,

    "baseline_curves_reused":
        baseline_reused43B,

    "wrapper_reconciliation_backtests":
        wrapper_checks43B,

    "total_execution_scenarios":
        completed_runs43B,

    "cash_policy_evaluations":
        len(REPORT43B),

    "profitable_evaluations":

        int(
            REPORT43B["Profitable"].sum()
        ),

    "qualified_evaluations":

        int(
            REPORT43B["Research Target Pass"].sum()
        ),

    "profitable_evaluation_percent":

        float(
            REPORT43B["Profitable"].mean()
            * 100
        ),

    "delay_allocation_checks":
        delay_checks43B,

    "delay_prefix_checks":
        prefix_checks43B,

    "daily_curve_integrity_checks":
        curve_checks43B,

    "baseline_metric_reconciliations":
        len(baseline_check43B),

    "preliminary_stress_pass_candidates":

        int(
            SURVIVAL_REPORT43B[
                "Preliminary Stress Pass"
            ].sum()
        ),

    "5x_zero_interest_all_period_survivors":

        int(

            (

                SURVIVAL_REPORT43B[
                    "5X Cost Zero Interest Profitable Periods"
                ]

                == 4

            ).sum()
        ),

    "10x_zero_interest_all_period_survivors":

        int(

            (

                SURVIVAL_REPORT43B[
                    "10X Cost Zero Interest Profitable Periods"
                ]

                == 4

            ).sum()
        ),

    "severe_zero_interest_all_period_survivors":

        int(

            (

                SURVIVAL_REPORT43B[
                    "Severe Zero Interest Profitable Periods"
                ]

                == 4

            ).sum()
        ),

    "elapsed_minutes":

        (time.perf_counter() - started43B)
        / 60,

    "original_execution_engine_modified": False,

    "original_research_overwritten": False,

    "broker_execution": False
}

(
    OUT43B / "stress_summary.json"
).write_text(

    json.dumps(

        summary43B,

        indent=2
    )
)

# ------------------------------------------------------------
# 29. Save and verify SHA256 manifest
# ------------------------------------------------------------

manifest43B = {}

for path in sorted(OUT43B.rglob("*")):

    if path.is_file():

        manifest43B[

            str(path.relative_to(OUT43B))

        ] = hashlib.sha256(

            path.read_bytes()

        ).hexdigest()

(
    OUT43B / "sha256_manifest.json"
).write_text(

    json.dumps(

        manifest43B,

        indent=2
    )
)

for relative_path, expected in (
    manifest43B.items()
):

    assert hashlib.sha256(

        (OUT43B / relative_path).read_bytes()

    ).hexdigest() == expected

# ------------------------------------------------------------
# 30. Print final research summary
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("FINAL CELL 43B SUMMARY")
print("=" * 70)

for key, value in summary43B.items():

    if isinstance(value, float):

        value = round(value, 6)

    print(f"{key}: {value}")

print("Verified backup files:", len(manifest43B))

print("\nOriginal research preserved: YES")
print("Execution engine modified: NO")
print("Numerical tolerance relaxed: NO")
print("Leverage enabled: NO")
print("Broker orders submitted: 0")

print("\nReports saved:", OUT43B)

print("\nCELL 43B: COMPLETE")
