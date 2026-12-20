# ============================================================
# CELL 43K.8K.1
# STOCK V4 - EXPOSURE-MATCHED BENCHMARK RESEARCH
# ============================================================

import numpy as np
import pandas as pd
import hashlib
import json
import time

from pathlib import Path
from datetime import datetime, timezone


def run_matched_benchmarks43K8K1():

    started = time.perf_counter()

    print("STOCK V4 - EXPOSURE-MATCHED BENCHMARKS")
    print("Broker execution: DISABLED")

    integrity43J5()

    assert summary43K8J3["status"] == (
        "OPTIMIZED_REINVESTMENT_GRID_COMPLETE"
    )

    assert len(OPTIMIZED_CASH_RESULTS43K8J3) == 864
    assert len(OPTIMIZED_CASH_UNIQUE43K8J3) == 828
    assert len(COMBINED_CURVES43K8G) == 595

    print("Previous research: PASS")
    print("Original research integrity: PASS")

    capital = 5000.0

    dates = pd.DatetimeIndex(
        ENGINE_INPUTS43K8B["dates"]
    )

    assert len(dates) == 2766
    assert dates.is_unique
    assert dates.is_monotonic_increasing

    expected = {
        "SPY": summary43K8J3["spy_cagr_pct"],
        "QQQ": summary43K8J3["qqq_cagr_pct"]
    }

    rf = np.asarray(
        CASH_FACTORS43K8J1["TREASURY_100"],
        dtype=float
    ).copy()

    assert rf.shape == (len(dates),)
    assert np.isfinite(rf).all()

    source_results = (
        OPTIMIZED_CASH_UNIQUE43K8J3
        .copy(deep=True)
    )

    selected_policies = [
        "CASH_ZERO",
        "TREASURY_50",
        "TREASURY_75",
        "TREASURY_NET50",
        "TREASURY_NET25",
        "TREASURY_100"
    ]

    research = source_results[
        source_results["Cash Policy"].isin(
            selected_policies
        )
    ].copy()

    assert len(research) == 552

    print("\n===== RESEARCH SPECIFICATION =====")
    print("Execution sessions:", len(dates))
    print("Distinct allocations:", 92)
    print("Cash scenarios:", len(selected_policies))
    print("Portfolios reviewed:", len(research))
    print("Fixed-rate scenarios excluded: YES")
    print("Benchmark comparisons planned:", len(research) * 2)

    # ========================================================
    # 1. BENCHMARK RETURN RECONSTRUCTION
    # ========================================================

    def cagr(r):

        r = np.asarray(r, dtype=float)

        assert len(r) == len(dates)
        assert np.isfinite(r).all()
        assert (r > -1).all()

        return float(
            (
                np.exp(
                    np.log1p(r).sum()
                    * 252 / len(r)
                ) - 1
            ) * 100
        )

    candidates = {
        "SPY": [],
        "QQQ": []
    }

    ns = globals()

    def register_candidate(symbol, source, values):

        try:

            r = np.asarray(
                values,
                dtype=float
            ).reshape(-1)

            if len(r) != len(dates):
                return

            if not np.isfinite(r).all():
                return

            if (r <= -1).any():
                return

            annual = cagr(r)

            candidates[symbol].append({
                "Source": source,
                "CAGR": annual,
                "Difference PP": abs(
                    annual - expected[symbol]
                ),
                "Returns": r.copy()
            })

        except (ValueError, TypeError):

            return

    print("\n===== BENCHMARK SOURCE DISCOVERY =====")

    # Search available historical benchmark price matrices.

    matrix_names = [
        "BC38",
        "BC_CRSP43J9",
        "BC_CRSP43J7",
        "BENCHMARK43K7",
        "control_benchmark43K7"
    ]

    for name in matrix_names:

        frame = ns.get(name)

        if not isinstance(frame, pd.DataFrame):
            continue

        print(name, "| Shape:", frame.shape)

        if not isinstance(frame.index, pd.DatetimeIndex):
            continue

        if not frame.index.is_unique:
            continue

        frame = frame.sort_index()

        for symbol in ["SPY", "QQQ"]:

            if symbol not in frame.columns:
                continue

            prices = pd.to_numeric(
                frame[symbol],
                errors="coerce"
            )

            returns = prices.pct_change(
                fill_method=None
            ).reindex(dates)

            register_candidate(
                symbol,
                name + " | close-to-close",
                returns
            )

    # Search existing dated benchmark return objects.

    for symbol in ["SPY", "QQQ"]:

        for name in [
            symbol + "43K8H1",
            symbol + "43K8G"
        ]:

            obj = ns.get(name)

            if isinstance(obj, pd.Series):

                if isinstance(
                    obj.index,
                    pd.DatetimeIndex
                ):

                    if obj.index.is_unique:

                        register_candidate(
                            symbol,
                            name + " | direct returns",
                            obj.reindex(dates)
                        )

                        register_candidate(
                            symbol,
                            name + " | price returns",
                            obj.sort_index()
                            .pct_change(fill_method=None)
                            .reindex(dates)
                        )

            elif isinstance(obj, pd.DataFrame):

                if not isinstance(
                    obj.index,
                    pd.DatetimeIndex
                ):
                    continue

                if not obj.index.is_unique:
                    continue

                for col in [
                    "Daily Return",
                    "Return",
                    "dlyret",
                    "DlyRet"
                ]:

                    if col in obj.columns:

                        register_candidate(
                            symbol,
                            name + " | " + col,
                            obj[col].reindex(dates)
                        )

    # Recover original CRSP total returns by PERMNO.

    daily = ns.get("DAILY43J2")

    if isinstance(daily, pd.DataFrame):

        print("DAILY43J2 | Shape:", daily.shape)
        print("Daily columns:", daily.columns.tolist())
        print("Daily index names:", daily.index.names)

        work = daily.copy(deep=False)

        if any(
            name is not None
            for name in work.index.names
        ):

            if not any(
                name in work.columns
                for name in work.index.names
                if name is not None
            ):

                work = work.reset_index()

        lookup = {
            str(c).lower().replace("_", ""): c
            for c in work.columns
        }

        perm_col = lookup.get("permno")

        date_col = next(
            (
                lookup[x]
                for x in [
                    "dlycaldt",
                    "date",
                    "tradingdate"
                ]
                if x in lookup
            ),
            None
        )

        ret_col = next(
            (
                lookup[x]
                for x in [
                    "dlyret",
                    "ret",
                    "totalreturn"
                ]
                if x in lookup
            ),
            None
        )

        if all(
            x is not None
            for x in [
                perm_col,
                date_col,
                ret_col
            ]
        ):

            identifiers = pd.to_numeric(
                work[perm_col],
                errors="coerce"
            )

            for symbol, permno in {
                "SPY": 84398,
                "QQQ": 86755
            }.items():

                temp = work.loc[
                    identifiers == permno,
                    [date_col, ret_col]
                ].copy()

                temp[date_col] = pd.to_datetime(
                    temp[date_col],
                    errors="coerce"
                )

                temp[ret_col] = pd.to_numeric(
                    temp[ret_col],
                    errors="coerce"
                )

                temp = temp.dropna(
                    subset=[date_col]
                )

                if temp[date_col].duplicated().any():

                    conflicts = (
                        temp.groupby(date_col)[ret_col]
                        .nunique(dropna=False)
                    )

                    assert conflicts.max() <= 1

                    temp = temp.drop_duplicates(
                        subset=[date_col]
                    )

                series = (
                    temp.set_index(date_col)[ret_col]
                    .sort_index()
                    .reindex(dates)
                )

                print(
                    symbol,
                    "| CRSP observations:",
                    int(series.notna().sum()),
                    "| Missing:", int(series.isna().sum())
                )

                register_candidate(
                    symbol,
                    "DAILY43J2 | CRSP total return",
                    series
                )

    # ========================================================
    # 2. RECONCILE AGAINST ORIGINAL BENCHMARK METRICS
    # ========================================================

    benchmark_returns = {}

    benchmark_sources = {}

    print("\n===== BENCHMARK RECONCILIATION =====")

    for symbol in ["SPY", "QQQ"]:

        options = candidates[symbol]

        print("\n", symbol)
        print("Expected CAGR:", expected[symbol])

        for item in options:

            print(
                item["Source"],
                "| CAGR:", round(item["CAGR"], 8),
                "| Difference PP:",
                round(item["Difference PP"], 10)
            )

        matches = [
            x for x in options
            if x["Difference PP"] < 1e-6
        ]

        if not matches:

            print(
                "\nNo verified benchmark return series:",
                symbol
            )

            continue

        # Prefer original CRSP total returns where reconciled.

        matches.sort(
            key=lambda x: (
                "CRSP total return" not in x["Source"],
                x["Difference PP"]
            )
        )

        chosen = matches[0]

        benchmark_returns[symbol] = chosen["Returns"]
        benchmark_sources[symbol] = chosen["Source"]

        print("Selected:", chosen["Source"])
        print("CAGR reconciliation: PASS")

    if len(benchmark_returns) != 2:

        print("\n===== BENCHMARK DIAGNOSTIC =====")

        for name, obj in list(ns.items()):

            if not any(
                word in name.upper()
                for word in [
                    "SPY",
                    "QQQ",
                    "BENCHMARK",
                    "BENCH_"
                ]
            ):
                continue

            if isinstance(
                obj,
                (pd.Series, pd.DataFrame, np.ndarray)
            ):

                print(
                    name,
                    "|",
                    type(obj).__name__,
                    "|",
                    obj.shape
                )

                if isinstance(obj, pd.DataFrame):

                    print(
                        "Columns:",
                        obj.columns.tolist()[:20]
                    )

            elif isinstance(obj, dict):

                print(
                    name,
                    "| Dictionary keys:",
                    list(obj.keys())[:15]
                )

        print("\nResearch progress unchanged.")
        print("Original portfolios preserved.")
        print("No benchmark substitutions made.")

        return None, None, {
            "status": "BENCHMARK_RECONCILIATION_REQUIRED",
            "broker_execution": False
        }

    # ========================================================
    # 3. BENCHMARK METRICS
    # ========================================================

    def metrics(r):

        r = np.asarray(r, dtype=float)

        assert np.isfinite(r).all()
        assert (r > -1).all()

        wealth = capital * np.cumprod(1 + r)

        full_wealth = np.r_[capital, wealth]

        drawdown = (
            full_wealth
            / np.maximum.accumulate(full_wealth)
            - 1
        )

        excess = r - rf

        return {
            "CAGR": cagr(r),
            "Final Equity": float(wealth[-1]),
            "Volatility": float(
                r.std(ddof=1) * np.sqrt(252) * 100
            ),
            "Sharpe Zero": float(
                r.mean() / r.std(ddof=1)
                * np.sqrt(252)
            ),
            "Sharpe RF": float(
                excess.mean() / excess.std(ddof=1)
                * np.sqrt(252)
            ),
            "Drawdown": float(drawdown.min() * 100)
        }

    print("\n===== FULL BENCHMARK CONTROLS =====")

    benchmark_controls = {
        "SPY": {
            "Sharpe": .7971,
            "Drawdown": -33.6999,
            "Final": 19911.8837
        },
        "QQQ": {
            "Sharpe": .8824,
            "Drawdown": -35.1225,
            "Final": 32199.0915
        }
    }

    for symbol, r in benchmark_returns.items():

        m = metrics(r)

        control = benchmark_controls[symbol]

        print(symbol, m)

        assert abs(
            m["CAGR"] - expected[symbol]
        ) < 1e-6

        assert abs(
            m["Sharpe Zero"] - control["Sharpe"]
        ) < .0002

        assert abs(
            m["Drawdown"] - control["Drawdown"]
        ) < .001

        assert abs(
            m["Final Equity"] - control["Final"]
        ) < .02

        print(symbol, "| Historical controls: PASS")

    # ========================================================
    # 4. CONSTANT EXPOSURE-MATCHED BENCHMARKS
    # ========================================================

    print("\n===== EXPOSURE MATCHING =====")

    rows = []

    for _, portfolio in research.iterrows():

        equity_weight = float(
            portfolio["Mean Exposure %"] / 100
        )

        cash_weight = float(
            portfolio["Mean Cash %"] / 100
        )

        receivable_weight = float(
            portfolio["Mean Receivables %"] / 100
        )

        assert equity_weight >= -1e-8
        assert cash_weight >= -1e-8
        assert receivable_weight >= -1e-8

        np.testing.assert_allclose(
            equity_weight
            + cash_weight
            + receivable_weight,
            1.0,
            atol=1e-7,
            rtol=0
        )

        cash_policy = portfolio["Cash Policy"]

        cash_returns = np.asarray(
            CASH_FACTORS43K8J1[cash_policy],
            dtype=float
        )

        for symbol in ["SPY", "QQQ"]:

            # Constant historical-average weights.
            # Daily frictionless benchmark rebalancing.
            # Receivable sleeve earns zero interest.

            matched_returns = (
                equity_weight * benchmark_returns[symbol]
                + cash_weight * cash_returns
            )

            matched = metrics(matched_returns)

            strategy_cagr = float(
                portfolio["Annual Return %"]
            )

            strategy_dd = float(
                portfolio["Maximum Drawdown %"]
            )

            strategy_sharpe = float(
                portfolio["Sharpe Treasury RF"]
            )

            strategy_vol = float(
                portfolio["Volatility %"]
            )

            rows.append({
                "Strategy": portfolio["Strategy"],
                "Position Limit": int(
                    portfolio["Position Limit"]
                ),
                "Policy": portfolio["Policy"],
                "Cash Policy": cash_policy,
                "Benchmark": symbol,
                "Equity Weight %": equity_weight * 100,
                "Cash Weight %": cash_weight * 100,
                "Receivable Weight %":
                    receivable_weight * 100,
                "Strategy CAGR %": strategy_cagr,
                "Matched CAGR %": matched["CAGR"],
                "Excess CAGR PP":
                    strategy_cagr - matched["CAGR"],
                "Strategy Sharpe RF": strategy_sharpe,
                "Matched Sharpe RF": matched["Sharpe RF"],
                "Sharpe Difference":
                    strategy_sharpe - matched["Sharpe RF"],
                "Strategy Drawdown %": strategy_dd,
                "Matched Drawdown %": matched["Drawdown"],
                "Drawdown Improvement PP":
                    strategy_dd - matched["Drawdown"],
                "Strategy Volatility %": strategy_vol,
                "Matched Volatility %":
                    matched["Volatility"],
                "Strategy Final Equity": float(
                    portfolio["Final Equity"]
                ),
                "Matched Final Equity":
                    matched["Final Equity"],
                "Beat Matched Return":
                    strategy_cagr > matched["CAGR"],
                "Beat Matched Sharpe":
                    strategy_sharpe > matched["Sharpe RF"],
                "Smaller Drawdown":
                    strategy_dd > matched["Drawdown"]
            })

    results = pd.DataFrame(rows)

    assert len(results) == 1104

    results["Triple Winner"] = (
        results["Beat Matched Return"]
        & results["Beat Matched Sharpe"]
        & results["Smaller Drawdown"]
    )

    # ========================================================
    # 5. AGGREGATE RESULTS
    # ========================================================

    aggregate = (
        results.groupby(
            ["Benchmark", "Cash Policy"]
        )
        .agg(
            Portfolios=("Strategy", "size"),
            Mean_Strategy_CAGR=("Strategy CAGR %", "mean"),
            Mean_Matched_CAGR=("Matched CAGR %", "mean"),
            Mean_Excess_PP=("Excess CAGR PP", "mean"),
            Median_Excess_PP=("Excess CAGR PP", "median"),
            Best_Excess_PP=("Excess CAGR PP", "max"),
            Return_Winners=("Beat Matched Return", "sum"),
            Sharpe_Winners=("Beat Matched Sharpe", "sum"),
            Drawdown_Winners=("Smaller Drawdown", "sum"),
            Triple_Winners=("Triple Winner", "sum")
        )
        .reset_index()
    )

    print("\n===== MATCHED BENCHMARK RESULTS =====")

    print(
        aggregate.round(4).to_string(index=False)
    )

    full = results[
        results["Cash Policy"] == "TREASURY_100"
    ].copy()

    cols = [
        "Strategy",
        "Position Limit",
        "Policy",
        "Equity Weight %",
        "Strategy CAGR %",
        "Matched CAGR %",
        "Excess CAGR PP",
        "Strategy Sharpe RF",
        "Matched Sharpe RF",
        "Strategy Drawdown %",
        "Matched Drawdown %",
        "Triple Winner"
    ]

    for symbol in ["SPY", "QQQ"]:

        subset = full[
            full["Benchmark"] == symbol
        ]

        print(
            f"\n===== TOP 15 VS MATCHED {symbol} ====="
        )

        print(
            subset.nlargest(
                15,
                "Excess CAGR PP"
            )[cols]
            .round(4)
            .to_string(index=False)
        )

    print("\n===== LEADING STRATEGIES =====")

    leaders = full[
        (
            (full["Strategy"] == "SINGLE_RISK_SECTOR")
            & (full["Position Limit"] == 6)
            & (full["Policy"] == "MIN_90")
        )
        |
        (
            (full["Strategy"] == "SINGLE_MEAN_REVERSION")
            & (full["Position Limit"] == 15)
            & (full["Policy"] == "MIN_100")
        )
        |
        (
            (full["Strategy"] == "SINGLE_MEAN_REVERSION")
            & (full["Position Limit"] == 6)
            & full["Policy"].isin([
                "MIN_70",
                "MIN_80",
                "MIN_90"
            ])
        )
    ]

    print(
        leaders[
            ["Benchmark"] + cols
        ].round(4).to_string(index=False)
    )

    # ========================================================
    # 6. PERSISTENT RESULT STORAGE
    # ========================================================

    integrity43J5()

    pd.testing.assert_frame_equal(
        source_results,
        OPTIMIZED_CASH_UNIQUE43K8J3,
        check_exact=True
    )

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
        / "43K8K1_exposure_matched_v1"
        / stamp
    )

    output.mkdir(
        parents=True,
        exist_ok=False
    )

    def sha(path):

        return hashlib.sha256(
            path.read_bytes()
        ).hexdigest()

    manifest = {}

    for filename, frame in [
        ("matched_results.parquet", results),
        ("matched_aggregate.parquet", aggregate),
        ("leading_strategies.parquet", leaders)
    ]:

        path = output / filename

        clean = frame.reset_index(drop=True)

        clean.to_parquet(path, index=False)

        pd.testing.assert_frame_equal(
            clean,
            pd.read_parquet(path),
            check_exact=True
        )

        manifest[filename] = sha(path)

        print(
            filename,
            "| Rows:", len(clean),
            "| EXACT READBACK PASS"
        )

    summary = {
        "status": "AVERAGE_EXPOSURE_MATCHING_COMPLETE",
        "historical_sessions": len(dates),
        "distinct_allocations": 92,
        "cash_policies": len(selected_policies),
        "portfolios_reviewed": len(research),
        "benchmark_comparisons": len(results),
        "benchmark_sources": benchmark_sources,
        "full_treasury_spy_return_winners": int(
            full.loc[
                full["Benchmark"] == "SPY",
                "Beat Matched Return"
            ].sum()
        ),
        "full_treasury_qqq_return_winners": int(
            full.loc[
                full["Benchmark"] == "QQQ",
                "Beat Matched Return"
            ].sum()
        ),
        "full_treasury_spy_triple_winners": int(
            full.loc[
                full["Benchmark"] == "SPY",
                "Triple Winner"
            ].sum()
        ),
        "full_treasury_qqq_triple_winners": int(
            full.loc[
                full["Benchmark"] == "QQQ",
                "Triple Winner"
            ].sum()
        ),
        "benchmark_weighting":
            "CONSTANT_REALIZED_AVERAGE_EXPOSURE",
        "benchmark_rebalancing":
            "DAILY_FRICTIONLESS",
        "retrospective_diagnostic": True,
        "future_average_exposure_used_for_diagnostic": True,
        "tradable_matched_benchmark": False,
        "time_varying_exposure_matched": False,
        "risk_adjusted_alpha_established": False,
        "original_research_integrity_passed": True,
        "original_portfolios_modified": False,
        "new_strategy_backtests": 0,
        "raw_wrds_data_copied": False,
        "security_level_tables_saved": False,
        "automatic_checkpoint_advanced": False,
        "out_of_sample_validation": False,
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

    print("\n===== FINAL MATCHED BENCHMARK SUMMARY =====")

    print(json.dumps(summary, indent=2))

    print("\nPersistent results verified: PASS")
    print("Original research integrity: PASS")
    print("Broker orders submitted: 0")
    print("CELL 43K.8K.1: COMPLETE")

    return results, aggregate, summary


(
    MATCHED_RESULTS43K8K1,
    MATCHED_AGGREGATE43K8K1,
    summary43K8K1
) = run_matched_benchmarks43K8K1()