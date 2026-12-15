# ============================================================
# STOCK V4 - EXPANDED DIVERSIFICATION BACKTESTING
# CELL 43K.8I.4
# ============================================================

import pandas as pd
import numpy as np
import hashlib
import json
import time
import gc

from pathlib import Path
from datetime import datetime, timezone


def run_diversification43K8I4():

    started = time.perf_counter()

    print("STOCK V4 - EXPANDED DIVERSIFICATION")
    print("Broker execution: DISABLED")

    # ========================================================
    # 1. PREFLIGHT
    # ========================================================

    integrity43J5()

    assert summary43K8I3["status"] == (
        "DYNAMIC_ALLOCATION_PILOT_COMPLETE"
    )

    assert len(DYNAMIC_RESULTS43K8I3) == 90
    assert len(TARGETS43K7B) == 119
    assert len(COMBINED_CURVES43K8G) == 595
    assert len(R43K8H1) == 5355

    print("Research prerequisites: PASS")
    print("Original research integrity: PASS")

    # ========================================================
    # 2. PREDECLARED RESEARCH SPECIFICATION
    # ========================================================

    strategies = {

        "SINGLE_MEAN_REVERSION":
            "MEAN_REVERSION",

        "SINGLE_RISK_SECTOR":
            "RISK_SECTOR_HYBRID"
    }

    position_limits = [
        6, 8, 10, 12, 15, 20
    ]

    frequency = 21

    capital = 5000.0

    stock_cap = 0.15

    sector_cap = 0.30

    dates = pd.DatetimeIndex(
        ENGINE_INPUTS43K8B["dates"]
    )

    signal_dates = pd.DatetimeIndex(
        ENGINE_SIGNALS43K8B
    )

    assets = pd.Index(
        ENGINE_ASSETS43K8B
    )

    assert len(dates) == 2766
    assert len(signal_dates) == 2766
    assert len(assets) == 782

    assert (signal_dates < dates).all()

    scheduled = (
        np.arange(len(dates)) % frequency == 0
    )

    scheduled_indices = np.flatnonzero(
        scheduled
    )

    assert len(scheduled_indices) == 132

    print("\n===== EXPERIMENT SPECIFICATION =====")

    print("Strategies:", list(strategies))
    print("Position limits:", position_limits)
    print("Rebalancing frequency:", frequency)
    print("Scheduled rebalances:", len(scheduled_indices))
    print("Initial capital:", capital)
    print("Stock cap:", stock_cap)
    print("Industry cap:", sector_cap)

    print("Original target exposure: PRESERVED")
    print("Original selected stocks: RETAINED")
    print("Additional candidates: SIGNAL RANKED")
    print("Weighting: CONSTRAINED EQUAL WEIGHT")
    print("Leverage: DISABLED")

    print("Distribution settlement: 21 sessions")
    print("Terminal settlement: 21 sessions")
    print("Settlement timing: HYPOTHETICAL")

    # ========================================================
    # 3. SIGNAL INVENTORY AND ALIGNMENT
    # ========================================================

    print("\n===== SIGNAL INPUT VALIDATION =====")

    print("Signal container:", type(SIGNALS43K7))

    if not hasattr(SIGNALS43K7, "keys"):

        raise TypeError(
            "Unexpected signal container structure."
        )

    print(
        "Available signals:",
        list(SIGNALS43K7.keys())
    )

    def align_frame(frame, name):

        if not isinstance(frame, pd.DataFrame):

            raise TypeError(
                f"{name} is not a DataFrame."
            )

        assert frame.index.is_unique
        assert frame.columns.is_unique

        missing_dates = signal_dates.difference(
            frame.index
        )

        missing_assets = assets.difference(
            frame.columns
        )

        if len(missing_dates) or len(missing_assets):

            raise RuntimeError(
                f"{name}: missing dates={len(missing_dates)}, "
                f"missing assets={len(missing_assets)}"
            )

        aligned = frame.reindex(
            index=signal_dates,
            columns=assets
        )

        assert aligned.shape == (2766, 782)

        print(name, "|", aligned.shape, "| PASS")

        return aligned

    industry_frame = align_frame(
        INDUSTRY43K6C,
        "Historical industry"
    )

    eligible_frame = align_frame(
        SIGNAL_ELIGIBILITY43K7,
        "Historical eligibility"
    )

    assert not eligible_frame.isna().any().any()

    eligible = eligible_frame.to_numpy(
        dtype=bool
    )

    industries = industry_frame.to_numpy()

    scores = {}

    for strategy, method in strategies.items():

        if method not in SIGNALS43K7:

            raise KeyError(
                f"Required signal unavailable: {method}"
            )

        aligned = align_frame(
            SIGNALS43K7[method],
            method
        )

        values = aligned.to_numpy(
            dtype=float,
            na_value=np.nan
        )

        valid = np.isfinite(values) & eligible

        scores[strategy] = values

        print(
            method,
            "| Mean eligible candidates:",
            round(float(valid.sum(axis=1).mean()), 3),
            "| Maximum:",
            int(valid.sum(axis=1).max()),
            "| Minimum:",
            int(valid.sum(axis=1).min())
        )

    # ========================================================
    # 4. INDUSTRY VALIDATION
    # ========================================================

    def valid_industry(value):

        if pd.isna(value):
            return False

        return str(value).strip().upper() not in {
            "",
            "NAN",
            "UNKNOWN",
            "NOAVAIL",
            "<NA>"
        }

    # ========================================================
    # 5. CONSTRAINED EQUAL WEIGHT ALLOCATION
    # ========================================================

    def constrained_equal_weights(
        selected,
        industry_row,
        exposure
    ):

        result = np.zeros(
            len(assets),
            dtype=float
        )

        if exposure <= 1e-12:
            return result

        if not len(selected):

            raise ValueError(
                "Positive exposure without selected assets."
            )

        labels = np.asarray([
            str(industry_row[j]).strip()
            for j in selected
        ])

        groups = [
            np.flatnonzero(labels == label)
            for label in np.unique(labels)
        ]

        w = np.zeros(len(selected), dtype=float)

        for _ in range(100):

            remaining = exposure - w.sum()

            if remaining <= 1e-10:
                break

            room = np.maximum(
                stock_cap - w,
                0.0
            )

            for group in groups:

                sector_room = (
                    sector_cap
                    - float(w[group].sum())
                )

                if sector_room <= 1e-10:
                    room[group] = 0.0

            active = room > 1e-10

            if not active.any():
                break

            increments = np.zeros_like(w)

            increments[active] = (
                remaining / active.sum()
            )

            increments = np.minimum(
                increments,
                room
            )

            for group in groups:

                sector_room = max(
                    sector_cap
                    - float(w[group].sum()),
                    0.0
                )

                requested = float(
                    increments[group].sum()
                )

                if requested > sector_room:

                    increments[group] *= (
                        sector_room / requested
                    )

            if increments.sum() < 1e-12:
                break

            w += increments

        result[selected] = w

        if abs(result.sum() - exposure) > 1e-7:

            raise ValueError(
                "Unable to preserve exposure under constraints."
            )

        assert result.min() >= -1e-9

        assert (
            result.max()
            <= stock_cap + 1e-7
        )

        for group in groups:

            assert (
                w[group].sum()
                <= sector_cap + 1e-7
            )

        return result

    # ========================================================
    # 6. ALLOCATION UNIT TESTS
    # ========================================================

    print("\n===== ALLOCATION UNIT TESTS =====")

    synthetic_industries = np.array(
        ["A", "B", "C", "D", "E", "F"]
    )

    test = constrained_equal_weights(
        np.arange(6),
        synthetic_industries,
        0.60
    )

    np.testing.assert_allclose(
        test[:6],
        np.repeat(0.10, 6),
        atol=1e-9
    )

    print("Equal allocation test: PASS")

    synthetic_industries = np.array(
        ["A", "A", "A", "B", "C", "D"]
    )

    test = constrained_equal_weights(
        np.arange(6),
        synthetic_industries,
        0.75
    )

    assert test[:3].sum() <= 0.30 + 1e-8
    assert abs(test.sum() - 0.75) < 1e-8
    assert test.max() <= 0.15 + 1e-8

    print("Industry concentration test: PASS")

    test = constrained_equal_weights(
        np.array([], dtype=int),
        np.array([]),
        0.0
    )

    assert test.sum() == 0

    print("Zero exposure test: PASS")

    # ========================================================
    # 7. DIVERSIFICATION TARGET CONSTRUCTION
    # ========================================================

    def build_diversified_targets(
        original,
        signal_scores,
        limit,
        reweight_only=False
    ):

        candidate = original.copy()

        observations = []

        for i in scheduled_indices:

            original_row = original[i]

            original_selected = np.flatnonzero(
                original_row > 1e-10
            )

            exposure = float(original_row.sum())

            if exposure <= 1e-10:

                observations.append({
                    "Original Positions": 0,
                    "New Positions": 0,
                    "Additional Positions": 0,
                    "Available Candidates": 0,
                    "Exposure": 0.0
                })

                continue

            assert len(original_selected) <= limit

            for j in original_selected:

                if not valid_industry(industries[i, j]):

                    raise ValueError(
                        f"Missing original industry: "
                        f"{signal_dates[i]}"
                    )

            selected = list(original_selected)

            valid = (

                np.isfinite(signal_scores[i])

                & eligible[i]
            )

            candidates = np.flatnonzero(valid)

            ranked = candidates[
                np.argsort(
                    -signal_scores[i, candidates],
                    kind="stable"
                )
            ]

            if not reweight_only:

                original_set = set(selected)

                for j in ranked:

                    if len(selected) >= limit:
                        break

                    if j in original_set:
                        continue

                    if not valid_industry(
                        industries[i, j]
                    ):
                        continue

                    selected.append(int(j))

            selected = np.asarray(
                selected,
                dtype=int
            )

            weights = constrained_equal_weights(

                selected,

                industries[i],

                exposure
            )

            candidate[i] = weights

            new_selected = np.flatnonzero(
                weights > 1e-10
            )

            additions = np.setdiff1d(
                new_selected,
                original_selected
            )

            assert set(original_selected).issubset(
                set(new_selected)
            )

            assert len(new_selected) <= limit

            if len(additions):

                assert eligible[i, additions].all()

                assert np.isfinite(
                    signal_scores[i, additions]
                ).all()

            np.testing.assert_allclose(

                candidate[i].sum(),

                original_row.sum(),

                rtol=0,

                atol=1e-7
            )

            observations.append({

                "Original Positions":
                    len(original_selected),

                "New Positions":
                    len(new_selected),

                "Additional Positions":
                    len(additions),

                "Available Candidates":
                    len(candidates),

                "Exposure": exposure
            })

        np.testing.assert_array_equal(
            candidate[~scheduled],
            original[~scheduled]
        )

        np.testing.assert_allclose(
            candidate.sum(axis=1),
            original.sum(axis=1),
            atol=1e-7,
            rtol=0
        )

        assert np.isfinite(candidate).all()

        assert candidate.min() >= -1e-9

        assert (
            candidate.sum(axis=1).max()
            <= 1.000001
        )

        return candidate, pd.DataFrame(observations)

    # ========================================================
    # 8. PERFORMANCE METRICS
    # ========================================================

    def calculate_metrics(curve):

        assert len(curve) == 2766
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

        cash = curve["Cash"].to_numpy(dtype=float)

        invested = curve[
            "Invested"
        ].to_numpy(dtype=float)

        receivables = curve[
            "Total Receivables"
        ].to_numpy(dtype=float)

        assert np.isfinite(equity).all()
        assert np.isfinite(returns).all()
        assert (equity > 0).all()
        assert cash.min() >= -1e-6

        np.testing.assert_allclose(
            equity,
            cash + invested + receivables,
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
            curve["Missing Terminal Scenarios Used"]
            .abs().sum() == 0
        )

        assert (
            curve["Accounting Error"]
            .abs().max() < 1e-5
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

        peaks = np.maximum.accumulate(
            np.r_[capital, equity]
        )[1:]

        drawdown = (
            np.min(equity / peaks - 1) * 100
        )

        return {

            "Annual Return %": float(annual),

            "Sharpe": float(sharpe),

            "Maximum Drawdown %": float(drawdown),

            "Volatility %": float(
                std * np.sqrt(252) * 100
            ),

            "Final Equity": float(equity[-1]),

            "Mean Exposure %": float(
                np.mean(invested / equity) * 100
            ),

            "Mean Cash %": float(
                np.mean(cash / equity) * 100
            ),

            "Mean Positions": float(
                curve["Positions"].mean()
            ),

            "Orders": int(
                curve["Orders"].sum()
            ),

            "Costs": float(
                curve["Fees"].sum()
                + curve["Slippage"].sum()
            )
        }

    # ========================================================
    # 9. HISTORICAL EXECUTION
    # ========================================================

    print("\n===== BEGIN DIVERSIFICATION BACKTESTS =====")

    rows = []
    blocked = []
    controls = 0

    for strategy, method in strategies.items():

        print("\nSTRATEGY:", strategy)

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

        policies = [
            ("ORIGINAL", None),
            ("REWEIGHT_ONLY", None)
        ] + [
            (f"MAX_{n}", n)
            for n in position_limits
        ]

        for policy, limit in policies:

            if policy == "ORIGINAL":

                candidate = original.copy()

                mean_target_positions = float(
                    np.count_nonzero(
                        candidate[scheduled] > 1e-10,
                        axis=1
                    ).mean()
                )

                mean_additions = 0.0

            else:

                candidate, audit = (
                    build_diversified_targets(

                        original,

                        scores[strategy],

                        (
                            limit
                            if limit is not None
                            else 6
                        ),

                        reweight_only=(
                            policy == "REWEIGHT_ONLY"
                        )
                    )
                )

                mean_target_positions = float(
                    audit["New Positions"].mean()
                )

                mean_additions = float(
                    audit["Additional Positions"].mean()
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

                if policy == "ORIGINAL":
                    raise

                blocked.append({

                    "Strategy": strategy,

                    "Policy": policy,

                    "Reason": str(exc)
                })

                print(
                    policy,
                    "| ACCOUNTING REVIEW REQUIRED",
                    "|", str(exc)
                )

                continue

            metrics = calculate_metrics(curve)

            if policy == "ORIGINAL":

                for field in [
                    "Annual Return %",
                    "Sharpe",
                    "Maximum Drawdown %",
                    "Final Equity"
                ]:

                    np.testing.assert_allclose(

                        metrics[field],

                        reference[field],

                        atol=1e-7,

                        rtol=1e-10
                    )

                controls += 1

            result = {

                "Strategy": strategy,

                "Policy": policy,

                "Mean Target Positions":
                    mean_target_positions,

                "Mean Additional Positions":
                    mean_additions,

                **metrics,

                "Return Change PP": float(
                    metrics["Annual Return %"]
                    - reference["Annual Return %"]
                ),

                "Sharpe Change": float(
                    metrics["Sharpe"]
                    - reference["Sharpe"]
                ),

                "Drawdown Change PP": float(
                    metrics["Maximum Drawdown %"]
                    - reference["Maximum Drawdown %"]
                ),

                "Beat SPY": bool(
                    metrics["Annual Return %"]
                    > SPY43K8H1
                ),

                "Beat QQQ": bool(
                    metrics["Annual Return %"]
                    > QQQ43K8H1
                )
            }

            rows.append(result)

            print(
                f"{policy:16s}",
                "| Positions:",
                round(metrics["Mean Positions"], 2),
                "| Return:",
                round(metrics["Annual Return %"], 3),
                "| Sharpe:",
                round(metrics["Sharpe"], 3),
                "| DD:",
                round(metrics["Maximum Drawdown %"], 2),
                flush=True
            )

            del candidate, curve

        assert hashlib.sha256(

            TARGETS43K7B[strategy]
            .to_numpy(dtype=float)
            .tobytes()

        ).hexdigest() == original_hash

        del original
        gc.collect()

    # ========================================================
    # 10. RESULT COMPARISON
    # ========================================================

    results = pd.DataFrame(rows)

    blockers = pd.DataFrame(
        blocked,
        columns=["Strategy", "Policy", "Reason"]
    )

    assert controls == 2

    assert len(results) + len(blockers) == 16

    print("\n===== COMPLETE DIVERSIFICATION RESULTS =====")

    print(
        results.round(4).to_string(index=False)
    )

    print("\n===== ANNUAL RETURN BY POSITION LIMIT =====")

    print(
        results.pivot(

            index="Policy",

            columns="Strategy",

            values="Annual Return %"

        ).round(4).to_string()
    )

    print("\n===== SHARPE BY POSITION LIMIT =====")

    print(
        results.pivot(

            index="Policy",

            columns="Strategy",

            values="Sharpe"

        ).round(4).to_string()
    )

    print("\n===== MAXIMUM DRAWDOWN BY POSITION LIMIT =====")

    print(
        results.pivot(

            index="Policy",

            columns="Strategy",

            values="Maximum Drawdown %"

        ).round(4).to_string()
    )

    print("\n===== ACCOUNTING BLOCKERS =====")

    print(blockers.to_string(index=False))

    # ========================================================
    # 11. SAVE PORTFOLIO-LEVEL RESULTS
    # ========================================================

    integrity43J5()

    timestamp = datetime.now(
        timezone.utc
    ).strftime("%Y%m%d_%H%M%S_%f")

    root = Path(
        "research_output/"
        "stock_v4/research_experiments/"
        "43K8I4_diversification_v1"
    ) / timestamp

    root.mkdir(
        parents=True,
        exist_ok=False
    )

    result_path = root / "diversification_results.parquet"

    results.to_parquet(
        result_path,
        index=False
    )

    restored = pd.read_parquet(result_path)

    pd.testing.assert_frame_equal(
        results,
        restored,
        check_exact=True
    )

    digest = hashlib.sha256(
        result_path.read_bytes()
    ).hexdigest()

    print("\nPortfolio results: EXACT READBACK PASS")

    # ========================================================
    # 12. FINAL SUMMARY
    # ========================================================

    summary = {

        "status": (
            "DIVERSIFICATION_PILOT_COMPLETE"
            if len(blockers) == 0
            else "DIVERSIFICATION_REVIEW_REQUIRED"
        ),

        "strategies": 2,

        "position_limits": position_limits,

        "original_controls": 2,

        "reweighting_controls": 2,

        "planned_configurations": 16,

        "completed_configurations": len(results),

        "blocked_configurations": len(blockers),

        "original_controls_passed": controls,

        "original_target_exposure_preserved": True,

        "original_holdings_retained_in_targets": True,

        "new_stock_selections_tested": True,

        "industry_cap": sector_cap,

        "individual_stock_cap": stock_cap,

        "original_engine_modified": False,

        "original_targets_modified": False,

        "historical_settlement_hypothetical": True,

        "out_of_sample_validation": False,

        "results_sha256": digest,

        "output_directory": str(root),

        "production_approved": False,

        "broker_execution": False,

        "elapsed_seconds": round(
            time.perf_counter() - started,
            2
        )
    }

    (root / "experiment_receipt.json").write_text(
        json.dumps(summary, indent=2)
    )

    print("\n===== FINAL DIVERSIFICATION SUMMARY =====")

    print(json.dumps(summary, indent=2))

    print("\nOriginal research integrity: PASS")
    print("Portfolio results saved: PASS")
    print("Broker orders submitted: 0")
    print("CELL 43K.8I.4: COMPLETE")

    return results, blockers, summary


(
    DIVERSIFICATION_RESULTS43K8I4,
    DIVERSIFICATION_BLOCKERS43K8I4,
    summary43K8I4
) = run_diversification43K8I4()