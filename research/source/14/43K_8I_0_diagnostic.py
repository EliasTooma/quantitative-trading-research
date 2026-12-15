# ============================================================
# STOCK V4 - CAPITAL DEPLOYMENT INVESTIGATION
# CELL 43K.8I.0
# ============================================================

import pandas as pd
import numpy as np
import json
import time

started43K8I0 = time.perf_counter()

print("STOCK V4 - CAPITAL DEPLOYMENT INVESTIGATION")
print("Broker execution: DISABLED")

# ============================================================
# 1. PREFLIGHT
# ============================================================

integrity43J5()

assert len(TARGETS43K7B) == 119
assert len(COMBINED_CURVES43K8G) == 595
assert len(R43K8H1) == 5355

assert review43K8H1["status"] == (
    "ACCOUNTING_RESULT_REVIEW_COMPLETE"
)

print("Original research integrity: PASS")
print("Historical strategies:", len(TARGETS43K7B))
print("Historical portfolios:", len(COMBINED_CURVES43K8G))
print("Accounting configurations:", len(R43K8H1))

# ============================================================
# 2. TARGET MATRIX INVENTORY
# ============================================================

print("\n===== TARGET MATRIX INVENTORY =====")

strategies43K8I0 = sorted(TARGETS43K7B)

sample_strategy43K8I0 = strategies43K8I0[0]

sample_target43K8I0 = TARGETS43K7B[
    sample_strategy43K8I0
]

print("Sample strategy:", sample_strategy43K8I0)
print("Target shape:", sample_target43K8I0.shape)
print("First signal:", sample_target43K8I0.index.min())
print("Last signal:", sample_target43K8I0.index.max())

print(
    "Execution sessions:",
    len(ENGINE_INPUTS43K8B["dates"])
)

print(
    "Historical assets:",
    len(ENGINE_INPUTS43K8B["assets"])
)

# ============================================================
# 3. INTENDED PORTFOLIO EXPOSURE
# ============================================================

print("\n===== INTENDED PORTFOLIO EXPOSURE =====")

target_rows43K8I0 = []

target_exposures43K8I0 = {}

for strategy in strategies43K8I0:

    target = TARGETS43K7B[strategy]

    assert target.index.equals(
        ENGINE_SIGNALS43K8B
    )

    assert target.columns.equals(
        ENGINE_ASSETS43K8B
    )

    weights = target.to_numpy(dtype=float)

    assert np.isfinite(weights).all()
    assert weights.min() >= -1e-9

    exposure = weights.sum(axis=1)

    positions = (weights > 1e-10).sum(axis=1)

    largest_weight = weights.max(axis=1)

    assert exposure.max() <= 1.000001

    target_exposures43K8I0[strategy] = exposure.copy()

    target_rows43K8I0.append({

        "Strategy": strategy,

        "Mean Target Exposure %":
            float(exposure.mean() * 100),

        "Median Target Exposure %":
            float(np.median(exposure) * 100),

        "Minimum Target Exposure %":
            float(exposure.min() * 100),

        "Maximum Target Exposure %":
            float(exposure.max() * 100),

        "Mean Target Cash %":
            float((1 - exposure).mean() * 100),

        "Mean Positions":
            float(positions.mean()),

        "Maximum Positions":
            int(positions.max()),

        "Mean Largest Position %":
            float(largest_weight.mean() * 100),

        "Maximum Stock Weight %":
            float(largest_weight.max() * 100),

        "Zero Exposure Sessions":
            int((exposure <= 1e-10).sum()),

        "Below 25% Exposure":
            int((exposure < 0.25).sum()),

        "Below 50% Exposure":
            int((exposure < 0.50).sum()),

        "Above 75% Exposure":
            int((exposure >= 0.75).sum()),

        "Above 90% Exposure":
            int((exposure >= 0.90).sum()),

        "Fully Invested Sessions":
            int((exposure >= 0.999999).sum())
    })

TARGET_AUDIT43K8I0 = pd.DataFrame(
    target_rows43K8I0
)

assert len(TARGET_AUDIT43K8I0) == 119

print(
    TARGET_AUDIT43K8I0
    .drop(columns="Strategy")
    .describe()
    .T
    .round(4)
    .to_string()
)

# ============================================================
# 4. STANDALONE STRATEGIES
# ============================================================

