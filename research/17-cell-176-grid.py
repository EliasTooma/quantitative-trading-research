# ============================================================
# CELL 43K.8J.3
# STOCK V4 - OPTIMIZED CAPITAL + REINVESTMENT GRID
# 96 ALLOCATIONS X 9 CASH POLICIES
# RESEARCH ONLY - BROKER EXECUTION DISABLED
# ============================================================

import ast
import inspect
import textwrap
import hashlib
import json
import time
import gc
import os
import numpy as np
import pandas as pd

from pathlib import Path
from datetime import datetime, timezone


def run_optimized_cash43K8J3():

    started = time.perf_counter()

    print("STOCK V4 - OPTIMIZED REINVESTMENT GRID")
    print("Broker execution: DISABLED")

    # ========================================================
    # 1. RESEARCH PROTECTION
    # ========================================================

    integrity43J5()

    assert summary43K8J2B["status"] == (
        "REINVESTMENT_ENGINE_PILOT_PASS"
    )

    assert summary43K8J1["status"] == (
        "CASH_OVERLAY_SENSITIVITY_COMPLETE"
    )

    assert len(COMBINED_CURVES43K8G) == 595

    baseline = (
        COMBINED_ALLOCATION_RESULTS43K8I5
        .copy(deep=True)
    )

    assert len(baseline) == 96

    key_cols = [
        "Strategy",
        "Position Limit",
        "Policy"
    ]

    assert not baseline.duplicated(key_cols).any()

    baseline_lookup = baseline.set_index(key_cols)

    assert callable(EXECUTE_CASH43K8J2B)

    original_engine = simulate43K8B
    original_halt_engine = simulate43K8F

    assert np.isclose(FEE38, .0001)
    assert np.isclose(SLIPPAGE38, .0005)

    print("Research prerequisites: PASS")
    print("Original research integrity: PASS")
    print("Previous allocation configurations:", len(baseline))

    # ========================================================
    # 2. EXPERIMENT SPECIFICATION
    # ========================================================

    capital = 5000.0
    frequency = 21
    stock_cap = .15
    sector_cap = .30

    limits = [6, 8, 10, 12, 15, 20]

    strategies = {
        "SINGLE_MEAN_REVERSION":
            "MEAN_REVERSION",

        "SINGLE_RISK_SECTOR":
            "RISK_SECTOR_HYBRID"
    }

    allocation_policies = {
        "ORIGINAL_EXPOSURE": None,
        "MIN_60": .60,
        "MIN_70": .70,
        "MIN_80": .80,
        "MIN_90": .90,
        "MIN_95": .95,
        "MIN_100": 1.00,
        "DYNAMIC": "DYNAMIC"
    }

    cash_policies = [
        "CASH_ZERO",
        "CASH_FIXED_2",
        "CASH_FIXED_4",
        "CASH_FIXED_5",
        "TREASURY_50",
        "TREASURY_75",
        "TREASURY_NET50",
        "TREASURY_NET25",
        "TREASURY_100"
    ]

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

    assert dates.is_unique
    assert signal_dates.is_unique
    assert assets.is_unique

    assert dates.is_monotonic_increasing
    assert (signal_dates < dates).all()

    schedule = np.arange(
        0,
        len(dates),
        frequency
    )

    assert len(schedule) == 132

    planned = (
        len(strategies)
        * len(limits)
        * len(allocation_policies)
        * len(cash_policies)
    )

    assert planned == 864

    print("\n===== EXPERIMENT SPECIFICATION =====")
    print("Strategies:", len(strategies))
    print("Position limits:", limits)
    print("Allocation policies:", len(allocation_policies))
    print("Cash policies:", len(cash_policies))
    print("Planned configurations:", planned)
    print("Execution sessions:", len(dates))
    print("Scheduled rebalances:", len(schedule))
    print("Initial capital:", capital)
    print("Maximum stock allocation:", stock_cap)
    print("Maximum industry allocation:", sector_cap)
    print("Distribution settlement: 21 sessions")
    print("Terminal settlement: 21 sessions")
    print("Settlement assumptions: HYPOTHETICAL")
    print("Leverage: DISABLED")

    # ========================================================
    # 3. REUSE ORIGINAL ALLOCATION FUNCTIONS
    # ========================================================

    allocation_source = textwrap.dedent(
        inspect.getsource(
            run_combined_allocation43K8I5
        )
    )

    allocation_hash = hashlib.sha256(
        allocation_source.encode()
    ).hexdigest()

    expected_hash = (
        "632f5200b87cec17c933e7435eb247e9"
        "26ae51e33b8a190d6e5d2aeb955332f1"
    )

    assert allocation_hash == expected_hash, (
        "Original allocation source changed.",
        allocation_hash
    )

    tree = ast.parse(allocation_source)

    required_helpers = [
        "valid_industry",
        "select_positions",
        "allocate",
        "exposure_request"
    ]

    helper_nodes = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef)
        and node.name in required_helpers
    ]

    assert len(helper_nodes) == 4

    helper_namespace = dict(
        run_combined_allocation43K8I5.__globals__
    )

    helper_namespace.update({
        "assets": assets,
        "stock_cap": stock_cap,
        "sector_cap": sector_cap,
        "np": np,
        "pd": pd
    })

    helper_module = ast.Module(
        body=helper_nodes,
        type_ignores=[]
    )

    ast.fix_missing_locations(helper_module)

    exec(
        compile(
            helper_module,
            "<verified-allocation-helpers>",
            "exec",
            dont_inherit=True
        ),
        helper_namespace
    )

    select_positions = helper_namespace[
        "select_positions"
    ]

    allocate = helper_namespace["allocate"]

    exposure_request = helper_namespace[
        "exposure_request"
    ]

    print("\n===== ALLOCATION SOURCE =====")
    print("Original allocation SHA256: PASS")
    print("Original position selection: RESTORED")
    print("Original weight allocation: RESTORED")
    print("Original exposure policies: RESTORED")

    # ========================================================
    # 4. CASH FACTORS
    # ========================================================

    factors = {}

    for policy in cash_policies:

        values = np.asarray(
            CASH_FACTORS43K8J1[policy],
            dtype=np.float64
        ).copy()

        assert values.shape == (len(dates),)
        assert np.isfinite(values).all()
        assert (values >= 0).all()
        assert values[0] == 0

        factors[policy] = values

    assert np.all(factors["CASH_ZERO"] == 0)

    treasury_rf = factors["TREASURY_100"]

    print("\n===== CASH FACTORS =====")

    for policy, values in factors.items():

        cash_wealth = capital * np.prod(
            1.0 + values
        )

        print(
            policy,
            "| Pure cash ending balance:",
            round(cash_wealth, 2)
        )

    # ========================================================
    # 5. BENCHMARK RECONCILIATION
    # ========================================================

    spy_values = (
        baseline["Annual Return %"]
        - baseline["Annual Return vs SPY PP"]
    )

    qqq_values = (
        baseline["Annual Return %"]
        - baseline["Annual Return vs QQQ PP"]
    )

    spy_cagr = float(spy_values.median())
    qqq_cagr = float(qqq_values.median())

    np.testing.assert_allclose(
        spy_values,
        spy_cagr,
        atol=1e-7,
        rtol=0
    )

    np.testing.assert_allclose(
        qqq_values,
        qqq_cagr,
        atol=1e-7,
        rtol=0
    )

    assert abs(spy_cagr - 13.416631) < .0001
    assert abs(qqq_cagr - 18.493213) < .0001

    previous_best = float(
        baseline["Annual Return %"].max()
    )

    print("\n===== BENCHMARKS =====")
    print("Previous best CAGR:", round(previous_best, 6))
    print("SPY CAGR:", round(spy_cagr, 6))
    print("QQQ CAGR:", round(qqq_cagr, 6))

    # ========================================================
    # 6. SIGNAL ALIGNMENT
    # ========================================================

    def align(frame, description):

        assert isinstance(frame, pd.DataFrame)
        assert frame.index.is_unique
        assert frame.columns.is_unique

        assert signal_dates.isin(frame.index).all(), (
            description,
            "Missing signal dates"
        )

        assert assets.isin(frame.columns).all(), (
            description,
            "Missing securities"
        )

        aligned = frame.reindex(
            index=signal_dates,
            columns=assets
        )

        assert aligned.shape == (
            len(signal_dates),
            len(assets)
        )

        return aligned

    eligible_frame = align(
        SIGNAL_ELIGIBILITY43K7,
        "Eligibility"
    )

    assert not eligible_frame.isna().any().any()

    eligible = eligible_frame.to_numpy(
        dtype=bool,
        copy=True
    )

    industries = align(
        INDUSTRY43K6C,
        "Industries"
    ).to_numpy(
        dtype=object,
        copy=True
    )

    regime_series = (
        MARKET_REGIME43K7
        .reindex(signal_dates)["Regime"]
    )

    assert regime_series.notna().all()

    assert set(regime_series.unique()).issubset({
        "BULL",
        "DEFENSIVE",
        "RECOVERY"
    })

    regimes = regime_series.to_numpy()

    print("\n===== HISTORICAL ALIGNMENT =====")
    print("Historical eligibility: PASS")
    print("Historical industry matrix: PASS")
    print("Market regimes: PASS")
    print("Signal-execution date separation: PASS")

    print(
        regime_series.iloc[schedule]
        .value_counts()
        .to_string()
    )

    # ========================================================
    # 7. INCREMENTAL PERSISTENT RESULTS
    # ========================================================

    root = Path(
        "./research_inputs"
        "/Complete_Research/stock_v4"
        "/research_experiments"
    )

    assert root.is_dir()

    output = (
        root
        / "43K8J3_optimized_reinvestment_v1"
    )

    output.mkdir(
        parents=True,
        exist_ok=True
    )

    batches = output / "verified_batches"

    batches.mkdir(exist_ok=True)

    def sha_file(path):

        h = hashlib.sha256()

        with path.open("rb") as f:

            for block in iter(
                lambda: f.read(1024 * 1024),
                b""
            ):
                h.update(block)

        return h.hexdigest()

    def sha_array(array):

        return hashlib.sha256(
            np.ascontiguousarray(array).tobytes()
        ).hexdigest()

    def save_frame(path, frame):

        clean = frame.reset_index(drop=True)

        temp = path.with_name(
            path.name + ".tmp"
        )

        clean.to_parquet(
            temp,
            index=False
        )

        pd.testing.assert_frame_equal(
            clean,
            pd.read_parquet(temp),
            check_exact=True
        )

        os.replace(temp, path)

        return sha_file(path)

    def save_json(path, obj):

        temp = path.with_name(
            path.name + ".tmp"
        )

        temp.write_text(
            json.dumps(
                obj,
                indent=2,
                sort_keys=True,
                allow_nan=False
            )
        )

        assert json.loads(
            temp.read_text()
        ) == obj

        os.replace(temp, path)

    engine_folder = Path(
        summary43K8J2B["output_directory"]
    )

    engine_manifest = json.loads(
        (
            engine_folder / "sha256_manifest.json"
        ).read_text()
    )

    for filename, digest in engine_manifest.items():

        assert sha_file(
            engine_folder / filename
        ) == digest

    specification = {
        "experiment": "43K8J3_v1",
        "allocation_source_sha256": allocation_hash,
        "strict_cash_engine_sha256":
            engine_manifest["strict_cash_engine.py"],
        "halt_cash_engine_sha256":
            engine_manifest["halt_cash_engine.py"],
        "dates_sha256": sha_array(dates.asi8),
        "signals_sha256": sha_array(signal_dates.asi8),
        "assets_sha256": hashlib.sha256(
            json.dumps(
                [str(x) for x in assets]
            ).encode()
        ).hexdigest(),
        "factor_sha256": {
            k: sha_array(v)
            for k, v in factors.items()
        },
        "initial_capital": capital,
        "frequency": frequency,
        "stock_cap": stock_cap,
        "industry_cap": sector_cap,
        "fees": float(FEE38),
        "slippage": float(SLIPPAGE38),
        "settlement_lag": 21,
        "strategies": strategies,
        "position_limits": limits,
        "allocation_policies": allocation_policies,
        "cash_policies": cash_policies,
        "spy_cagr": spy_cagr,
        "qqq_cagr": qqq_cagr
    }

    spec_path = output / "experiment_specification.json"

    if spec_path.exists():

        assert json.loads(
            spec_path.read_text()
        ) == specification, (
            "Existing experiment settings differ. "
            "Existing results preserved."
        )

        print("\nExisting experiment specification: PASS")

    else:

        save_json(spec_path, specification)

    spec_digest = sha_file(spec_path)

    print("\nPersistent experiment directory:")
    print(output)

    # ========================================================
    # 8. PERFORMANCE MEASUREMENT
    # ========================================================

    def measure(curve, policy):

        assert curve.index.equals(dates)

        equity = curve["Equity"].to_numpy(dtype=float)
        cash = curve["Cash"].to_numpy(dtype=float)
        invested = curve["Invested"].to_numpy(dtype=float)

        receivables = curve[
            "Total Receivables"
        ].to_numpy(dtype=float)

        interest = curve[
            "Cash Interest"
        ].to_numpy(dtype=float)

        assert np.isfinite(equity).all()
        assert (equity > 0).all()
        assert cash.min() >= -1e-7

        np.testing.assert_allclose(
            equity,
            cash + invested + receivables,
            atol=1e-7,
            rtol=1e-11
        )

        expected_interest = (
            np.maximum(
                np.r_[capital, cash[:-1]],
                0.0
            )
            * factors[policy]
        )

        np.testing.assert_allclose(
            interest,
            expected_interest,
            atol=1e-9,
            rtol=1e-12
        )

        assert (
            curve["Missing Terminal Scenarios Used"]
            .sum() == 0
        )

        accounting_error = float(
            curve["Accounting Error"].abs().max()
        )

        assert accounting_error < 1e-6

        returns = (
            equity / np.r_[capital, equity[:-1]]
            - 1.0
        )

        np.testing.assert_allclose(
            returns,
            curve["Daily Return"].to_numpy(),
            atol=1e-12,
            rtol=1e-10
        )

        cagr = (
            (equity[-1] / capital)
            ** (252 / len(equity))
            - 1
        ) * 100

        annual_vol = (
            returns.std(ddof=1)
            * np.sqrt(252)
            * 100
        )

        sharpe = (
            returns.mean()
            / returns.std(ddof=1)
            * np.sqrt(252)
        )

        excess = returns - treasury_rf

        sharpe_rf = (
            excess.mean()
            / excess.std(ddof=1)
            * np.sqrt(252)
        )

        wealth = np.r_[capital, equity]

        drawdown = (
            wealth / np.maximum.accumulate(wealth)
            - 1.0
        )

        mdd = float(drawdown.min() * 100)

        downside = np.sqrt(
            np.mean(np.minimum(excess, 0.0) ** 2)
        )

        sortino = (
            excess.mean()
            / downside
            * np.sqrt(252)
            if downside > 0 else np.nan
        )

        return {
            "Annual Return %": float(cagr),
            "Final Equity": float(equity[-1]),
            "Total Return %": float(
                (equity[-1] / capital - 1) * 100
            ),
            "Sharpe Zero RF": float(sharpe),
            "Sharpe Treasury RF": float(sharpe_rf),
            "Sortino Treasury RF": float(sortino),
            "Maximum Drawdown %": mdd,
            "Calmar": float(
                cagr / abs(mdd)
            ) if mdd < 0 else np.nan,
            "Volatility %": float(annual_vol),
            "Interest Earned": float(interest.sum()),
            "Mean Cash %": float(
                np.mean(cash / equity) * 100
            ),
            "Mean Exposure %": float(
                np.mean(invested / equity) * 100
            ),
            "Mean Receivables %": float(
                np.mean(receivables / equity) * 100
            ),
            "Mean Positions": float(
                curve["Positions"].mean()
            ),
            "Orders": int(curve["Orders"].sum()),
            "Costs": float(
                curve["Fees"].sum()
                + curve["Slippage"].sum()
            ),
            "Maximum Accounting Error": accounting_error,
            "Beat SPY": bool(cagr > spy_cagr),
            "Beat QQQ": bool(cagr > qqq_cagr),
            "Beat Previous Best": bool(
                cagr > previous_best + 1e-9
            ),
            "Annual Return vs SPY PP": float(
                cagr - spy_cagr
            ),
            "Annual Return vs QQQ PP": float(
                cagr - qqq_cagr
            )
        }

    # ========================================================
    # 9. BASELINE REPRODUCTION CONTROL
    # ========================================================

    def verify_original(metrics, reference):

        comparisons = {
            "Annual Return %": "Annual Return %",
            "Final Equity": "Final Equity",
            "Sharpe Zero RF": "Sharpe",
            "Maximum Drawdown %": "Maximum Drawdown %",
            "Costs": "Costs"
        }

        for new_col, old_col in comparisons.items():

            np.testing.assert_allclose(
                float(metrics[new_col]),
                float(reference[old_col]),
                atol=1e-6,
                rtol=1e-9,
                err_msg=(
                    "Allocation baseline mismatch: "
                    + new_col
                )
            )

        assert abs(
            metrics["Interest Earned"]
        ) < 1e-10

    # ========================================================
    # 10. EXECUTE GRID IN 12 INDEPENDENT BATCHES
    # ========================================================

    all_results = []

    new_simulations = 0
    resumed_rows = 0
    reused_rows = 0
    completed_batches = 0
    baseline_controls = 0

    print("\n===== STARTING OPTIMIZED GRID =====")

    for strategy, signal_name in strategies.items():

        print("\nSTRATEGY:", strategy)

        original_frame = TARGETS43K7B[strategy]

        assert original_frame.index.equals(signal_dates)
        assert original_frame.columns.equals(assets)

        original = original_frame.to_numpy(
            dtype=float,
            copy=True
        )

        assert np.isfinite(original).all()

        signal = align(
            SIGNALS43K7[signal_name],
            signal_name
        ).to_numpy(
            dtype=float,
            copy=True,
            na_value=np.nan
        )

        for limit in limits:

            batch_started = time.perf_counter()

            batch_name = f"{strategy}_LIMIT_{limit}"

            batch_path = batches / (
                batch_name + ".parquet"
            )

            receipt_path = batches / (
                batch_name + ".json"
            )

            print("\nPosition limit:", limit)

            selections = {}

            for i in schedule:

                selections[i] = select_positions(
                    original[i],
                    signal[i],
                    eligible[i],
                    industries[i],
                    limit
                )

            # Compact scheduled weights only.
            # No stock-level matrices are written to Drive.

            target_sets = {}

            target_hashes = {}

            for policy_name, policy_value in (
                allocation_policies.items()
            ):

                scheduled_weights = np.zeros(
                    (len(schedule), len(assets)),
                    dtype=np.float64
                )

                for k, i in enumerate(schedule):

                    original_exposure = float(
                        original[i].sum()
                    )

                    desired = exposure_request(
                        original_exposure,
                        regimes[i],
                        policy_value
                    )

                    weights, capacity = allocate(
                        selections[i],
                        industries[i],
                        desired
                    )

                    assert weights.max() <= stock_cap + 1e-7
                    assert weights.min() >= -1e-9
                    assert weights.sum() <= 1.0 + 1e-8

                    if original_exposure <= 1e-10:

                        assert weights.sum() <= 1e-10

                    scheduled_weights[k] = weights

                target_sets[policy_name] = scheduled_weights

                target_hashes[policy_name] = sha_array(
                    scheduled_weights
                )

            # Resume only completed and verified batches.

            if receipt_path.exists():

                receipt = json.loads(
                    receipt_path.read_text()
                )

                assert batch_path.is_file()

                assert receipt["spec_sha256"] == spec_digest
                assert receipt["target_hashes"] == target_hashes
                assert receipt["sha256"] == sha_file(batch_path)

                saved = pd.read_parquet(batch_path)

                assert len(saved) == 72

                assert not saved.duplicated(
                    key_cols + ["Cash Policy"]
                ).any()

                assert set(saved["Strategy"]) == {strategy}
                assert set(saved["Position Limit"]) == {limit}

                assert set(saved["Policy"]) == set(
                    allocation_policies
                )

                assert set(saved["Cash Policy"]) == set(
                    cash_policies
                )

                zero_saved = saved[
                    saved["Cash Policy"] == "CASH_ZERO"
                ]

                for _, row in zero_saved.iterrows():

                    reference = baseline_lookup.loc[
                        (strategy, limit, row["Policy"])
                    ]

                    verify_original(row, reference)

                    baseline_controls += 1

                all_results.append(saved)

                resumed_rows += len(saved)
                completed_batches += 1

                print(
                    "VERIFIED BATCH RESTORED:",
                    len(saved),
                    "configurations"
                )

                continue

            batch_rows = []

            # Reuse only byte-identical scheduled allocations.

            cache = {}

            for policy_name in allocation_policies:

                scheduled_weights = target_sets[policy_name]

                target_digest = target_hashes[policy_name]

                target = original.copy()

                target[schedule] = scheduled_weights

                assert np.isfinite(target).all()

                original_reference = baseline_lookup.loc[
                    (strategy, limit, policy_name)
                ]

                for cash_policy in cash_policies:

                    cache_key = (
                        target_digest,
                        cash_policy
                    )

                    if cache_key in cache:

                        metrics, accounting = cache[
                            cache_key
                        ]

                        metrics = dict(metrics)

                        reused = True
                        reused_rows += 1

                    else:

                        try:

                            curve, accounting = (
                                EXECUTE_CASH43K8J2B(
                                    target,
                                    factors[cash_policy],
                                    rebalance_frequency=21,
                                    settlement_lag=21
                                )
                            )

                        except UnresolvedAccounting43K8B as exc:

                            print("\nACCOUNTING BLOCKER")
                            print("Strategy:", strategy)
                            print("Limit:", limit)
                            print("Allocation:", policy_name)
                            print("Cash policy:", cash_policy)
                            print("Reason:", str(exc))
                            print("Completed batches preserved.")

                            raise

                        metrics = measure(
                            curve,
                            cash_policy
                        )

                        cache[cache_key] = (
                            dict(metrics),
                            accounting
                        )

                        reused = False

                        new_simulations += 1

                        del curve

                    if cash_policy == "CASH_ZERO":

                        verify_original(
                            metrics,
                            original_reference
                        )

                        baseline_controls += 1

                    row = {
                        "Strategy": strategy,
                        "Position Limit": limit,
                        "Policy": policy_name,
                        "Cash Policy": cash_policy,
                        "Accounting": accounting,
                        "Reused": reused,
                        "Target SHA256": target_digest,
                        "Original CAGR %": float(
                            original_reference["Annual Return %"]
                        ),
                        "CAGR Improvement PP": float(
                            metrics["Annual Return %"]
                            - original_reference["Annual Return %"]
                        ),
                        "Sharpe Improvement": float(
                            metrics["Sharpe Zero RF"]
                            - original_reference["Sharpe"]
                        ),
                        "Drawdown Change PP": float(
                            metrics["Maximum Drawdown %"]
                            - original_reference[
                                "Maximum Drawdown %"
                            ]
                        ),
                        "Final Equity Improvement": float(
                            metrics["Final Equity"]
                            - original_reference["Final Equity"]
                        ),
                        **metrics
                    }

                    batch_rows.append(row)

                print(
                    f"  {policy_name:19s}",
                    "| Cash policies: 9/9",
                    "| Baseline: PASS",
                    "| Treasury CAGR:",
                    round(batch_rows[-1]["Annual Return %"], 4),
                    "| Improvement:",
                    round(batch_rows[-1]["CAGR Improvement PP"], 4)
                )

                del target

            batch_results = pd.DataFrame(batch_rows)

            assert len(batch_results) == 72

            assert not batch_results.duplicated(
                key_cols + ["Cash Policy"]
            ).any()

            file_digest = save_frame(
                batch_path,
                batch_results
            )

            receipt = {
                "status": "BATCH_VERIFIED",
                "strategy": strategy,
                "limit": int(limit),
                "rows": int(len(batch_results)),
                "sha256": file_digest,
                "spec_sha256": spec_digest,
                "target_hashes": target_hashes,
                "broker_execution": False
            }

            save_json(
                receipt_path,
                receipt
            )

            assert sha_file(batch_path) == file_digest

            all_results.append(batch_results)

            completed_batches += 1

            print(
                "\nVERIFIED BATCH:",
                completed_batches,
                "/ 12",
                "| Configurations:",
                completed_batches * 72,
                "/ 864",
                "| Seconds:",
                round(time.perf_counter() - batch_started, 2),
                flush=True
            )

            del target_sets
            del selections
            del cache

            gc.collect()

    # ========================================================
    # 11. FINAL GRID RECONCILIATION
    # ========================================================

    results = pd.concat(
        all_results,
        ignore_index=True
    )

    assert len(results) == 864
    assert completed_batches == 12
    assert baseline_controls == 96

    assert not results.duplicated(
        key_cols + ["Cash Policy"]
    ).any()

    assert (
        results.groupby("Cash Policy")
        .size()
        .eq(96)
        .all()
    )

    zero_results = results[
        results["Cash Policy"] == "CASH_ZERO"
    ]

    assert len(zero_results) == 96

    assert zero_results[
        "CAGR Improvement PP"
    ].abs().max() < 1e-6

    assert results[
        "Maximum Accounting Error"
    ].max() < 1e-6

    unique = (
        results
        .drop_duplicates(
            subset=[
                "Strategy",
                "Target SHA256",
                "Cash Policy"
            ]
        )
        .reset_index(drop=True)
    )

    treasury = unique[
        unique["Cash Policy"] == "TREASURY_100"
    ].copy()

    net50 = unique[
        unique["Cash Policy"] == "TREASURY_NET50"
    ].copy()

    aggregate = (
        unique.groupby("Cash Policy")
        .agg(
            Distinct_Portfolios=("Strategy", "size"),
            Mean_CAGR=("Annual Return %", "mean"),
            Median_CAGR=("Annual Return %", "median"),
            Best_CAGR=("Annual Return %", "max"),
            Mean_Improvement_PP=("CAGR Improvement PP", "mean"),
            Median_Improvement_PP=("CAGR Improvement PP", "median"),
            Best_Sharpe=("Sharpe Zero RF", "max"),
            Mean_Sharpe_RF=("Sharpe Treasury RF", "mean"),
            Mean_Drawdown=("Maximum Drawdown %", "mean"),
            Mean_Interest=("Interest Earned", "mean"),
            Mean_Cash=("Mean Cash %", "mean"),
            SPY_Winners=("Beat SPY", "sum"),
            QQQ_Winners=("Beat QQQ", "sum")
        )
        .reset_index()
    )

    print("\n===== COMPLETE GRID =====")
    print("Configurations:", len(results))
    print("Distinct target-policy combinations:", len(unique))
    print("Original allocation controls:", baseline_controls)
    print("New simulations this invocation:", new_simulations)
    print("Rows restored from verified batches:", resumed_rows)
    print("Identical results reused this invocation:", reused_rows)

    print("\n===== CASH POLICY COMPARISON =====")

    print(
        aggregate.round(4).to_string(index=False)
    )

    display_cols = [
        "Strategy",
        "Position Limit",
        "Policy",
        "Cash Policy",
        "Annual Return %",
        "CAGR Improvement PP",
        "Sharpe Zero RF",
        "Sharpe Treasury RF",
        "Maximum Drawdown %",
        "Volatility %",
        "Final Equity",
        "Mean Cash %",
        "Interest Earned",
        "Costs",
        "Beat SPY",
        "Beat QQQ"
    ]

    print("\n===== TOP 15 FULL TREASURY RESULTS =====")

    print(
        treasury.nlargest(
            15,
            "Annual Return %"
        )[display_cols]
        .round(4)
        .to_string(index=False)
    )

    print("\n===== TOP 10 TREASURY MINUS 50 BPS =====")

    print(
        net50.nlargest(
            10,
            "Annual Return %"
        )[display_cols]
        .round(4)
        .to_string(index=False)
    )

    print("\n===== TOP TREASURY-ADJUSTED SHARPE =====")

    print(
        treasury.nlargest(
            10,
            "Sharpe Treasury RF"
        )[display_cols]
        .round(4)
        .to_string(index=False)
    )

    print("\n===== TOP ALL-SCENARIO RESULTS =====")

    print(
        unique.nlargest(
            10,
            "Annual Return %"
        )[display_cols]
        .round(4)
        .to_string(index=False)
    )

    # ========================================================
    # 12. PROTECT ORIGINAL RESEARCH
    # ========================================================

    assert simulate43K8B is original_engine
    assert simulate43K8F is original_halt_engine

    assert len(COMBINED_CURVES43K8G) == 595

    pd.testing.assert_frame_equal(
        baseline,
        COMBINED_ALLOCATION_RESULTS43K8I5,
        check_exact=True
    )

    integrity43J5()

    print("\nOriginal portfolios: PRESERVED")
    print("Original allocations: PRESERVED")
    print("Original research integrity: PASS")

    # ========================================================
    # 13. FINAL PERSISTENT RESULTS
    # ========================================================

    timestamp = datetime.now(
        timezone.utc
    ).strftime("%Y%m%d_%H%M%S_%f")

    final_dir = output / "completed" / timestamp

    final_dir.mkdir(
        parents=True,
        exist_ok=False
    )

    manifest = {}

    for filename, frame in [
        ("all_results.parquet", results),
        ("unique_results.parquet", unique),
        ("cash_aggregate.parquet", aggregate),
        ("treasury_full.parquet", treasury),
        ("treasury_net50.parquet", net50)
    ]:

        manifest[filename] = save_frame(
            final_dir / filename,
            frame
        )

        print(
            filename,
            "| Rows:", len(frame),
            "| EXACT READBACK PASS"
        )

    best = treasury.loc[
        treasury["Annual Return %"].idxmax()
    ]

    best_net = net50.loc[
        net50["Annual Return %"].idxmax()
    ]

    summary = {
        "status": "OPTIMIZED_REINVESTMENT_GRID_COMPLETE",
        "planned_configurations": planned,
        "completed_configurations": int(len(results)),
        "distinct_target_cash_combinations": int(len(unique)),
        "completed_batches": completed_batches,
        "baseline_controls_passed": baseline_controls,
        "new_simulations_this_invocation": new_simulations,
        "verified_rows_resumed": resumed_rows,
        "identical_rows_reused_this_invocation": reused_rows,
        "previous_best_cagr_pct": previous_best,
        "best_full_treasury_strategy": str(best["Strategy"]),
        "best_full_treasury_position_limit": int(
            best["Position Limit"]
        ),
        "best_full_treasury_allocation": str(best["Policy"]),
        "best_full_treasury_cagr_pct": float(
            best["Annual Return %"]
        ),
        "best_full_treasury_sharpe": float(
            best["Sharpe Zero RF"]
        ),
        "best_full_treasury_adjusted_sharpe": float(
            best["Sharpe Treasury RF"]
        ),
        "best_full_treasury_drawdown_pct": float(
            best["Maximum Drawdown %"]
        ),
        "best_full_treasury_final_equity": float(
            best["Final Equity"]
        ),
        "best_net50_cagr_pct": float(
            best_net["Annual Return %"]
        ),
        "highest_all_scenario_cagr_pct": float(
            unique["Annual Return %"].max()
        ),
        "highest_all_scenario_sharpe": float(
            unique["Sharpe Zero RF"].max()
        ),
        "spy_cagr_pct": spy_cagr,
        "qqq_cagr_pct": qqq_cagr,
        "treasury_spy_winners": int(
            treasury["Beat SPY"].sum()
        ),
        "treasury_qqq_winners": int(
            treasury["Beat QQQ"].sum()
        ),
        "net50_spy_winners": int(
            net50["Beat SPY"].sum()
        ),
        "maximum_accounting_error": float(
            results["Maximum Accounting Error"].max()
        ),
        "interest_reinvestable": True,
        "interest_on_receivables": False,
        "settlement_timing_hypothetical": True,
        "volatility_targeting_overridden": True,
        "actual_broker_interest_verified": False,
        "publication_vintage_verified": False,
        "out_of_sample_validation": False,
        "original_research_integrity_passed": True,
        "original_targets_modified": False,
        "original_engines_modified": False,
        "raw_wrds_data_copied": False,
        "security_level_tables_saved": False,
        "portfolio_metrics_saved": True,
        "individual_equity_curves_saved": False,
        "automatic_checkpoint_advanced": False,
        "production_approved": False,
        "broker_execution": False,
        "output_directory": str(final_dir),
        "elapsed_seconds": round(
            time.perf_counter() - started,
            2
        )
    }

    save_json(
        final_dir / "summary.json",
        summary
    )

    manifest["summary.json"] = sha_file(
        final_dir / "summary.json"
    )

    save_json(
        final_dir / "sha256_manifest.json",
        manifest
    )

    for filename, expected in manifest.items():

        assert sha_file(
            final_dir / filename
        ) == expected

    print("\n===== FINAL OPTIMIZED REINVESTMENT SUMMARY =====")

    print(json.dumps(summary, indent=2))

    print("\nPersistent result verification: PASS")
    print("Original research integrity: PASS")
    print("Broker orders submitted: 0")
    print("CELL 43K.8J.3: COMPLETE")

    return results, unique, aggregate, summary


(
    OPTIMIZED_CASH_RESULTS43K8J3,
    OPTIMIZED_CASH_UNIQUE43K8J3,
    OPTIMIZED_CASH_AGGREGATE43K8J3,
    summary43K8J3
) = run_optimized_cash43K8J3()