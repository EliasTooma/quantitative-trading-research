# ============================================================
# STOCK V4 - HALT-AWARE DIVERSIFICATION RECONCILIATION
# CELL 43K.8I.4B
# ============================================================

import pandas as pd
import numpy as np
import hashlib
import json
import types
import time

from pathlib import Path
from datetime import datetime, timezone


def reconcile_diversification43K8I4B():

    started = time.perf_counter()

    print("STOCK V4 - HALT-AWARE DIVERSIFICATION")
    print("Broker execution: DISABLED")

    # ========================================================
    # 1. PREFLIGHT
    # ========================================================

    integrity43J5()

    assert summary43K8I4["status"] == (
        "DIVERSIFICATION_REVIEW_REQUIRED"
    )

    assert len(DIVERSIFICATION_RESULTS43K8I4) == 14

    assert len(DIVERSIFICATION_BLOCKERS43K8I4) == 2

    assert len(COMBINED_CURVES43K8G) == 595

    assert len(HALT_CURVES43K8F) == 23

    assert callable(simulate43K8B)
    assert callable(simulate43K8F)

    assert callable(
        run_diversification43K8I4
    )

    print("Original research integrity: PASS")
    print("Previous completed results: 14")
    print("Previous blocked configurations: 2")

    # ========================================================
    # 2. VERIFY THE EXACT KNOWN EXCEPTION
    # ========================================================

    expected_exception = (
        "2015-06-09 | Unresolved held position | [76614]"
    )

    expected_blockers = {
        ("SINGLE_RISK_SECTOR", "MAX_15"),
        ("SINGLE_RISK_SECTOR", "MAX_20")
    }

    previous_blockers = (
        DIVERSIFICATION_BLOCKERS43K8I4.copy()
    )

    actual_blockers = set(
        zip(
            previous_blockers["Strategy"],
            previous_blockers["Policy"]
        )
    )

    assert actual_blockers == expected_blockers

    for reason in previous_blockers["Reason"]:

        assert str(reason).strip() == expected_exception

    print("\n===== VERIFIED HISTORICAL HALT =====")

    print("PERMNO: 76614")
    print("Ticker: REGN")
    print("Halt date: 2015-06-09")

    print(
        "Existing halt policy type:",
        type(HALT_POLICY43K8F).__name__
    )

    print("Exact blocker matching: PASS")
    print("Missing return imputation: DISABLED")
    print("Synthetic execution prices: DISABLED")

    # ========================================================
    # 3. VERIFY PREVIOUS PERSISTENT RESULTS
    # ========================================================

    previous_directory = Path(
        summary43K8I4["output_directory"]
    )

    previous_file = (
        previous_directory
        / "diversification_results.parquet"
    )

    assert previous_file.is_file()

    previous_hash = hashlib.sha256(
        previous_file.read_bytes()
    ).hexdigest()

    assert previous_hash == summary43K8I4[
        "results_sha256"
    ]

    previous_results = pd.read_parquet(
        previous_file
    )

    pd.testing.assert_frame_equal(

        previous_results.reset_index(drop=True),

        DIVERSIFICATION_RESULTS43K8I4
        .reset_index(drop=True),

        check_exact=True
    )

    print("\nPrevious result checksum: PASS")
    print("Previous result exact readback: PASS")

    # ========================================================
    # 4. CAPTURE ORIGINAL ENGINE IDENTITIES
    # ========================================================

    original_strict = simulate43K8B

    original_halt = simulate43K8F

    original_experiment = (
        run_diversification43K8I4
    )

    replay_log = []

    # ========================================================
    # 5. ISOLATED ACCOUNTING ROUTER
    # ========================================================

    def isolated_execution_router(
        data,
        targets,
        *args,
        **kwargs
    ):

        try:

            return original_strict(
                data,
                targets,
                *args,
                **kwargs
            )

        except UnresolvedAccounting43K8B as exc:

            reason = str(exc).strip()

            if reason != expected_exception:

                print(
                    "Unexpected accounting exception:",
                    reason
                )

                raise RuntimeError(
                    "Unexpected accounting exception; "
                    "halt policy not applied."
                ) from exc

            assert kwargs.get(
                "frequency", 10
            ) == 21

            assert kwargs.get(
                "missing_terminal_policy", "STRICT"
            ) == "STRICT"

            assert kwargs.get(
                "distribution_settlement_lag"
            ) == 21

            assert kwargs.get(
                "terminal_settlement_lag"
            ) == 21

            if "halt_policy" in kwargs:

                raise RuntimeError(
                    "Halt policy already supplied."
                )

            print(
                "\nVerified REGN halt encountered. "
                "Routing to existing halt-aware engine.",
                flush=True
            )

            curve = original_halt(

                data,

                targets,

                *args,

                **kwargs,

                halt_policy=HALT_POLICY43K8F
            )

            assert isinstance(curve, pd.DataFrame)

            assert len(curve) == 2766

            assert curve.index.equals(
                pd.DatetimeIndex(data["dates"])
            )

            assert (
                curve["Accounting Error"]
                .abs().max() <= 1e-5
            )

            assert (
                curve["Missing Terminal Scenarios Used"]
                .abs().sum() == 0
            )

            halt_date = pd.Timestamp("2015-06-09")

            assert halt_date in curve.index

            assert np.isfinite(
                curve.loc[halt_date, "Equity"]
            )

            assert (
                curve["Cash"].min() >= -1e-6
            )

            replay_log.append({

                "Event": "REGN_VERIFIED_HALT",

                "Date": "2015-06-09",

                "PERMNO": 76614,

                "Final Equity": float(
                    curve["Equity"].iloc[-1]
                ),

                "Maximum Accounting Error": float(
                    curve["Accounting Error"]
                    .abs().max()
                ),

                "Status": "HALT_AWARE_COMPLETE"
            })

            print("Halt-aware accounting: PASS")

            return curve

    # ========================================================
    # 6. CREATE ISOLATED EXPERIMENT NAMESPACE
    # ========================================================

    isolated_namespace = (
        original_experiment.__globals__.copy()
    )

    isolated_namespace["simulate43K8B"] = (
        isolated_execution_router
    )

    isolated_experiment = types.FunctionType(

        original_experiment.__code__,

        isolated_namespace,

        name="isolated_diversification43K8I4B",

        argdefs=original_experiment.__defaults__,

        closure=original_experiment.__closure__
    )

    isolated_experiment.__kwdefaults__ = (
        original_experiment.__kwdefaults__
    )

    assert simulate43K8B is original_strict

    assert simulate43K8F is original_halt

    assert (
        run_diversification43K8I4
        is original_experiment
    )

    print("\n===== ISOLATED ENGINE VALIDATION =====")

    print("Original strict engine preserved: PASS")
    print("Original halt engine preserved: PASS")
    print("Original experiment preserved: PASS")
    print("Isolated accounting router: READY")

    # ========================================================
    # 7. REPLAY COMPLETE EXPERIMENT
    # ========================================================

    print("\n===== BEGIN CONTROLLED REPLAY =====")

    results, blockers, replay_summary = (
        isolated_experiment()
    )

    print("\n===== RECONCILIATION VALIDATION =====")

    assert len(results) == 16

    assert len(blockers) == 0

    assert len(replay_log) == 2

    assert not results.duplicated(
        ["Strategy", "Policy"]
    ).any()

    assert (
        replay_summary["original_controls_passed"]
        == 2
    )

    # ========================================================
    # 8. INDEPENDENT PREVIOUS-RESULT RECONCILIATION
    # ========================================================

    keys = ["Strategy", "Policy"]

    previous_indexed = (
        previous_results
        .set_index(keys)
        .sort_index()
    )

    new_indexed = (
        results
        .set_index(keys)
        .sort_index()
    )

    assert previous_indexed.index.isin(
        new_indexed.index
    ).all()

    reproduced = new_indexed.loc[
        previous_indexed.index
    ]

    pd.testing.assert_frame_equal(

        previous_indexed,

        reproduced,

        check_exact=False,

        atol=1e-7,

        rtol=1e-10
    )

    maximum_equity_difference = float(

        (
            previous_indexed["Final Equity"]
            - reproduced["Final Equity"]
        ).abs().max()
    )

    resolved_keys = set(
        new_indexed.index
    ) - set(
        previous_indexed.index
    )

    assert resolved_keys == expected_blockers

    resolved = new_indexed.loc[
        sorted(resolved_keys)
    ].reset_index()

    np.testing.assert_allclose(

        np.sort(
            resolved["Final Equity"].to_numpy()
        ),

        np.sort(
            [
                r["Final Equity"]
                for r in replay_log
            ]
        ),

        rtol=1e-10,

        atol=1e-7
    )

    print("Previous configurations reproduced: 14/14")

    print(
        "Maximum final equity difference:",
        maximum_equity_difference
    )

    print("Previously blocked cases resolved: 2/2")

    print("Remaining blockers: 0")

    # ========================================================
    # 9. COMPLETED DIVERSIFICATION RESULTS
    # ========================================================

    print("\n===== NEWLY RESOLVED CONFIGURATIONS =====")

    print(
        resolved.round(4).to_string(index=False)
    )

    print("\n===== COMPLETE POSITION LIMIT COMPARISON =====")

    columns = [
        "Strategy",
        "Policy",
        "Mean Target Positions",
        "Mean Positions",
        "Annual Return %",
        "Sharpe",
        "Maximum Drawdown %",
        "Volatility %",
        "Final Equity",
        "Mean Exposure %",
        "Mean Cash %",
        "Costs",
        "Orders"
    ]

    print(
        results[columns]
        .round(4)
        .to_string(index=False)
    )

    print("\n===== BEST RETURN PER STRATEGY =====")

    best_return = results.loc[

        results.groupby(
            "Strategy"
        )["Annual Return %"].idxmax()
    ]

    print(
        best_return[columns]
        .round(4)
        .to_string(index=False)
    )

    print("\n===== BEST SHARPE PER STRATEGY =====")

    best_sharpe = results.loc[

        results.groupby(
            "Strategy"
        )["Sharpe"].idxmax()
    ]

    print(
        best_sharpe[columns]
        .round(4)
        .to_string(index=False)
    )

    print("\n===== SMALLEST DRAWDOWN PER STRATEGY =====")

    best_drawdown = results.loc[

        results.groupby(
            "Strategy"
        )["Maximum Drawdown %"].idxmax()
    ]

    print(
        best_drawdown[columns]
        .round(4)
        .to_string(index=False)
    )

    # ========================================================
    # 10. ORIGINAL DATA AND ENGINE PRESERVATION
    # ========================================================

    integrity43J5()

    assert simulate43K8B is original_strict

    assert simulate43K8F is original_halt

    assert (
        run_diversification43K8I4
        is original_experiment
    )

    assert hashlib.sha256(

        previous_file.read_bytes()

    ).hexdigest() == previous_hash

    assert len(DIVERSIFICATION_RESULTS43K8I4) == 14

    assert len(DIVERSIFICATION_BLOCKERS43K8I4) == 2

    assert len(COMBINED_CURVES43K8G) == 595

    assert len(R43K8H1) == 5355

    print("\nOriginal result files: PRESERVED")
    print("Original research integrity: PASS")

    # ========================================================
    # 11. VERIFIED RECONCILIATION RECEIPT
    # ========================================================

    output_dir = Path(
        replay_summary["output_directory"]
    )

    new_result_file = (
        output_dir
        / "diversification_results.parquet"
    )

    assert new_result_file.is_file()

    new_hash = hashlib.sha256(
        new_result_file.read_bytes()
    ).hexdigest()

    assert new_hash == replay_summary[
        "results_sha256"
    ]

    restored = pd.read_parquet(
        new_result_file
    )

    pd.testing.assert_frame_equal(

        results.reset_index(drop=True),

        restored.reset_index(drop=True),

        check_exact=True
    )

    summary = {

        "status": "DIVERSIFICATION_HALT_RECONCILIATION_PASS",

        "original_configurations": 16,

        "previously_completed": 14,

        "previously_blocked": 2,

        "previous_results_reproduced": 14,

        "halt_aware_configurations_completed": 2,

        "total_completed": 16,

        "remaining_blockers": 0,

        "maximum_equity_reconciliation_error":
            maximum_equity_difference,

        "verified_halt_events": 1,

        "missing_prices_imputed": False,

        "original_engine_modified": False,

        "original_results_modified": False,

        "original_research_integrity_passed": True,

        "portfolio_results_readback_verified": True,

        "results_sha256": new_hash,

        "settlement_timing_hypothetical": True,

        "out_of_sample_validation": False,

        "automatic_checkpoint_advanced": False,

        "broker_execution": False,

        "production_approved": False,

        "output_directory": str(output_dir),

        "elapsed_seconds": round(
            time.perf_counter() - started,
            2
        )
    }

    receipt_path = (
        output_dir
        / "halt_reconciliation_receipt.json"
    )

    with receipt_path.open("x") as f:

        json.dump(
            summary,
            f,
            indent=2
        )

    assert json.loads(
        receipt_path.read_text()
    ) == summary

    print("\n===== FINAL RECONCILIATION SUMMARY =====")

    print(json.dumps(summary, indent=2))

    print("\nAll 16 configurations completed: PASS")
    print("Original 14 configurations preserved: PASS")
    print("Previously verified halt accounting: PASS")
    print("Persistent portfolio results: VERIFIED")
    print("Broker orders submitted: 0")
    print("CELL 43K.8I.4B: COMPLETE")

    return (

        results,

        blockers,

        pd.DataFrame(replay_log),

        summary
    )


(
    DIVERSIFICATION_RESULTS43K8I4B,
    DIVERSIFICATION_BLOCKERS43K8I4B,
    DIVERSIFICATION_HALT_LOG43K8I4B,
    summary43K8I4B
) = reconcile_diversification43K8I4B()