print("\n===== STANDALONE STRATEGY EXPOSURE =====")

single43K8I0 = TARGET_AUDIT43K8I0[
    TARGET_AUDIT43K8I0["Strategy"]
    .str.startswith("SINGLE_")
].copy()

print(
    single43K8I0
    .round(4)
    .to_string(index=False)
)

print("\n===== HIGHEST TARGET EXPOSURE =====")

print(
    TARGET_AUDIT43K8I0.nlargest(
        10,
        "Mean Target Exposure %"
    ).round(4).to_string(index=False)
)

print("\n===== LOWEST TARGET EXPOSURE =====")

print(
    TARGET_AUDIT43K8I0.nsmallest(
        10,
        "Mean Target Exposure %"
    ).round(4).to_string(index=False)
)

# ============================================================
# 5. EXECUTION VS INTENDED EXPOSURE
# ============================================================

print("\n===== EXECUTION VS TARGET EXPOSURE =====")

execution_rows43K8I0 = []

execution_dates43K8I0 = pd.DatetimeIndex(
    ENGINE_INPUTS43K8B["dates"]
)

for key, curve in COMBINED_CURVES43K8G.items():

    strategy, frequency = key

    frequency = int(frequency)

    exposure = target_exposures43K8I0[strategy]

    assert len(curve) == len(exposure)

    assert curve.index.equals(
        execution_dates43K8I0
    )

    scheduled = curve[
        "Scheduled Rebalance"
    ].to_numpy(dtype=bool)

    assert scheduled.any()

    equity = curve["Equity"].to_numpy(dtype=float)

    invested = curve["Invested"].to_numpy(dtype=float)

    cash = curve["Cash"].to_numpy(dtype=float)

    receivables = curve[
        "Total Receivables"
    ].to_numpy(dtype=float)

    assert np.all(equity > 0)

    actual_exposure = invested / equity

    cash_ratio = cash / equity

    receivable_ratio = receivables / equity

    deployable = invested + cash

    deployable_exposure = np.divide(
        invested,
        deployable,
        out=np.full(len(curve), np.nan),
        where=deployable > 1e-10
    )

    scheduled_target = exposure[scheduled]

    scheduled_actual = actual_exposure[scheduled]

    scheduled_deployable = (
        deployable_exposure[scheduled]
    )

    execution_rows43K8I0.append({

        "Strategy": strategy,

        "Frequency": frequency,

        "Rebalances":
            int(scheduled.sum()),

        "Mean Scheduled Target %":
            float(scheduled_target.mean() * 100),

        "Actual All Session Exposure %":
            float(actual_exposure.mean() * 100),

        "Actual Scheduled Close Exposure %":
            float(scheduled_actual.mean() * 100),

        "Scheduled Deployable Exposure %":
            float(np.nanmean(scheduled_deployable) * 100),

        "Target Minus Actual PP":
            float(
                np.mean(
                    scheduled_target - scheduled_actual
                ) * 100
            ),

        "Target Minus Deployable PP":
            float(
                np.nanmean(
                    scheduled_target - scheduled_deployable
                ) * 100
            ),

        "Mean Cash %":
            float(cash_ratio.mean() * 100),

        "Mean Receivables %":
            float(receivable_ratio.mean() * 100),

        "Mean Positions":
            float(curve["Positions"].mean()),

        "Blocked Targets":
            int(curve["Blocked Targets"].sum()),

        "Forced Exits":
            int(curve["Forced Exits"].sum()),

        "Terminal Events":
            int(curve["Terminal Events"].sum())
    })

EXECUTION_AUDIT43K8I0 = pd.DataFrame(
    execution_rows43K8I0
)

assert len(EXECUTION_AUDIT43K8I0) == 595

print(
    EXECUTION_AUDIT43K8I0
    .groupby("Frequency")
    .mean(numeric_only=True)
    .round(4)
    .to_string()
)

print(
    "\nNote: Scheduled actual exposure is measured "
    "at the close, not immediately after opening execution."
)

print(
    "Deployable exposure excludes receivables but may "
    "include temporarily nontradable holdings."
)

# ============================================================
# 6. ANNUAL INTENDED EXPOSURE
# ============================================================

print("\n===== ANNUAL TARGET EXPOSURE =====")

TARGET_EXPOSURE_MATRIX43K8I0 = pd.DataFrame(

    target_exposures43K8I0,

    index=execution_dates43K8I0
)

