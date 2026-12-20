# ============================================================
# CELL 43K.8K.2
# STOCK V4 - DYNAMIC EXPOSURE MATCHING
# AND PRELIMINARY PERFORMANCE ATTRIBUTION
# ============================================================

import ast
import inspect
import textwrap
import hashlib
import json
import time
import numpy as np
import pandas as pd

from pathlib import Path
from datetime import datetime, timezone


def run_dynamic_matching43K8K2():

    started = time.perf_counter()

    print("STOCK V4 - DYNAMIC EXPOSURE MATCHING")
    print("Broker execution: DISABLED")

    integrity43J5()

    assert summary43K8K1B["status"] == (
        "AVERAGE_EXPOSURE_MATCHING_COMPLETE"
    )

    assert len(MATCHED_RESULTS43K8K1B) == 1104
    assert len(OPTIMIZED_CASH_RESULTS43K8J3) == 864
    assert len(COMBINED_CURVES43K8G) == 595

    assert callable(EXECUTE_CASH43K8J2B)

    print("Previous benchmark analysis: PASS")
    print("Original research integrity: PASS")

    # ========================================================
    # 1. EXPERIMENT SPECIFICATION
    # ========================================================

    capital = 5000.0

    frequency = 21
    stock_cap = .15
    sector_cap = .30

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

    schedule = np.arange(
        0,
        len(dates),
        frequency
    )

    assert len(schedule) == 132

    configurations = [
        ("SINGLE_MEAN_REVERSION", 6, "MIN_70"),
        ("SINGLE_MEAN_REVERSION", 6, "MIN_80"),
        ("SINGLE_MEAN_REVERSION", 6, "MIN_90"),
        ("SINGLE_MEAN_REVERSION", 15, "MIN_100"),
        ("SINGLE_RISK_SECTOR", 6, "MIN_90")
    ]

    signal_map = {
        "SINGLE_MEAN_REVERSION": "MEAN_REVERSION",
        "SINGLE_RISK_SECTOR": "RISK_SECTOR_HYBRID"
    }

    policy_map = {
        "MIN_70": .70,
        "MIN_80": .80,
        "MIN_90": .90,
        "MIN_100": 1.00
    }

    cash_policy = "TREASURY_100"

    cash_factors = np.asarray(
        CASH_FACTORS43K8J1[cash_policy],
        dtype=float
    ).copy()

    assert cash_factors.shape == (2766,)
    assert np.isfinite(cash_factors).all()
    assert cash_factors[0] == 0

    benchmarks = {
        symbol: np.asarray(
            VERIFIED_BENCHMARK_RETURNS43K8K1B[symbol],
            dtype=float
        ).copy()
        for symbol in ["SPY", "QQQ"]
    }

    for symbol, r in benchmarks.items():

        assert r.shape == (2766,)
        assert np.isfinite(r).all()

        annual = (
            np.exp(
                np.log1p(r).sum() * 252 / len(r)
            ) - 1
        ) * 100

        expected = summary43K8J3[
            symbol.lower() + "_cagr_pct"
        ]

        assert abs(annual - expected) < 1e-6

        print(
            symbol,
            "| Original return reconciliation: PASS"
        )

    print("\n===== RESEARCH SPECIFICATION =====")
    print("Configurations:", len(configurations))
    print("Trading sessions:", len(dates))
    print("Scheduled rebalances:", len(schedule))
    print("Cash policy:", cash_policy)
    print("Exposure convention: PRIOR CLOSE")
    print("First session: PRIOR SIGNAL TARGET")
    print("Matched benchmark costs: ZERO")
    print("Strategy transaction costs: ENABLED")
    print("Interest on receivables: DISABLED")

    # ========================================================
    # 2. ORIGINAL PORTFOLIO CONSTRUCTION HELPERS
    # ========================================================

    source = textwrap.dedent(
        inspect.getsource(
            run_combined_allocation43K8I5
        )
    )

    source_digest = hashlib.sha256(
        source.encode()
    ).hexdigest()

    assert source_digest == (
        "632f5200b87cec17c933e7435eb247e9"
        "26ae51e33b8a190d6e5d2aeb955332f1"
    )

    tree = ast.parse(source)

    names = [
        "valid_industry",
        "select_positions",
        "allocate",
        "exposure_request"
    ]

    nodes = [
        node for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef)
        and node.name in names
    ]

    assert len(nodes) == 4

    namespace = dict(
        run_combined_allocation43K8I5.__globals__
    )

    namespace.update({
        "np": np,
        "pd": pd,
        "assets": assets,
        "stock_cap": stock_cap,
        "sector_cap": sector_cap
    })

    module = ast.Module(
        body=nodes,
        type_ignores=[]
    )

    ast.fix_missing_locations(module)

    exec(
        compile(
            module,
            "<dynamic-matching-allocation>",
            "exec",
            dont_inherit=True
        ),
        namespace
    )

    select_positions = namespace["select_positions"]
    allocate = namespace["allocate"]
    exposure_request = namespace["exposure_request"]

    print("\nOriginal allocation functions: PASS")

    # ========================================================
    # 3. RESEARCH INPUTS
    # ========================================================

    def aligned(frame):

        assert frame.index.is_unique
        assert frame.columns.is_unique

        assert signal_dates.isin(frame.index).all()
        assert assets.isin(frame.columns).all()

        return frame.reindex(
            index=signal_dates,
            columns=assets
        )

    eligibility_frame = aligned(
        SIGNAL_ELIGIBILITY43K7
    )

    assert not eligibility_frame.isna().any().any()

    eligible = eligibility_frame.to_numpy(
        dtype=bool,
        copy=True
    )

    industries = aligned(
        INDUSTRY43K6C
    ).to_numpy(
        dtype=object,
        copy=True
    )

    regimes = (
        MARKET_REGIME43K7
        .reindex(signal_dates)["Regime"]
    )

    assert regimes.notna().all()

    regimes = regimes.to_numpy()

    signals = {}

    for strategy, signal_name in signal_map.items():

        signals[strategy] = aligned(
            SIGNALS43K7[signal_name]
        ).to_numpy(
            dtype=float,
            copy=True,
            na_value=np.nan
        )

    reference = (
        OPTIMIZED_CASH_RESULTS43K8J3
        .copy(deep=True)
    )

    reference = reference[
        reference["Cash Policy"] == cash_policy
    ].set_index([
        "Strategy",
        "Position Limit",
        "Policy"
    ])

    assert reference.index.is_unique

    print("Historical inputs aligned: PASS")

    # ========================================================
    # 4. PERFORMANCE METRICS
    # ========================================================

    def metrics(r):

        r = np.asarray(r, dtype=float)

        assert np.isfinite(r).all()
        assert (r > -1).all()
        assert len(r) == len(dates)

        wealth = capital * np.cumprod(1 + r)

        full = np.r_[capital, wealth]

        dd = (
            full / np.maximum.accumulate(full)
            - 1
        )

        excess = r - cash_factors

        cagr = (
            (wealth[-1] / capital)
            ** (252 / len(r))
            - 1
        ) * 100

        return {
            "CAGR": float(cagr),
            "Final Equity": float(wealth[-1]),
            "Volatility": float(
                r.std(ddof=1) * np.sqrt(252) * 100
            ),
            "Sharpe Zero": float(
                r.mean()
                / r.std(ddof=1)
                * np.sqrt(252)
            ),
            "Sharpe RF": float(
                excess.mean()
                / excess.std(ddof=1)
                * np.sqrt(252)
            ),
            "Drawdown": float(dd.min() * 100)
        }

    # ========================================================
    # 5. RECONSTRUCT FIVE PORTFOLIOS
    # ========================================================

    results = []
    curves = {}
    matched_paths = []
    annual_rows = []
    controls = []

    print("\n===== PORTFOLIO RECONSTRUCTION =====")

    for number, configuration in enumerate(
        configurations, 1
    ):

        strategy, limit, policy = configuration

        print(
            f"\n[{number}/{len(configurations)}]",
            strategy,
            "| Limit:", limit,
            "| Policy:", policy,
            flush=True
        )

        original_frame = TARGETS43K7B[strategy]

        assert original_frame.index.equals(signal_dates)
        assert original_frame.columns.equals(assets)

        original = original_frame.to_numpy(
            dtype=float,
            copy=True
        )

        target = original.copy()

        signal = signals[strategy]

        for i in schedule:

            selected = select_positions(
                original[i],
                signal[i],
                eligible[i],
                industries[i],
                limit
            )

            desired = exposure_request(
                float(original[i].sum()),
                regimes[i],
                policy_map[policy]
            )

            weights, capacity = allocate(
                selected,
                industries[i],
                desired
            )

            assert weights.sum() <= 1.0 + 1e-8
            assert weights.max() <= stock_cap + 1e-7
            assert weights.min() >= -1e-9

            target[i] = weights

        ref = reference.loc[configuration]

        target_hash = hashlib.sha256(
            np.ascontiguousarray(
                target[schedule]
            ).tobytes()
        ).hexdigest()

        assert target_hash == ref["Target SHA256"], (
            "Scheduled target fingerprint mismatch",
            configuration
        )

        curve, accounting = EXECUTE_CASH43K8J2B(
            target,
            cash_factors,
            rebalance_frequency=21,
            settlement_lag=21
        )

        assert curve.index.equals(dates)

        equity = curve["Equity"].to_numpy(dtype=float)

        cash = curve["Cash"].to_numpy(dtype=float)

        invested = curve["Invested"].to_numpy(dtype=float)

        receivables = curve[
            "Total Receivables"
        ].to_numpy(dtype=float)

        portfolio_returns = (
            equity / np.r_[capital, equity[:-1]]
            - 1
        )

        np.testing.assert_allclose(
            invested + cash + receivables,
            equity,
            atol=1e-7,
            rtol=1e-11
        )

        strategy_metrics = metrics(portfolio_returns)

        for metric, column in [
            ("CAGR", "Annual Return %"),
            ("Final Equity", "Final Equity"),
            ("Sharpe Zero", "Sharpe Zero RF"),
            ("Sharpe RF", "Sharpe Treasury RF"),
            ("Drawdown", "Maximum Drawdown %"),
            ("Volatility", "Volatility %")
        ]:

            np.testing.assert_allclose(
                strategy_metrics[metric],
                float(ref[column]),
                atol=1e-6,
                rtol=1e-9
            )

        assert accounting == ref["Accounting"]

        assert (
            curve["Accounting Error"]
            .abs()
            .max() < 1e-6
        )

        assert (
            curve["Missing Terminal Scenarios Used"]
            .sum() == 0
        )

        curves[configuration] = curve.copy()

        controls.append({
            "Strategy": strategy,
            "Position Limit": limit,
            "Policy": policy,
            "Target Hash Verified": True,
            "Metrics Verified": True,
            "Accounting": accounting
        })

        print("Target fingerprint: PASS")
        print("Previous performance reproduction: PASS")

        # ====================================================
        # 6. TIME-VARYING EXPOSURE
        # ====================================================

        observed_equity_weight = invested / equity
        observed_cash_weight = cash / equity

        observed_receivable_weight = (
            receivables / equity
        )

        # First allocation is known from prior signal.
        # Future realized holdings are not used.

        initial_equity_weight = float(
            np.clip(target[0].sum(), 0, 1)
        )

        lagged_equity = np.r_[
            initial_equity_weight,
            observed_equity_weight[:-1]
        ]

        lagged_cash = np.r_[
            1.0 - initial_equity_weight,
            observed_cash_weight[:-1]
        ]

        lagged_receivables = np.r_[
            0.0,
            observed_receivable_weight[:-1]
        ]

        np.testing.assert_allclose(
            lagged_equity
            + lagged_cash
            + lagged_receivables,
            1.0,
            atol=1e-8,
            rtol=0
        )

        assert lagged_equity.min() >= -1e-8
        assert lagged_cash.min() >= -1e-8
        assert lagged_receivables.min() >= -1e-8

        assert lagged_equity.max() <= 1.0 + 1e-8

        np.testing.assert_array_equal(
            lagged_equity[1:],
            observed_equity_weight[:-1]
        )

        np.testing.assert_array_equal(
            lagged_cash[1:],
            observed_cash_weight[:-1]
        )

        print("Prior-close exposure alignment: PASS")

        # ====================================================
        # 7. MATCHED BENCHMARKS
        # ====================================================

        for symbol, benchmark_r in benchmarks.items():

            dynamic_r = (
                lagged_equity * benchmark_r
                + lagged_cash * cash_factors
            )

            dynamic_metrics = metrics(dynamic_r)

            static_row = MATCHED_RESULTS43K8K1B.loc[
                (
                    MATCHED_RESULTS43K8K1B["Strategy"]
                    == strategy
                )
                & (
                    MATCHED_RESULTS43K8K1B["Position Limit"]
                    == limit
                )
                & (
                    MATCHED_RESULTS43K8K1B["Policy"]
                    == policy
                )
                & (
                    MATCHED_RESULTS43K8K1B["Cash Policy"]
                    == cash_policy
                )
                & (
                    MATCHED_RESULTS43K8K1B["Benchmark"]
                    == symbol
                )
            ]

            assert len(static_row) == 1

            static_row = static_row.iloc[0]

            static_cagr = float(
                static_row["Matched CAGR %"]
            )

            dynamic_cagr = dynamic_metrics["CAGR"]

            strategy_cagr = strategy_metrics["CAGR"]

            timing_difference = (
                dynamic_cagr - static_cagr
            )

            residual_difference = (
                strategy_cagr - dynamic_cagr
            )

            total_difference = (
                strategy_cagr - static_cagr
            )

            np.testing.assert_allclose(
                timing_difference + residual_difference,
                total_difference,
                atol=1e-10,
                rtol=0
            )

            daily_active = (
                portfolio_returns - dynamic_r
            )

            tracking_error = (
                daily_active.std(ddof=1)
                * np.sqrt(252)
            )

            information_ratio = (
                daily_active.mean()
                / daily_active.std(ddof=1)
                * np.sqrt(252)
                if tracking_error > 0
                else np.nan
            )

            active_win_rate = float(
                (daily_active > 0).mean() * 100
            )

            row = {
                "Strategy": strategy,
                "Position Limit": limit,
                "Policy": policy,
                "Benchmark": symbol,
                "Equity Exposure %": float(
                    lagged_equity.mean() * 100
                ),
                "Cash Exposure %": float(
                    lagged_cash.mean() * 100
                ),
                "Strategy CAGR %": strategy_cagr,
                "Static Benchmark CAGR %": static_cagr,
                "Dynamic Benchmark CAGR %": dynamic_cagr,
                "Total Static Advantage PP":
                    total_difference,
                "Exposure Timing Difference PP":
                    timing_difference,
                "Residual Advantage PP":
                    residual_difference,
                "Strategy Sharpe RF":
                    strategy_metrics["Sharpe RF"],
                "Dynamic Sharpe RF":
                    dynamic_metrics["Sharpe RF"],
                "Sharpe Difference": (
                    strategy_metrics["Sharpe RF"]
                    - dynamic_metrics["Sharpe RF"]
                ),
                "Strategy Drawdown %":
                    strategy_metrics["Drawdown"],
                "Dynamic Drawdown %":
                    dynamic_metrics["Drawdown"],
                "Drawdown Improvement PP": (
                    strategy_metrics["Drawdown"]
                    - dynamic_metrics["Drawdown"]
                ),
                "Strategy Volatility %":
                    strategy_metrics["Volatility"],
                "Dynamic Volatility %":
                    dynamic_metrics["Volatility"],
                "Tracking Error %":
                    tracking_error * 100,
                "Information Ratio":
                    information_ratio,
                "Positive Active Days %":
                    active_win_rate,
                "Strategy Final Equity":
                    strategy_metrics["Final Equity"],
                "Dynamic Final Equity":
                    dynamic_metrics["Final Equity"],
                "Beat Dynamic Return":
                    strategy_cagr > dynamic_cagr,
                "Beat Dynamic Sharpe": (
                    strategy_metrics["Sharpe RF"]
                    > dynamic_metrics["Sharpe RF"]
                ),
                "Smaller Drawdown": (
                    strategy_metrics["Drawdown"]
                    > dynamic_metrics["Drawdown"]
                )
            }

            results.append(row)

            matched_paths.append(
                pd.DataFrame({
                    "Date": dates,
                    "Strategy": strategy,
                    "Position Limit": limit,
                    "Policy": policy,
                    "Benchmark": symbol,
                    "Strategy Equity": equity,
                    "Matched Equity": (
                        capital
                        * np.cumprod(1 + dynamic_r)
                    ),
                    "Strategy Return":
                        portfolio_returns,
                    "Matched Return": dynamic_r,
                    "Equity Weight": lagged_equity,
                    "Cash Weight": lagged_cash,
                    "Receivable Weight":
                        lagged_receivables
                })
            )

            for year in sorted(dates.year.unique()):

                mask = dates.year == year

                annual_strategy = (
                    np.prod(
                        1 + portfolio_returns[mask]
                    ) - 1
                ) * 100

                annual_benchmark = (
                    np.prod(
                        1 + dynamic_r[mask]
                    ) - 1
                ) * 100

                annual_rows.append({
                    "Strategy": strategy,
                    "Position Limit": limit,
                    "Policy": policy,
                    "Benchmark": symbol,
                    "Year": int(year),
                    "Strategy Return %":
                        float(annual_strategy),
                    "Matched Return %":
                        float(annual_benchmark),
                    "Excess Return PP": float(
                        annual_strategy
                        - annual_benchmark
                    ),
                    "Winner": bool(
                        annual_strategy
                        > annual_benchmark
                    )
                })

            print(
                symbol,
                "| Matched CAGR:",
                round(dynamic_cagr, 4),
                "| Residual advantage:",
                round(residual_difference, 4),
                "PP"
            )

    # ========================================================
    # 8. RESULT TABLES
    # ========================================================

    results = pd.DataFrame(results)

    annual = pd.DataFrame(annual_rows)

    controls = pd.DataFrame(controls)

    paths = pd.concat(
        matched_paths,
        ignore_index=True
    )

    assert len(results) == 10
    assert len(annual) == 110
    assert len(controls) == 5
    assert len(paths) == 27660

    results["Triple Winner"] = (
        results["Beat Dynamic Return"]
        & results["Beat Dynamic Sharpe"]
        & results["Smaller Drawdown"]
    )

    print("\n===== DYNAMIC EXPOSURE ATTRIBUTION =====")

    print(
        results[[
            "Strategy",
            "Position Limit",
            "Policy",
            "Benchmark",
            "Equity Exposure %",
            "Strategy CAGR %",
            "Static Benchmark CAGR %",
            "Dynamic Benchmark CAGR %",
            "Exposure Timing Difference PP",
            "Residual Advantage PP"
        ]]
        .round(4)
        .to_string(index=False)
    )

    print("\n===== RISK-ADJUSTED COMPARISON =====")

    print(
        results[[
            "Strategy",
            "Position Limit",
            "Policy",
            "Benchmark",
            "Strategy Sharpe RF",
            "Dynamic Sharpe RF",
            "Strategy Drawdown %",
            "Dynamic Drawdown %",
            "Tracking Error %",
            "Information Ratio",
            "Triple Winner"
        ]]
        .round(4)
        .to_string(index=False)
    )

    consistency = (
        annual.groupby([
            "Strategy",
            "Position Limit",
            "Policy",
            "Benchmark"
        ])
        .agg(
            Years=("Year", "size"),
            Winning_Years=("Winner", "sum"),
            Mean_Annual_Excess_PP=(
                "Excess Return PP", "mean"
            ),
            Worst_Annual_Excess_PP=(
                "Excess Return PP", "min"
            ),
            Best_Annual_Excess_PP=(
                "Excess Return PP", "max"
            )
        )
        .reset_index()
    )

    print("\n===== ANNUAL CONSISTENCY =====")

    print(
        consistency.round(4).to_string(index=False)
    )

    print("\n===== ANNUAL MEAN REVERSION MIN_80 =====")

    focus = annual[
        (annual["Strategy"] == "SINGLE_MEAN_REVERSION")
        & (annual["Position Limit"] == 6)
        & (annual["Policy"] == "MIN_80")
    ]

    print(
        focus.round(4).to_string(index=False)
    )

    # ========================================================
    # 9. PERSISTENT RESEARCH STORAGE
    # ========================================================

    integrity43J5()

    assert len(COMBINED_CURVES43K8G) == 595
    assert len(OPTIMIZED_CASH_RESULTS43K8J3) == 864

    root = Path(
        "./research_inputs"
        "/Complete_Research/stock_v4"
        "/research_experiments"
    )

    assert root.is_dir()

    stamp = datetime.now(
        timezone.utc
    ).strftime("%Y%m%d_%H%M%S_%f")

    output = (
        root
        / "43K8K2_dynamic_exposure_v1"
        / stamp
    )

    output.mkdir(
        parents=True,
        exist_ok=False
    )

    portfolio_paths = pd.concat(
        [
            curve.reset_index().assign(
                Strategy=key[0],
                Position_Limit=key[1],
                Policy=key[2]
            )
            for key, curve in curves.items()
        ],
        ignore_index=True
    )

    assert len(portfolio_paths) == 13830

    def sha(path):

        h = hashlib.sha256()

        with path.open("rb") as f:

            for block in iter(
                lambda: f.read(1024 * 1024),
                b""
            ):

                h.update(block)

        return h.hexdigest()

    manifest = {}

    for filename, frame in [
        ("dynamic_results.parquet", results),
        ("annual_results.parquet", annual),
        ("annual_consistency.parquet", consistency),
        ("portfolio_controls.parquet", controls),
        ("portfolio_paths.parquet", portfolio_paths),
        ("matched_portfolio_paths.parquet", paths)
    ]:

        path = output / filename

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

        manifest[filename] = sha(path)

        print(
            filename,
            "| Rows:", len(clean),
            "| EXACT READBACK PASS"
        )

    summary = {
        "status": "DYNAMIC_EXPOSURE_MATCHING_COMPLETE",
        "portfolios_reconstructed": len(curves),
        "original_target_fingerprints_verified": 5,
        "original_performance_controls_passed": 5,
        "dynamic_benchmark_comparisons": len(results),
        "annual_comparisons": len(annual),
        "portfolio_curve_rows_saved": len(portfolio_paths),
        "matched_curve_rows_saved": len(paths),
        "spy_return_winners": int(
            results.loc[
                results["Benchmark"] == "SPY",
                "Beat Dynamic Return"
            ].sum()
        ),
        "qqq_return_winners": int(
            results.loc[
                results["Benchmark"] == "QQQ",
                "Beat Dynamic Return"
            ].sum()
        ),
        "spy_triple_winners": int(
            results.loc[
                results["Benchmark"] == "SPY",
                "Triple Winner"
            ].sum()
        ),
        "qqq_triple_winners": int(
            results.loc[
                results["Benchmark"] == "QQQ",
                "Triple Winner"
            ].sum()
        ),
        "lagged_equity_exposure_verified": True,
        "first_session_prior_signal_target": True,
        "future_average_used_for_dynamic_weights": False,
        "matched_benchmark_costs_included": False,
        "exact_intraday_exposure_matching": False,
        "matched_benchmark_is_diagnostic": True,
        "residual_is_pure_stock_selection_alpha": False,
        "statistical_significance_established": False,
        "settlement_timing_hypothetical": True,
        "portfolio_selection_in_sample": True,
        "out_of_sample_validation": False,
        "original_research_integrity_passed": True,
        "original_engine_modified": False,
        "original_targets_modified": False,
        "raw_wrds_data_copied": False,
        "security_level_tables_saved": False,
        "automatic_checkpoint_advanced": False,
        "production_approved": False,
        "broker_execution": False,
        "output_directory": str(output),
        "elapsed_seconds": round(
            time.perf_counter() - started,
            2
        )
    }

    summary_path = output / "summary.json"

    summary_path.write_text(
        json.dumps(summary, indent=2)
    )

    manifest["summary.json"] = sha(summary_path)

    manifest_path = output / "sha256_manifest.json"

    manifest_path.write_text(
        json.dumps(manifest, indent=2)
    )

    for filename, digest in json.loads(
        manifest_path.read_text()
    ).items():

        assert sha(output / filename) == digest

    print("\n===== FINAL DYNAMIC MATCHING SUMMARY =====")

    print(json.dumps(summary, indent=2))

    print("\nPersistent results verified: PASS")
    print("Original research integrity: PASS")
    print("Broker orders submitted: 0")
    print("CELL 43K.8K.2: COMPLETE")

    return (
        results,
        annual,
        consistency,
        curves,
        paths,
        summary
    )


(
    DYNAMIC_MATCHED_RESULTS43K8K2,
    DYNAMIC_ANNUAL_RESULTS43K8K2,
    DYNAMIC_CONSISTENCY43K8K2,
    LEADING_PORTFOLIOS43K8K2,
    DYNAMIC_MATCHED_PATHS43K8K2,
    summary43K8K2
) = run_dynamic_matching43K8K2()