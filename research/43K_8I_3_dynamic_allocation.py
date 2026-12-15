# ============================================================
# STOCK V4 - DYNAMIC MARKET REGIME BACKTESTING
# CELL 43K.8I.3
# ============================================================

import pandas as pd
import numpy as np
import hashlib
import json
import time
import gc
import os

from pathlib import Path
from datetime import datetime, timezone


def run_dynamic_allocation43K8I3():

    started = time.perf_counter()

    print("STOCK V4 - DYNAMIC MARKET REGIME BACKTESTING")
    print("Broker execution: DISABLED")

    # ========================================================
    # 1. PREFLIGHT
    # ========================================================

    integrity43J5()

    assert summary43K8I2["status"] == (
        "DYNAMIC_ALLOCATION_PREPARATION_COMPLETE"
    )

    assert summary43K8I2["industry_cap_violations"] == 0
    assert summary43K8I2["missing_industry_sessions"] == 0

    assert len(TARGETS43K7B) == 119
    assert len(COMBINED_CURVES43K8G) == 595
    assert len(R43K8H1) == 5355
    assert len(CAPITAL_RESULTS43K8I1) == 56

    print("Original research integrity: PASS")
    print("Research prerequisites: PASS")

    # ========================================================
    # 2. PREDECLARED EXPERIMENT
    # ========================================================

    capital = 5000.0

    frequency = 21

    sector_cap = float(SECTOR_CAP38)

    assert np.isclose(sector_cap, 0.30)

    policies = {

        "ORIGINAL": (None, None),

        "BULL_60": (0.60, None),

        "BULL_70": (0.70, None),

        "BULL_80": (0.80, None),

        "BULL_90": (0.90, None),

        "BULL_100": (1.00, None),

        "DYNAMIC_A": (0.70, 0.50),

        "DYNAMIC_B": (0.80, 0.60),

        "DYNAMIC_C": (0.90, 0.70),

        "DYNAMIC_D": (1.00, 0.80)
    }

    strategies = sorted(
        name for name in TARGETS43K7B
        if name.startswith("SINGLE_")
    )

    assert len(strategies) == 9

    stock_caps = {
        "SINGLE_" + key: float(value[3])
        for key, value in CONFIGS43K7B.items()
    }

    # Conservative pilot limits based on observed maxima.
    stock_caps["SINGLE_MEAN_REVERSION"] = 0.15
    stock_caps["SINGLE_PULLBACK"] = 0.15

    assert set(strategies) == set(stock_caps)

    print("\n===== EXPERIMENT SPECIFICATION =====")

    print("Strategies:", len(strategies))
    print("Policies:", len(policies))
    print("Configurations:", len(strategies) * len(policies))

    print("Initial capital:", capital)
    print("Frequency:", frequency)
    print("Industry cap:", sector_cap)
    print("Fee rate:", FEE38)
    print("Slippage rate:", SLIPPAGE38)

    print("Distribution settlement: 21 sessions")
    print("Terminal settlement: 21 sessions")
    print("Settlement assumptions: HYPOTHETICAL")

    print("Original defensive targets: PRESERVED")
    print("New security selection: DISABLED")
    print("Leverage: DISABLED")

    print("\n", json.dumps(policies, indent=2))

    # ========================================================
    # 3. SIGNAL AND EXECUTION CALENDAR
    # ========================================================

    signal_dates = pd.DatetimeIndex(
        ENGINE_SIGNALS43K8B
    )

    dates = pd.DatetimeIndex(
        ENGINE_INPUTS43K8B["dates"]
    )

    assets = pd.Index(ENGINE_ASSETS43K8B)

    assert len(signal_dates) == 2766
    assert len(dates) == 2766
    assert len(assets) == 782

    assert signal_dates.is_unique
    assert dates.is_unique

    assert signal_dates.is_monotonic_increasing
    assert dates.is_monotonic_increasing

    assert (signal_dates < dates).all()

    scheduled = (
        np.arange(len(dates)) % frequency == 0
    )

    schedule_indices = np.flatnonzero(scheduled)

    assert len(schedule_indices) == 132

    market = MARKET_REGIME43K7.reindex(
        signal_dates
    )

    assert not market["Regime"].isna().any()
    assert market["Ready"].all()

    regimes = market["Regime"].astype(str).to_numpy()

    assert set(regimes) == {
        "BULL",
        "RECOVERY",
        "DEFENSIVE"
    }

    # Bull takes precedence over overlapping recovery flags.

    reconstructed_regimes = np.select(

        [
            market["Bull"].to_numpy(dtype=bool),
            market["Recovery"].to_numpy(dtype=bool)
        ],

        [
            "BULL",
            "RECOVERY"
        ],

        default="DEFENSIVE"
    )

    np.testing.assert_array_equal(
        regimes,
        reconstructed_regimes
    )

    industries = INDUSTRY43K6C.reindex(

        index=signal_dates,

        columns=assets

    ).to_numpy()

    print("\n===== SIGNAL TIMING VALIDATION =====")

    print("Scheduled rebalances:", scheduled.sum())

    print(
        pd.Series(regimes[scheduled])
        .value_counts()
        .to_string()
    )

    print("Regime reconstruction: PASS")
    print("Signal precedes execution: PASS")

    # ========================================================
    # 4. INDEPENDENT POSITION COUNT VALIDATION
    # ========================================================

    print("\n===== NUMPY POSITION COUNT VALIDATION =====")

    position_rows = []

    for name, frame in TARGETS43K7B.items():

        assert frame.index.equals(signal_dates)
        assert frame.columns.equals(assets)

        weights = frame.to_numpy(dtype=float)

        positions = np.count_nonzero(
            weights > 1e-10,
            axis=1
        )

        for regime in [
            "BULL",
            "RECOVERY",
            "DEFENSIVE"
        ]:

            mask = regimes == regime

            position_rows.append({

                "Strategy": name,

                "Regime": regime,

                "Mean Positions": float(
                    positions[mask].mean()
                ),

                "Maximum Positions": int(
                    positions[mask].max()
                ),

                "Observations": int(mask.sum())
            })

        del weights

    position_audit = pd.DataFrame(position_rows)

    print(
        position_audit
        .groupby("Regime")
        .agg(
            Strategies=("Strategy", "nunique"),
            Mean_Positions=("Mean Positions", "mean"),
            Maximum_Positions=("Maximum Positions", "max")
        )
        .round(4)
        .to_string()
    )

    weighted_positions = np.average(
        position_audit["Mean Positions"],
        weights=position_audit["Observations"]
    )

    previous_positions = float(
        TARGET_AUDIT43K8I0["Mean Positions"].mean()
    )

    np.testing.assert_allclose(
        weighted_positions,
        previous_positions,
        atol=1e-8,
        rtol=1e-8
    )

    print("Mean positions:", round(weighted_positions, 6))
    print("Position count reconciliation: PASS")

    # ========================================================
    # 5. CONSTRAINED WEIGHT EXPANSION
    # ========================================================

    def increase_exposure(
        row,
        industry_row,
        level,
        stock_cap
    ):

        output = row.copy()

        if level is None:
            return output

        initial = float(row.sum())

        if initial <= 1e-10:
            return output

        if initial >= level - 1e-10:
            return output

        selected = np.flatnonzero(row > 1e-10)

        if not len(selected):
            return output

        labels = industry_row[selected]

        if pd.isna(labels).any():
            raise ValueError(
                "Missing selected industry classification"
            )

        labels = np.asarray(
            [str(x).strip() for x in labels]
        )

        if any(
            x.upper() in {
                "",
                "NAN",
                "NOAVAIL",
                "UNKNOWN",
                "<NA>"
            }
            for x in labels
        ):
            raise ValueError(
                "Unknown selected industry classification"
            )

        w = row[selected].copy()

        groups = [
            np.flatnonzero(labels == label)
            for label in np.unique(labels)
        ]

        assert w.max() <= stock_cap + 1e-7

        for group in groups:

            assert (
                w[group].sum()
                <= sector_cap + 1e-7
            )

        for _ in range(100):

            remaining = level - float(w.sum())

            if remaining <= 1e-10:
                break

            room = np.maximum(
                stock_cap - w,
                0.0
            )

            for group in groups:

                sector_room = (
                    sector_cap - w[group].sum()
                )

                if sector_room <= 1e-10:
                    room[group] = 0.0

            available = room > 1e-10

            if not available.any():
                break

            basis = np.where(
                available,
                w,
                0.0
            )

            if basis.sum() <= 1e-12:
                break

            increments = np.minimum(

                remaining * basis / basis.sum(),

                room
            )

            for group in groups:

                sector_room = max(
                    sector_cap
                    - float(w[group].sum()),
                    0.0
                )

                proposed = float(
                    increments[group].sum()
                )

                if proposed > sector_room:

                    increments[group] *= (
                        sector_room / proposed
                    )

            if increments.sum() < 1e-11:
                break

            w += increments

        output[selected] = w

        assert output.min() >= -1e-9

        assert (
            output.max()
            <= stock_cap + 1e-7
        )

        assert (
            output.sum()
            <= 1.0 + 1e-7
        )

        assert (
            output.sum()
            >= initial - 1e-7
        )

        assert (
            output.sum()
            <= max(initial, level) + 1e-7
        )

        for group in groups:

            assert (
                w[group].sum()
                <= sector_cap + 1e-7
            )

        np.testing.assert_array_equal(
            output > 1e-10,
            row > 1e-10
        )

        return output

    # ========================================================
    # 6. DYNAMIC TARGET GENERATION
    # ========================================================

    def build_candidate(
        original,
        policy,
        stock_cap
    ):

        candidate = original.copy()

        bull_level, recovery_level = policy

        for i in schedule_indices:

            regime = regimes[i]

            if regime == "BULL":

                level = bull_level

            elif regime == "RECOVERY":

                level = recovery_level

            else:

                level = None

            if level is None:
                continue

            candidate[i] = increase_exposure(

                original[i],

                industries[i],

                level,

                stock_cap
            )

        # Non-scheduled signals remain untouched.

        np.testing.assert_array_equal(
            candidate[~scheduled],
            original[~scheduled]
        )

        # Defensive rebalance targets are unchanged.

        defensive = regimes == "DEFENSIVE"

        np.testing.assert_array_equal(
            candidate[defensive],
            original[defensive]
        )

        # No new positions are introduced.

        np.testing.assert_array_equal(
            candidate > 1e-10,
            original > 1e-10
        )

        assert np.isfinite(candidate).all()

        assert candidate.min() >= -1e-9

        assert (
            candidate.max()
            <= stock_cap + 1e-7
        )

        assert (
            candidate.sum(axis=1).max()
            <= 1.000001
        )

        return candidate

    # ========================================================
    # 7. PERFORMANCE METRICS
    # ========================================================

    def calculate(curve):

        assert curve.index.equals(dates)

        np.testing.assert_array_equal(

            curve["Scheduled Rebalance"]
            .to_numpy(dtype=bool),

            scheduled
        )

        equity = curve["Equity"].to_numpy(dtype=float)

        returns = curve[
            "Daily Return"
        ].to_numpy(dtype=float)

        invested = curve[
            "Invested"
        ].to_numpy(dtype=float)

        cash = curve["Cash"].to_numpy(dtype=float)

        receivables = curve[
            "Total Receivables"
        ].to_numpy(dtype=float)

        assert np.isfinite(equity).all()
        assert np.isfinite(returns).all()
        assert np.all(equity > 0)

        assert cash.min() >= -1e-6

        np.testing.assert_allclose(

            equity,

            invested + cash + receivables,

            atol=1e-6,

            rtol=1e-10
        )

        np.testing.assert_allclose(

            returns,

            equity / np.r_[capital, equity[:-1]] - 1,

            atol=1e-9,

            rtol=1e-9
        )

        assert (
            curve["Accounting Error"]
            .abs().max() <= 1e-5
        )

        assert (
            curve["Missing Terminal Scenarios Used"]
            .abs().sum() == 0
        )

        annual = (
            (equity[-1] / capital)
            ** (252.0 / len(equity))
            - 1
        ) * 100

        std = returns.std(ddof=1)

        sharpe = (
            returns.mean() / std * np.sqrt(252)
            if std > 0 else np.nan
        )

        peaks = np.maximum.accumulate(
            np.r_[capital, equity]
        )[1:]

        dd = float(
            np.min(equity / peaks - 1) * 100
        )

        return {

            "Annual Return %": float(annual),

            "Sharpe": float(sharpe),

            "Maximum Drawdown %": dd,

            "Annual Volatility %": float(
                std * np.sqrt(252) * 100
            ),

            "Final Equity": float(equity[-1]),

            "Total Return %": float(
                (equity[-1] / capital - 1) * 100
            ),

            "Mean Exposure %": float(
                np.mean(invested / equity) * 100
            ),

            "Mean Cash %": float(
                np.mean(cash / equity) * 100
            ),

            "Mean Receivables %": float(
                np.mean(receivables / equity) * 100
            ),

            "Orders": int(curve["Orders"].sum()),

            "Costs": float(
                curve["Fees"].sum()
                + curve["Slippage"].sum()
            ),

            "Mean Positions": float(
                curve["Positions"].mean()
            ),

            "Maximum Accounting Error": float(
                curve["Accounting Error"].abs().max()
            )
        }

    # ========================================================
    # 8. BENCHMARK RECONSTRUCTION
    # ========================================================

    spy = float(
        (
            FULL_METRICS43K8G["Annual Return %"]
            - FULL_METRICS43K8G[
                "Annual Return vs SPY pp"
            ]
        ).median()
    )

    qqq = float(
        (
            FULL_METRICS43K8G["Annual Return %"]
            - FULL_METRICS43K8G[
                "Annual Return vs QQQ pp"
            ]
        ).median()
    )

    print("\n===== BENCHMARKS =====")

    print("SPY annual return %:", round(spy, 6))
    print("QQQ annual return %:", round(qqq, 6))

    # ========================================================
    # 9. HISTORICAL BACKTESTS
    # ========================================================

    print("\n===== BEGIN DYNAMIC ALLOCATION TESTS =====")

    rows = []
    blocked = []

    controls = 0
    actual_runs = 0
    reused = 0

    for number, strategy in enumerate(strategies, 1):

        print(
            f"\n[{number}/{len(strategies)}] {strategy}",
            flush=True
        )

        stock_cap = stock_caps[strategy]

        original = TARGETS43K7B[
            strategy
        ].to_numpy(dtype=float, copy=True)

        original_hash = hashlib.sha256(
            original.tobytes()
        ).hexdigest()

        reference = R43K8H1[

            (R43K8H1["Strategy"] == strategy)

            & (R43K8H1["Frequency"] == frequency)

            & (R43K8H1["Scenario"] == "COMBINED_21")
        ]

        assert len(reference) == 1

        reference = reference.iloc[0]

        cache = {}

        for policy_name, policy in policies.items():

            candidate = build_candidate(
                original,
                policy,
                stock_cap
            )

            effective_hash = hashlib.sha256(

                np.ascontiguousarray(
                    candidate[scheduled]
                ).tobytes()

            ).hexdigest()

            if effective_hash in cache:

                values = cache[effective_hash][0].copy()

                source_policy = cache[effective_hash][1]

                reused += 1

                simulation_type = "IDENTICAL_TARGET_REUSE"

            else:

                try:

                    curve = simulate43K8B(

                        ENGINE_INPUTS43K8B,

                        candidate,

                        frequency=frequency,

                        initial_cash=capital,

                        fee_rate=FEE38,

                        slip_rate=SLIPPAGE38,

                        missing_terminal_policy="STRICT",

                        distribution_settlement_lag=21,

                        terminal_settlement_lag=21,

                        schedule_offset=0
                    )

                except UnresolvedAccounting43K8B as exc:

                    if policy_name == "ORIGINAL":
                        raise

                    blocked.append({

                        "Strategy": strategy,

                        "Policy": policy_name,

                        "Reason": str(exc)
                    })

                    print(
                        policy_name,
                        "| ACCOUNTING REVIEW REQUIRED"
                    )

                    continue

                actual_runs += 1

                values = calculate(curve)

                source_policy = policy_name

                cache[effective_hash] = (
                    values.copy(),
                    policy_name
                )

                simulation_type = "SIMULATED"

                del curve

            if policy_name == "ORIGINAL":

                for column in [
                    "Annual Return %",
                    "Sharpe",
                    "Maximum Drawdown %",
                    "Final Equity"
                ]:

                    np.testing.assert_allclose(

                        values[column],

                        reference[column],

                        atol=1e-7,

                        rtol=1e-10
                    )

                controls += 1

            target_exposure = candidate.sum(axis=1)

            original_exposure = original.sum(axis=1)

            changed = (
                np.abs(
                    target_exposure - original_exposure
                ) > 1e-9
            )

            assert not changed[
                regimes == "DEFENSIVE"
            ].any()

            row = {

                "Strategy": strategy,

                "Policy": policy_name,

                "Frequency": frequency,

                "Simulation Type": simulation_type,

                "Effective Policy": source_policy,

                "Stock Cap %": stock_cap * 100,

                "Changed Rebalances": int(
                    changed[scheduled].sum()
                ),

                "Mean Scheduled Target %": float(
                    target_exposure[scheduled].mean() * 100
                ),

                **values
            }

            for regime in [
                "BULL",
                "RECOVERY",
                "DEFENSIVE"
            ]:

                mask = scheduled & (regimes == regime)

                row[f"{regime} Target %"] = (
                    float(
                        target_exposure[mask].mean() * 100
                    )
                    if mask.any() else np.nan
                )

            row["Return Change PP"] = float(
                values["Annual Return %"]
                - reference["Annual Return %"]
            )

            row["Sharpe Change"] = float(
                values["Sharpe"]
                - reference["Sharpe"]
            )

            row["Drawdown Change PP"] = float(
                values["Maximum Drawdown %"]
                - reference["Maximum Drawdown %"]
            )

            row["Beat SPY"] = bool(
                values["Annual Return %"] > spy
            )

            row["Beat QQQ"] = bool(
                values["Annual Return %"] > qqq
            )

            rows.append(row)

            print(
                f"{policy_name:12s}",
                "| Return:",
                round(values["Annual Return %"], 3),
                "| Sharpe:",
                round(values["Sharpe"], 3),
                "| DD:",
                round(values["Maximum Drawdown %"], 2),
                "| Exposure:",
                round(values["Mean Exposure %"], 2),
                "|", simulation_type,
                flush=True
            )

            del candidate

        current_hash = hashlib.sha256(
            TARGETS43K7B[strategy]
            .to_numpy(dtype=float)
            .tobytes()
        ).hexdigest()

        assert current_hash == original_hash

        del original
        gc.collect()

    # ========================================================
    # 10. RESULT ANALYSIS
    # ========================================================

    results = pd.DataFrame(rows)

    blockers = pd.DataFrame(
        blocked,
        columns=["Strategy", "Policy", "Reason"]
    )

    assert controls == 9

    assert len(results) + len(blockers) == 90

    assert not results.duplicated(
        ["Strategy", "Policy"]
    ).any()

    aggregate = (

        results.groupby("Policy", sort=False)

        .agg(

            Completed=("Strategy", "size"),

            Median_Return=("Annual Return %", "median"),

            Median_Sharpe=("Sharpe", "median"),

            Median_Drawdown=(
                "Maximum Drawdown %", "median"
            ),

            Median_Exposure=(
                "Mean Exposure %", "median"
            ),

            Median_Cash=("Mean Cash %", "median"),

            Median_Costs=("Costs", "median"),

            Median_Equity=("Final Equity", "median"),

            Improved_Return=(
                "Return Change PP",
                lambda x: int((x > 1e-8).sum())
            ),

            Improved_Sharpe=(
                "Sharpe Change",
                lambda x: int((x > 1e-8).sum())
            ),

            Beat_SPY=("Beat SPY", "sum"),

            Beat_QQQ=("Beat QQQ", "sum")
        )

        .reset_index()
    )

    print("\n===== DYNAMIC POLICY COMPARISON =====")

    print(
        aggregate.round(4).to_string(index=False)
    )

    unique_results = results[
        results["Simulation Type"] == "SIMULATED"
    ].copy()

    columns = [
        "Strategy",
        "Policy",
        "Annual Return %",
        "Sharpe",
        "Maximum Drawdown %",
        "Final Equity",
        "Mean Exposure %",
        "Mean Cash %",
        "Costs",
        "Return Change PP",
        "Sharpe Change",
        "Drawdown Change PP",
        "Beat SPY",
        "Beat QQQ"
    ]

    print("\n===== TOP 15 UNIQUE RESULTS BY RETURN =====")

    print(
        unique_results.nlargest(
            15,
            "Annual Return %"
        )[columns].round(4).to_string(index=False)
    )

    print("\n===== TOP 15 UNIQUE RESULTS BY SHARPE =====")

    print(
        unique_results.nlargest(
            15,
            "Sharpe"
        )[columns].round(4).to_string(index=False)
    )

    print("\n===== RISK SECTOR DETAILED RESULTS =====")

    print(
        results[
            results["Strategy"] == "SINGLE_RISK_SECTOR"
        ][columns].round(4).to_string(index=False)
    )

    print("\n===== MEAN REVERSION DETAILED RESULTS =====")

    print(
        results[
            results["Strategy"] == "SINGLE_MEAN_REVERSION"
        ][columns].round(4).to_string(index=False)
    )

    print("\n===== BEST SHARPE PER STRATEGY =====")

    best = unique_results.loc[
        unique_results.groupby(
            "Strategy"
        )["Sharpe"].idxmax()
    ]

    print(
        best[columns].round(4).to_string(index=False)
    )

    print("\n===== ACCOUNTING BLOCKERS =====")

    print(blockers.to_string(index=False))

    # ========================================================
    # 11. PERSISTENT PORTFOLIO RESULTS
    # ========================================================

    integrity43J5()

    timestamp = datetime.now(
        timezone.utc
    ).strftime("%Y%m%d_%H%M%S_%f")

    root = Path(
        "research_outputs/43K8I3_dynamic_allocation_v1"
    ) / timestamp

    root.mkdir(parents=True, exist_ok=False)

    print("\n===== SAVING VERIFIED RESULTS =====")

    manifest = {}

    for filename, frame in [

        ("dynamic_results.parquet", results),

        ("dynamic_aggregate.parquet", aggregate),

        ("dynamic_unique_results.parquet", unique_results),

        ("position_count_audit.parquet", position_audit)
    ]:

        path = root / filename

        clean = frame.reset_index(drop=True)

        clean.to_parquet(
            path,
            index=False
        )

        restored = pd.read_parquet(path)

        pd.testing.assert_frame_equal(
            clean,
            restored,
            check_exact=True
        )

        manifest[filename] = hashlib.sha256(
            path.read_bytes()
        ).hexdigest()

        print(
            filename,
            "| Rows:", len(clean),
            "| EXACT READBACK PASS"
        )

    specification = {

        "research_stage": "43K.8I.3",

        "strategies": strategies,

        "policies": policies,

        "frequency": frequency,

        "initial_capital": capital,

        "stock_caps": stock_caps,

        "industry_cap": sector_cap,

        "fee_rate": float(FEE38),

        "slippage_rate": float(SLIPPAGE38),

        "distribution_settlement": 21,

        "terminal_settlement": 21,

        "missing_terminal_policy": "STRICT",

        "settlement_hypothetical": True,

        "broker_execution": False
    }

    spec_path = root / "specification.json"

    spec_path.write_text(
        json.dumps(specification, indent=2)
    )

    manifest[spec_path.name] = hashlib.sha256(
        spec_path.read_bytes()
    ).hexdigest()

    # ========================================================
    # 12. FINAL SUMMARY
    # ========================================================

    summary = {

        "status": (
            "DYNAMIC_ALLOCATION_PILOT_COMPLETE"
            if len(blockers) == 0
            else "DYNAMIC_ALLOCATION_REVIEW_REQUIRED"
        ),

        "standalone_strategies": 9,

        "allocation_policies": 10,

        "planned_configurations": 90,

        "completed_configurations": len(results),

        "actual_completed_simulations": actual_runs,

        "identical_target_results_reused": reused,

        "blocked_configurations": len(blockers),

        "original_controls_passed": controls,

        "position_count_reconciliation_passed": True,

        "scheduled_rebalances": int(scheduled.sum()),

        "scheduled_bull_rebalances": int(
            ((regimes == "BULL") & scheduled).sum()
        ),

        "scheduled_recovery_rebalances": int(
            ((regimes == "RECOVERY") & scheduled).sum()
        ),

        "scheduled_defensive_rebalances": int(
            ((regimes == "DEFENSIVE") & scheduled).sum()
        ),

        "highest_annual_return_pct": float(
            results["Annual Return %"].max()
        ),

        "highest_sharpe": float(
            results["Sharpe"].max()
        ),

        "unique_results_beating_spy": int(
            unique_results["Beat SPY"].sum()
        ),

        "unique_results_beating_qqq": int(
            unique_results["Beat QQQ"].sum()
        ),

        "original_defensive_targets_preserved": True,

        "original_stock_selections_preserved": True,

        "original_targets_modified": False,

        "original_engine_modified": False,

        "original_integrity_verified": True,

        "original_volatility_targets_overridden": True,

        "leverage_used": False,

        "settlement_timing_verified": False,

        "out_of_sample_validation": False,

        "raw_wrds_data_saved": False,

        "security_level_tables_saved": False,

        "portfolio_metrics_saved": True,

        "individual_equity_curves_saved": False,

        "automatic_research_pointer_advanced": False,

        "production_approved": False,

        "broker_execution": False,

        "output_directory": str(root),

        "elapsed_seconds": round(
            time.perf_counter() - started,
            2
        )
    }

    receipt_path = root / "experiment_receipt.json"

    receipt_path.write_text(
        json.dumps(summary, indent=2)
    )

    manifest[receipt_path.name] = hashlib.sha256(
        receipt_path.read_bytes()
    ).hexdigest()

    manifest_path = root / "sha256_manifest.json"

    manifest_path.write_text(
        json.dumps(manifest, indent=2)
    )

    for filename, digest in manifest.items():

        assert hashlib.sha256(
            (root / filename).read_bytes()
        ).hexdigest() == digest

    print("\n===== FINAL DYNAMIC ALLOCATION SUMMARY =====")

    print(json.dumps(summary, indent=2))

    print("\nOriginal research integrity: PASS")
    print("Persistent portfolio results: VERIFIED")
    print("Broker orders submitted: 0")
    print("CELL 43K.8I.3: COMPLETE")

    return (
        results,
        aggregate,
        unique_results,
        blockers,
        position_audit,
        summary
    )


(
    DYNAMIC_RESULTS43K8I3,
    DYNAMIC_AGGREGATE43K8I3,
    DYNAMIC_UNIQUE43K8I3,
    DYNAMIC_BLOCKERS43K8I3,
    POSITION_AUDIT43K8I3,
    summary43K8I3
) = run_dynamic_allocation43K8I3()