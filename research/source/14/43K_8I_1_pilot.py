# ============================================================
# STOCK V4 - CAPITAL DEPLOYMENT PILOT
# CELL 43K.8I.1
# ============================================================

import pandas as pd
import numpy as np
import json
import time

def run_capital_pilot43K8I1():

    started = time.perf_counter()

    print("STOCK V4 - CAPITAL DEPLOYMENT PILOT")
    print("Broker execution: DISABLED")

    # ========================================================
    # 1. PREFLIGHT
    # ========================================================

    integrity43J5()

    assert len(TARGETS43K7B) == 119
    assert len(COMBINED_CURVES43K8G) == 595
    assert len(R43K8H1) == 5355
    assert len(CONFIGS43K7B) == 7

    assert (
        summary43K8I0["status"]
        == "CAPITAL_DEPLOYMENT_DIAGNOSTIC_COMPLETE"
    )

    print("Original research integrity: PASS")
    print("Research prerequisites: PASS")

    # ========================================================
    # 2. EXPERIMENT SPECIFICATION
    # ========================================================

    frequency = 21

    capital = 5000.0

    sector_cap = float(SECTOR_CAP38)

    assert np.isclose(sector_cap, 0.30)

    levels = [
        0.50,
        0.60,
        0.70,
        0.80,
        0.90,
        0.95,
        1.00
    ]

    strategies = {
        "SINGLE_" + name: float(config[3])
        for name, config in CONFIGS43K7B.items()
    }

    for strategy, cap in strategies.items():

        assert strategy in TARGETS43K7B
        assert 0 < cap <= 0.15 + 1e-10

    dates = pd.DatetimeIndex(
        ENGINE_INPUTS43K8B["dates"]
    )

    signal_dates = pd.DatetimeIndex(
        ENGINE_SIGNALS43K8B
    )

    assets = pd.Index(ENGINE_ASSETS43K8B)

    assert len(dates) == 2766
    assert len(signal_dates) == len(dates)
    assert len(assets) == 782

    assert (signal_dates < dates).all()

    print("\n===== EXPERIMENT SPECIFICATION =====")

    print("Standalone strategies:", len(strategies))
    print("Exposure policies:", len(levels) + 1)
    print("Total pilot configurations:",
          len(strategies) * (len(levels) + 1))

    print("Rebalance frequency:", frequency)
    print("Starting capital:", capital)
    print("Industry cap:", sector_cap)
    print("Fee rate:", FEE38)
    print("Slippage rate:", SLIPPAGE38)
    print("Distribution settlement: 21 sessions")
    print("Terminal settlement: 21 sessions")
    print("Settlement timing: HYPOTHETICAL")
    print("Leverage: DISABLED")
    print("New stock selections: DISABLED")

    print("\nStrategy stock caps:")

    for strategy, cap in strategies.items():
        print(strategy, "|", round(cap * 100, 2), "%")

    # ========================================================
    # 3. HISTORICAL INDUSTRY ALIGNMENT
    # ========================================================

    print("\n===== HISTORICAL INDUSTRY ALIGNMENT =====")

    industry = INDUSTRY43K6C

    if not isinstance(industry, pd.DataFrame):

        raise TypeError(
            "INDUSTRY43K6C must be a DataFrame."
        )

    assert industry.index.is_unique
    assert industry.columns.is_unique

    missing_dates = signal_dates.difference(
        industry.index
    )

    missing_assets = assets.difference(
        industry.columns
    )

    print("Missing signal dates:", len(missing_dates))
    print("Missing assets:", len(missing_assets))

    if len(missing_dates) or len(missing_assets):

        raise RuntimeError(
            "Historical industry alignment requires review."
        )

    industry_aligned = industry.reindex(
        index=signal_dates,
        columns=assets
    )

    assert industry_aligned.shape == (
        len(signal_dates),
        len(assets)
    )

    industry_values = industry_aligned.to_numpy()

    print("Industry matrix shape:",
          industry_aligned.shape)

    print("Signal-date classification alignment: PASS")

    # ========================================================
    # 4. CONSTRAINED CAPITAL DEPLOYMENT
    # ========================================================

    def expand_weights(
        original,
        industries,
        desired,
        stock_cap,
        industry_cap
    ):

        weights = np.asarray(
            original,
            dtype=float
        ).copy()

        original_total = float(weights.sum())

        assert np.isfinite(weights).all()
        assert weights.min() >= -1e-9

        selected = np.flatnonzero(
            weights > 1e-10
        )

        if len(selected) == 0:
            return weights

        if original_total >= desired - 1e-10:
            return weights

        w = weights[selected].copy()

        labels = industries[selected]

        if pd.isna(labels).any():

            raise ValueError(
                "Selected security missing historical industry."
            )

        labels = np.asarray(
            [str(x).strip() for x in labels]
        )

        if any(
            x.upper() in {
                "", "UNKNOWN", "NOAVAIL", "NAN", "<NA>"
            }
            for x in labels
        ):

            raise ValueError(
                "Unknown industry among selected securities."
            )

        if w.max() > stock_cap + 1e-7:

            raise ValueError(
                "Original target exceeds configured stock cap."
            )

        unique_industries = np.unique(labels)

        groups = [
            np.flatnonzero(labels == label)
            for label in unique_industries
        ]

        for group in groups:

            if w[group].sum() > industry_cap + 1e-7:

                raise ValueError(
                    "Original target exceeds industry cap."
                )

        # Increase only the weights of existing holdings.
        # Preserve relative weights until a constraint binds.

        for iteration in range(50):

            remaining = desired - float(w.sum())

            if remaining <= 1e-10:
                break

            available = np.maximum(
                stock_cap - w,
                0.0
            )

            for group in groups:

                room = max(
                    industry_cap
                    - float(w[group].sum()),
                    0.0
                )

                if room <= 1e-10:
                    available[group] = 0.0

            active = available > 1e-10

            if not active.any():
                break

            basis = np.where(
                active,
                w,
                0.0
            )

            if basis.sum() <= 1e-12:
                break

            requested = (
                remaining * basis / basis.sum()
            )

            addition = np.minimum(
                requested,
                available
            )

            for group in groups:

                room = max(
                    industry_cap
                    - float(w[group].sum()),
                    0.0
                )

                requested_group = float(
                    addition[group].sum()
                )

                if requested_group > room:

                    addition[group] *= (
                        room / requested_group
                    )

            if addition.sum() <= 1e-11:
                break

            w += addition

        weights[selected] = w

        assert weights.min() >= -1e-9

        assert (
            weights.max()
            <= stock_cap + 1e-7
        )

        assert weights.sum() <= 1.0 + 1e-7

        assert (
            weights.sum()
            >= original_total - 1e-7
        )

        assert (
            weights.sum()
            <= max(original_total, desired) + 1e-7
        )

        for group in groups:

            assert (
                w[group].sum()
                <= industry_cap + 1e-7
            )

        assert np.array_equal(
            weights > 1e-10,
            original > 1e-10
        )

        return weights

    # ========================================================
    # 5. SYNTHETIC ALLOCATION TESTS
    # ========================================================

    print("\n===== SYNTHETIC ALLOCATION TESTS =====")

    tests = [

        (
            np.array([0.05, 0.05, 0.05, 0.05]),
            np.array(["A", "B", "C", "D"]),
            1.00,
            0.15,
            0.60
        ),

        (
            np.array([0.05, 0.05, 0.05]),
            np.array(["A", "A", "A"]),
            1.00,
            0.15,
            0.30
        ),

        (
            np.zeros(4),
            np.array(["A", "B", "C", "D"]),
            1.00,
            0.15,
            0.00
        ),

        (
            np.array([0.10, 0.10, 0.10, 0.10]),
            np.array(["A", "B", "C", "D"]),
            0.50,
            0.15,
            0.50
        ),

        (
            np.array([0.12] * 6),
            np.array(["A", "B", "C", "D", "E", "F"]),
            1.00,
            0.12,
            0.72
        )
    ]

    for number, test in enumerate(tests, 1):

        w, groups, desired, cap, expected = test

        outcome = expand_weights(
            w, groups, desired, cap, sector_cap
        )

        np.testing.assert_allclose(
            outcome.sum(),
            expected,
            atol=1e-8,
            rtol=0
        )

        print(
            "Test", number,
            "| Expected:", round(expected, 4),
            "| Actual:", round(outcome.sum(), 4),
            "| PASS"
        )

    # ========================================================
    # 6. PERFORMANCE CALCULATION
    # ========================================================

    def metrics(curve):

        assert curve.index.equals(dates)

        equity = curve["Equity"].to_numpy(
            dtype=float
        )

        returns = curve["Daily Return"].to_numpy(
            dtype=float
        )

        cash = curve["Cash"].to_numpy(
            dtype=float
        )

        invested = curve["Invested"].to_numpy(
            dtype=float
        )

        receivables = curve[
            "Total Receivables"
        ].to_numpy(dtype=float)

        assert np.isfinite(equity).all()
        assert np.isfinite(returns).all()
        assert np.all(equity > 0)

        np.testing.assert_allclose(
            equity,
            invested + cash + receivables,
            atol=1e-6,
            rtol=1e-10
        )

        assert cash.min() >= -1e-6

        assert (
            curve["Accounting Error"].abs().max()
            <= 1e-5
        )

        assert (
            curve["Missing Terminal Scenarios Used"]
            .abs().sum() == 0
        )

        annual = (
            (equity[-1] / capital)
            ** (252 / len(equity))
            - 1
        ) * 100

        std = returns.std(ddof=1)

        sharpe = (
            returns.mean() / std * np.sqrt(252)
            if std > 0 else np.nan
        )

        peak = np.maximum.accumulate(
            np.r_[capital, equity]
        )[1:]

        maximum_drawdown = (
            np.min(equity / peak - 1) * 100
        )

        return {

            "Annual Return %": float(annual),

            "Sharpe": float(sharpe),

            "Maximum Drawdown %":
                float(maximum_drawdown),

            "Final Equity": float(equity[-1]),

            "Mean Exposure %":
                float(np.mean(invested / equity) * 100),

            "Mean Cash %":
                float(np.mean(cash / equity) * 100),

            "Mean Receivables %":
                float(np.mean(receivables / equity) * 100),

            "Orders": int(curve["Orders"].sum()),

            "Costs": float(
                curve["Fees"].sum()
                + curve["Slippage"].sum()
            )
        }

    # ========================================================
    # 7. PILOT BACKTESTS
    # ========================================================

    print("\n===== BEGIN CAPITAL DEPLOYMENT PILOT =====")

    results = []

    controls_passed = 0

    blocked = []

    for number, (strategy, cap) in enumerate(
        strategies.items(), 1
    ):

        print(
            f"\n[{number}/{len(strategies)}] {strategy}",
            flush=True
        )

        original_frame = TARGETS43K7B[strategy]

        assert original_frame.index.equals(signal_dates)
        assert original_frame.columns.equals(assets)

        original = original_frame.to_numpy(
            dtype=float,
            copy=True
        )

        original_copy = original.copy()

        reference = R43K8H1[
            (R43K8H1["Strategy"] == strategy)
            & (R43K8H1["Frequency"] == frequency)
            & (R43K8H1["Scenario"] == "COMBINED_21")
        ]

        assert len(reference) == 1

        reference = reference.iloc[0]

        # Validate all original selected positions.

        for i in range(len(original)):

            selected = np.flatnonzero(
                original[i] > 1e-10
            )

            if not len(selected):
                continue

            selected_industries = (
                industry_values[i, selected]
            )

            if pd.isna(selected_industries).any():

                raise ValueError(
                    f"Missing industry | {strategy} | "
                    f"{signal_dates[i]}"
                )

            assert original[i].max() <= cap + 1e-7

            for label in np.unique(
                selected_industries.astype(str)
            ):

                mask = (
                    selected_industries.astype(str)
                    == label
                )

                assert (
                    original[i, selected[mask]].sum()
                    <= sector_cap + 1e-7
                ), (
                    strategy,
                    signal_dates[i],
                    label
                )

        for level in [None] + levels:

            if level is None:

                candidate = original.copy()

                policy_name = "ORIGINAL"

            else:

                policy_name = f"MIN_{int(level * 100)}"

                candidate = original.copy()

                # Only scheduled rows can affect execution.
                # Other targets remain identical.

                for i in range(
                    0, len(original), frequency
                ):

                    candidate[i] = expand_weights(
                        original[i],
                        industry_values[i],
                        level,
                        cap,
                        sector_cap
                    )

            np.testing.assert_array_equal(
                original,
                original_copy
            )

            assert np.isfinite(candidate).all()

            assert (
                candidate.sum(axis=1).max()
                <= 1.000001
            )

            assert np.array_equal(
                original > 1e-10,
                candidate > 1e-10
            )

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

                if level is None:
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

            values = metrics(curve)

            scheduled = curve[
                "Scheduled Rebalance"
            ].to_numpy(dtype=bool)

            expected_schedule = (
                np.arange(len(dates)) % frequency == 0
            )

            assert np.array_equal(
                scheduled,
                expected_schedule
            )

            desired_exposure = candidate[
                scheduled
            ].sum(axis=1)

            if level is None:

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

                controls_passed += 1

                attainment = np.nan

            else:

                attainment = float(
                    np.mean(
                        desired_exposure >= level - 1e-7
                    ) * 100
                )

            row = {

                "Strategy": strategy,

                "Policy": policy_name,

                "Frequency": frequency,

                "Stock Cap %": cap * 100,

                "Industry Cap %": sector_cap * 100,

                "Mean Scheduled Target %": float(
                    desired_exposure.mean() * 100
                ),

                "Target Attainment %": attainment,

                **values
            }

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

            results.append(row)

            print(
                f"{policy_name:10s}",
                "| Exposure:",
                round(values["Mean Exposure %"], 2),
                "| Return:",
                round(values["Annual Return %"], 3),
                "| Sharpe:",
                round(values["Sharpe"], 3),
                "| DD:",
                round(values["Maximum Drawdown %"], 2),
                flush=True
            )

            del candidate, curve

        np.testing.assert_array_equal(
            original_frame.to_numpy(dtype=float),
            original_copy
        )

    # ========================================================
    # 8. RESULTS
    # ========================================================

    results = pd.DataFrame(results)

    blockers = pd.DataFrame(
        blocked,
        columns=["Strategy", "Policy", "Reason"]
    )

    assert controls_passed == len(strategies)

    assert (
        len(results) + len(blockers)
        == len(strategies) * (len(levels) + 1)
    )

    print("\n===== CAPITAL POLICY COMPARISON =====")

    aggregate = (
        results.groupby("Policy", sort=False)
        .agg(
            Completed=("Strategy", "size"),
            Median_Target=("Mean Scheduled Target %", "median"),
            Median_Exposure=("Mean Exposure %", "median"),
            Median_Cash=("Mean Cash %", "median"),
            Median_Return=("Annual Return %", "median"),
            Median_Sharpe=("Sharpe", "median"),
            Median_Drawdown=("Maximum Drawdown %", "median"),
            Median_Costs=("Costs", "median"),
            Median_Equity=("Final Equity", "median"),
            Median_Return_Change=("Return Change PP", "median"),
            Median_Sharpe_Change=("Sharpe Change", "median"),
            Target_Attainment=("Target Attainment %", "median")
        )
    )

    print(
        aggregate.round(4).to_string()
    )

    print("\n===== TOP 15 BY ANNUAL RETURN =====")

    print(
        results.nlargest(
            15, "Annual Return %"
        ).round(4).to_string(index=False)
    )

    print("\n===== TOP 15 BY SHARPE =====")

    print(
        results.nlargest(
            15, "Sharpe"
        ).round(4).to_string(index=False)
    )

    print("\n===== BEST POLICY PER STRATEGY =====")

    best = results.loc[
        results.groupby("Strategy")["Sharpe"].idxmax()
    ]

    print(
        best.round(4).to_string(index=False)
    )

    print("\n===== BLOCKED CONFIGURATIONS =====")

    print(blockers.to_string(index=False))

    # ========================================================
    # 9. FINAL VALIDATION
    # ========================================================

    integrity43J5()

    assert len(COMBINED_CURVES43K8G) == 595
    assert len(R43K8H1) == 5355

    summary = {

        "status": (
            "CAPITAL_DEPLOYMENT_PILOT_COMPLETE"
            if len(blockers) == 0
            else "CAPITAL_DEPLOYMENT_PILOT_REVIEW_REQUIRED"
        ),

        "standalone_strategies": len(strategies),

        "exposure_policies": len(levels) + 1,

        "planned_configurations": 56,

        "completed_configurations": len(results),

        "blocked_configurations": len(blockers),

        "baseline_controls_passed": controls_passed,

        "original_stock_caps_preserved": True,

        "industry_cap_preserved": True,

        "original_stock_selections_preserved": True,

        "zero_exposure_signals_preserved": True,

        "leverage_used": False,

        "original_targets_modified": False,

        "original_engine_modified": False,

        "settlement_timing_hypothetical": True,

        "original_volatility_targeting_preserved": False,

        "original_regime_exposure_overridden_where_increased": True,

        "out_of_sample_validation": False,

        "results_saved_to_drive": False,

        "production_approved": False,

        "broker_execution": False,

        "elapsed_seconds": round(
            time.perf_counter() - started,
            2
        )
    }

    print("\n===== FINAL PILOT SUMMARY =====")

    print(json.dumps(summary, indent=2))

    print("\nOriginal research integrity: PASS")
    print("Broker orders submitted: 0")
    print("CELL 43K.8I.1: COMPLETE")

    return results, aggregate, blockers, summary