annual_rows43K8I0 = []

for year, group in (
    TARGET_EXPOSURE_MATRIX43K8I0.groupby(
        TARGET_EXPOSURE_MATRIX43K8I0.index.year
    )
):

    values = group.to_numpy(dtype=float)

    annual_rows43K8I0.append({

        "Year": int(year),

        "Sessions": len(group),

        "Mean Exposure %":
            float(values.mean() * 100),

        "Median Exposure %":
            float(np.median(values) * 100),

        "Mean Cash %":
            float((1 - values).mean() * 100),

        "Zero Exposure %":
            float((values <= 1e-10).mean() * 100),

        "Below 50% Exposure %":
            float((values < 0.5).mean() * 100),

        "Above 90% Exposure %":
            float((values >= 0.9).mean() * 100)
    })

ANNUAL_EXPOSURE43K8I0 = pd.DataFrame(
    annual_rows43K8I0
)

print(
    ANNUAL_EXPOSURE43K8I0
    .round(4)
    .to_string(index=False)
)

# ============================================================
# 7. EXPOSURE DISTRIBUTION
# ============================================================

print("\n===== TARGET EXPOSURE DISTRIBUTION =====")

all_exposure43K8I0 = (
    TARGET_EXPOSURE_MATRIX43K8I0
    .to_numpy()
    .ravel()
)

bins43K8I0 = [
    -0.000001,
    0.000001,
    0.10,
    0.20,
    0.30,
    0.40,
    0.50,
    0.60,
    0.70,
    0.80,
    0.90,
    1.000001
]

labels43K8I0 = [
    "Approximately zero",
    "0-10%",
    "10-20%",
    "20-30%",
    "30-40%",
    "40-50%",
    "50-60%",
    "60-70%",
    "70-80%",
    "80-90%",
    "90-100%"
]

bucket43K8I0 = pd.cut(
    all_exposure43K8I0,
    bins=bins43K8I0,
    labels=labels43K8I0,
    include_lowest=True
)

distribution43K8I0 = (
    pd.Series(bucket43K8I0)
    .value_counts(sort=False)
    .rename("Observations")
    .to_frame()
)

distribution43K8I0["Percentage"] = (
    distribution43K8I0["Observations"]
    / len(all_exposure43K8I0)
    * 100
)

print(
    distribution43K8I0.round(4).to_string()
)

# ============================================================
# Runtime inventory omitted.
# 11. FINAL SUMMARY
# ============================================================

integrity43J5()

print("\n===== FINAL CAPITAL DEPLOYMENT SUMMARY =====")

summary43K8I0 = {

    "status": "CAPITAL_DEPLOYMENT_DIAGNOSTIC_COMPLETE",

    "historical_strategies":
        len(TARGET_AUDIT43K8I0),

    "historical_configurations":
        len(EXECUTION_AUDIT43K8I0),

    "target_exposure_observations":
        int(len(all_exposure43K8I0)),

    "mean_intended_exposure_pct":
        round(float(all_exposure43K8I0.mean() * 100), 6),

    "mean_intended_cash_pct":
        round(float((1-all_exposure43K8I0).mean() * 100), 6),

    "mean_actual_baseline_exposure_pct":
        round(
            float(
                EXECUTION_AUDIT43K8I0[
                    "Actual All Session Exposure %"
                ].mean()
            ), 6
        ),

    "mean_actual_baseline_cash_pct":
        round(
            float(
                EXECUTION_AUDIT43K8I0[
                    "Mean Cash %"
                ].mean()
            ), 6
        ),

    "mean_actual_baseline_receivables_pct":
        round(
            float(
                EXECUTION_AUDIT43K8I0[
                    "Mean Receivables %"
                ].mean()
            ), 6
        ),

    "capital_rules_modified": False,
    "original_targets_modified": False,
    "original_engine_modified": False,
    "new_backtests": 0,
    "production_approved": False,
    "broker_execution": False,

    "elapsed_seconds": round(
        time.perf_counter() - started43K8I0,
        2
    )
}

print(json.dumps(summary43K8I0, indent=2))

print("\nOriginal research integrity: PASS")
print("Capital deployment investigation: COMPLETE")
print("Broker orders submitted: 0")
print("CELL 43K.8I.0: COMPLETE")