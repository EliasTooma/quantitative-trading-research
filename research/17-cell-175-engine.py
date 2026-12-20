# ============================================================
# CELL 43K.8J.2B
# STOCK V4 - REINVESTABLE CASH EXECUTION ENGINE
# RESEARCH ONLY - NO BROKER EXECUTION
# ============================================================

import ast
import inspect
import hashlib
import textwrap
import time
import json
import numpy as np
import pandas as pd

from pathlib import Path
from datetime import datetime, timezone


def run_reinvestment43K8J2B():

    started = time.perf_counter()

    print("STOCK V4 - REINVESTABLE CASH ENGINE")
    print("Broker execution: DISABLED")

    integrity43J5()

    assert summary43K8J1["status"] == (
        "CASH_OVERLAY_SENSITIVITY_COMPLETE"
    )

    assert len(COMBINED_CURVES43K8G) == 595
    assert len(COMBINED_ALLOCATION_RESULTS43K8I5) == 96

    print("Research prerequisites: PASS")
    print("Original research integrity: PASS")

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

    capital = 5000.0
    frequency = 21

    policies = [
        "CASH_ZERO",
        "TREASURY_50",
        "TREASURY_NET50",
        "TREASURY_100"
    ]

    factors = {}

    for name in policies:

        values = np.asarray(
            CASH_FACTORS43K8J1[name],
            dtype=np.float64
        ).copy()

        assert values.shape == (len(dates),)
        assert np.isfinite(values).all()
        assert (values >= 0).all()
        assert values[0] == 0

        factors[name] = values

    assert np.all(factors["CASH_ZERO"] == 0)

    np.testing.assert_allclose(
        factors["TREASURY_50"],
        factors["TREASURY_100"] * .5,
        atol=1e-14,
        rtol=0
    )

    print("\n===== CASH POLICY INVENTORY =====")

    for name, values in factors.items():

        print(
            name,
            "| Sessions:", len(values),
            "| Maximum daily factor:",
            round(float(values.max()), 10)
        )

    # ========================================================
    # 1. PRESERVE ORIGINAL ENGINE IDENTITIES
    # ========================================================

    original_strict = simulate43K8B
    original_halt = simulate43K8F

    original_strict_code = original_strict.__code__
    original_halt_code = original_halt.__code__

    strict_source = textwrap.dedent(
        inspect.getsource(original_strict)
    )

    strict_digest = hashlib.sha256(
        strict_source.encode()
    ).hexdigest()

    expected_digest = (
        "3af2c66f82534e3f7566d6ef7cb39bce"
        "6034fd8714c151b7630da4821d7d52b2"
    )

    assert strict_digest == expected_digest, (
        "Original strict engine source changed."
    )

    halt_source = textwrap.dedent(
        HALT_ENGINE_SOURCE43K8F
    )

    print("\n===== ORIGINAL ENGINE PROTECTION =====")

    print("Strict source SHA256: PASS")
    print("Halt source available: PASS")
    print("Original engine replacement: DISABLED")

    # ========================================================
    # 2. BUILD INDEPENDENT INTEREST-AWARE ENGINE COPIES
    # ========================================================

    def build_interest_engine(
        source,
        original_function,
        new_name
    ):

        tree = ast.parse(source)

        functions = [
            node for node in tree.body
            if isinstance(node, ast.FunctionDef)
            and node.name == original_function.__name__
        ]

        assert len(functions) == 1

        fn = functions[0]

        fn.name = new_name

        fn.args.kwonlyargs.append(
            ast.arg(arg="cash_factors")
        )

        fn.args.kw_defaults.append(None)

        loops = [
            node for node in fn.body
            if isinstance(node, ast.For)
            and isinstance(node.target, ast.Tuple)
            and [
                getattr(x, "id", None)
                for x in node.target.elts
            ] == ["i", "date"]
        ]

        assert len(loops) == 1

        loop = loops[0]

        # Capture prior closing spendable cash.
        # Settlement today is NOT included in prior cash.
        # Credit interest before today's trading decisions.

        interest_code = ast.parse(
            """
prior_spendable_cash = max(float(cash), 0.0)

interest_today = (
    prior_spendable_cash * float(cash_factors[i])
)

assert np.isfinite(interest_today)
assert interest_today >= 0.0

cash += interest_today
"""
        ).body

        # Update exactly the two accounting identities:
        # 1. Opening equity reconciliation
        # 2. Closing equity reconciliation
        #
        # Daily return denominator remains the true prior equity.

        class InterestAccounting(ast.NodeTransformer):

            def __init__(self):
                self.replacements = 0

            def visit_BinOp(self, node):

                if (
                    isinstance(node.op, ast.Add)
                    and isinstance(node.left, ast.Name)
                    and node.left.id == "previous_equity"
                    and isinstance(node.right, ast.Name)
                    and node.right.id == "overnight_pnl"
                ):

                    self.replacements += 1

                    replacement = ast.parse(
                        "previous_equity + "
                        "interest_today + overnight_pnl",
                        mode="eval"
                    ).body

                    return ast.copy_location(
                        replacement,
                        node
                    )

                return self.generic_visit(node)

        transformer = InterestAccounting()

        transformer.visit(loop)

        assert transformer.replacements == 2, (
            "Unexpected accounting structure",
            transformer.replacements
        )

        loop.body = interest_code + loop.body

        # Validate factor vector before processing any session.

        validation = ast.parse(
            """
cash_factors = np.asarray(
    cash_factors,
    dtype=np.float64
)

assert cash_factors.shape == (len(dates),)
assert np.isfinite(cash_factors).all()
assert (cash_factors >= 0).all()
assert cash_factors[0] == 0
"""
        ).body

        loop_index = fn.body.index(loop)

        fn.body[loop_index:loop_index] = validation

        # Extend the portfolio ledger.

        row_dicts = [
            node for node in ast.walk(loop)
            if isinstance(node, ast.Dict)
            and any(
                isinstance(k, ast.Constant)
                and k.value == "Equity"
                for k in node.keys
            )
        ]

        assert len(row_dicts) == 1

        row = row_dicts[0]

        extra_columns = {
            "Cash Interest": "interest_today",
            "Prior Spendable Cash": "prior_spendable_cash",
            "Cash Interest Factor": "cash_factors[i]"
        }

        for label, expression in extra_columns.items():

            row.keys.append(
                ast.Constant(value=label)
            )

            row.values.append(
                ast.parse(
                    expression,
                    mode="eval"
                ).body
            )

        module = ast.Module(
            body=[fn],
            type_ignores=[]
        )

        ast.fix_missing_locations(module)

        namespace = dict(
            original_function.__globals__
        )

        exec(
            compile(
                module,
                f"<{new_name}>",
                "exec",
                dont_inherit=True
            ),
            namespace
        )

        return (
            namespace[new_name],
            ast.unparse(module)
        )

    strict_cash_engine, strict_cash_source = (
        build_interest_engine(
            strict_source,
            original_strict,
            "simulate_cash_strict43K8J2B"
        )
    )

    halt_cash_engine, halt_cash_source = (
        build_interest_engine(
            halt_source,
            original_halt,
            "simulate_cash_halt43K8J2B"
        )
    )

    print("\n===== ENGINE CONSTRUCTION =====")
    print("Independent strict cash engine: PASS")
    print("Independent halt cash engine: PASS")
    print("Opening accounting adjustment: PASS")
    print("Closing accounting adjustment: PASS")
    print("Original return denominator: PRESERVED")
    print("Interest on receivables: DISABLED")

    # ========================================================
    # 3. EXECUTION WRAPPER
    # ========================================================

    expected_halt = (
        "2015-06-09 | Unresolved held position | [76614]"
    )

    def execute_cash(
        targets,
        cash_factors,
        rebalance_frequency=21,
        settlement_lag=21
    ):

        kwargs = {
            "frequency": rebalance_frequency,
            "initial_cash": capital,
            "fee_rate": FEE38,
            "slip_rate": SLIPPAGE38,
            "missing_terminal_policy": "STRICT",
            "distribution_settlement_lag": settlement_lag,
            "terminal_settlement_lag": settlement_lag,
            "schedule_offset": 0,
            "cash_factors": cash_factors
        }

        try:

            curve = strict_cash_engine(
                ENGINE_INPUTS43K8B,
                targets,
                **kwargs
            )

            return curve, "ORIGINAL_STRICT"

        except UnresolvedAccounting43K8B as exc:

            if str(exc).strip() != expected_halt:
                raise

            curve = halt_cash_engine(
                ENGINE_INPUTS43K8B,
                targets,
                **kwargs,
                halt_policy=HALT_POLICY43K8F
            )

            return curve, "VERIFIED_REGN_HALT"

    # ========================================================
    # 4. PURE CASH MATHEMATICAL CONTROL
    # ========================================================

    print("\n===== PURE CASH CONTROLS =====")

    zero_targets = np.zeros(
        (len(dates), len(assets)),
        dtype=np.float64
    )

    controls = []

    for policy in policies:

        curve, accounting = execute_cash(
            zero_targets,
            factors[policy]
        )

        expected = capital * np.cumprod(
            1.0 + factors[policy]
        )

        np.testing.assert_allclose(
            curve["Equity"].to_numpy(),
            expected,
            atol=1e-7,
            rtol=1e-11
        )

        np.testing.assert_allclose(
            curve["Cash"].to_numpy(),
            expected,
            atol=1e-7,
            rtol=1e-11
        )

        assert curve["Orders"].sum() == 0

        assert np.isclose(
            curve["Cash Interest"].sum(),
            expected[-1] - capital,
            atol=1e-7,
            rtol=0
        )

        controls.append({
            "Test": "PURE_CASH",
            "Policy": policy,
            "Expected Final Equity": expected[-1],
            "Actual Final Equity": curve["Equity"].iloc[-1],
            "Passed": True
        })

        print(
            policy,
            "| Expected:", round(expected[-1], 4),
            "| Actual:", round(curve["Equity"].iloc[-1], 4),
            "| PASS"
        )

    del zero_targets

    # ========================================================
    # 5. ORIGINAL PORTFOLIO REPLICATION
    # ========================================================

    print("\n===== ORIGINAL PORTFOLIO CONTROLS =====")

    control_cases = [
        ("SINGLE_MEAN_REVERSION", 21),
        ("SINGLE_RISK_SECTOR", 21),
        ("SINGLE_STRICT_TREND", 1),
        ("SINGLE_RISK_SECTOR", 1)
    ]

    for strategy, freq in control_cases:

        original = COMBINED_CURVES43K8G[
            (strategy, freq)
        ]

        frame = TARGETS43K7B[strategy]

        assert frame.index.equals(signal_dates)
        assert frame.columns.equals(assets)

        target = frame.to_numpy(
            dtype=float,
            copy=True
        )

        reconstructed, accounting = execute_cash(
            target,
            factors["CASH_ZERO"],
            rebalance_frequency=freq,
            settlement_lag=None
        )

        assert reconstructed.index.equals(
            original.index
        )

        pd.testing.assert_frame_equal(
            reconstructed.loc[:, original.columns],
            original,
            check_exact=False,
            check_dtype=False,
            atol=1e-8,
            rtol=1e-11
        )

        assert (
            reconstructed["Cash Interest"] == 0
        ).all()

        error = float(
            np.max(
                np.abs(
                    reconstructed["Equity"].to_numpy()
                    - original["Equity"].to_numpy()
                )
            )
        )

        controls.append({
            "Test": strategy + "_" + str(freq),
            "Policy": "CASH_ZERO",
            "Expected Final Equity":
                original["Equity"].iloc[-1],
            "Actual Final Equity":
                reconstructed["Equity"].iloc[-1],
            "Passed": True
        })

        print(
            strategy,
            "| Frequency:", freq,
            "| Accounting:", accounting,
            "| Maximum equity error:", error,
            "| PASS"
        )

    # ========================================================
    # 6. INTEREST-BEARING HISTORICAL PILOT
    # ========================================================

    print("\n===== HISTORICAL REINVESTMENT PILOT =====")

    strategies = [
        "SINGLE_MEAN_REVERSION",
        "SINGLE_RISK_SECTOR",
        "SINGLE_SECTOR_GROWTH",
        "SINGLE_STRICT_TREND"
    ]

    results = []
    curves = {}

    for strategy in strategies:

        target_frame = TARGETS43K7B[strategy]

        assert target_frame.index.equals(signal_dates)
        assert target_frame.columns.equals(assets)

        target = target_frame.to_numpy(
            dtype=float,
            copy=True
        )

        for policy in policies:

            curve, accounting = execute_cash(
                target,
                factors[policy],
                rebalance_frequency=frequency,
                settlement_lag=21
            )

            equity = curve["Equity"].to_numpy(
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

            interest = curve[
                "Cash Interest"
            ].to_numpy(dtype=float)

            prior_cash = np.r_[
                capital,
                cash[:-1]
            ]

            expected_interest = (
                np.maximum(prior_cash, 0.0)
                * factors[policy]
            )

            np.testing.assert_allclose(
                interest,
                expected_interest,
                atol=1e-9,
                rtol=1e-12
            )

            np.testing.assert_allclose(
                equity,
                cash + invested + receivables,
                atol=1e-7,
                rtol=1e-11
            )

            assert np.isfinite(equity).all()
            assert (equity > 0).all()
            assert cash.min() >= -1e-7

            assert (
                curve["Missing Terminal Scenarios Used"]
                .sum() == 0
            )

            assert (
                curve["Accounting Error"]
                .abs()
                .max() < 1e-6
            )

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

            annual = (
                (equity[-1] / capital)
                ** (252.0 / len(equity))
                - 1.0
            )

            volatility = (
                returns.std(ddof=1)
                * np.sqrt(252)
            )

            sharpe = (
                returns.mean()
                / returns.std(ddof=1)
                * np.sqrt(252)
            )

            wealth = np.r_[capital, equity]

            drawdown = (
                wealth
                / np.maximum.accumulate(wealth)
                - 1.0
            ).min()

            row = {
                "Strategy": strategy,
                "Cash Policy": policy,
                "Frequency": frequency,
                "Accounting": accounting,
                "Annual Return %": annual * 100,
                "Final Equity": equity[-1],
                "Total Return %":
                    (equity[-1] / capital - 1) * 100,
                "Sharpe Zero RF": sharpe,
                "Annual Volatility %": volatility * 100,
                "Maximum Drawdown %": drawdown * 100,
                "Interest Earned": interest.sum(),
                "Mean Cash %":
                    np.mean(cash / equity) * 100,
                "Mean Exposure %":
                    np.mean(invested / equity) * 100,
                "Mean Receivables %":
                    np.mean(receivables / equity) * 100,
                "Orders": int(curve["Orders"].sum()),
                "Costs": (
                    curve["Fees"].sum()
                    + curve["Slippage"].sum()
                ),
                "Maximum Accounting Error":
                    curve["Accounting Error"].abs().max()
            }

            results.append(row)

            curves[(strategy, policy)] = curve

            print(
                f"[{len(results)}/16]",
                strategy,
                "|", policy,
                "| CAGR:", round(annual * 100, 4),
                "| Sharpe:", round(sharpe, 4),
                "| Interest:", round(interest.sum(), 2)
            )

    results = pd.DataFrame(results)

    controls = pd.DataFrame(controls)

    assert len(results) == 16
    assert len(controls) == 8
    assert controls["Passed"].all()

    # ========================================================
    # 7. PAIRED REINVESTMENT COMPARISON
    # ========================================================

    baseline = (
        results[
            results["Cash Policy"] == "CASH_ZERO"
        ]
        .set_index("Strategy")
    )

    results["CAGR Improvement PP"] = (
        results["Annual Return %"]
        - results["Strategy"].map(
            baseline["Annual Return %"]
        )
    )

    results["Final Equity Improvement"] = (
        results["Final Equity"]
        - results["Strategy"].map(
            baseline["Final Equity"]
        )
    )

    results["Sharpe Improvement"] = (
        results["Sharpe Zero RF"]
        - results["Strategy"].map(
            baseline["Sharpe Zero RF"]
        )
    )

    results["Drawdown Change PP"] = (
        results["Maximum Drawdown %"]
        - results["Strategy"].map(
            baseline["Maximum Drawdown %"]
        )
    )

    print("\n===== REINVESTMENT RESULTS =====")

    display_columns = [
        "Strategy",
        "Cash Policy",
        "Annual Return %",
        "CAGR Improvement PP",
        "Sharpe Zero RF",
        "Maximum Drawdown %",
        "Final Equity",
        "Interest Earned",
        "Final Equity Improvement",
        "Mean Cash %",
        "Costs"
    ]

    print(
        results[display_columns]
        .round(4)
        .to_string(index=False)
    )

    aggregate = (
        results.groupby("Cash Policy")
        .agg(
            Portfolios=("Strategy", "size"),
            Mean_CAGR=("Annual Return %", "mean"),
            Mean_Improvement_PP=(
                "CAGR Improvement PP", "mean"
            ),
            Mean_Sharpe=("Sharpe Zero RF", "mean"),
            Mean_Drawdown=("Maximum Drawdown %", "mean"),
            Mean_Interest=("Interest Earned", "mean"),
            Mean_Final_Equity=("Final Equity", "mean"),
            Mean_Cash=("Mean Cash %", "mean")
        )
        .reset_index()
    )

    print("\n===== AGGREGATE CASH COMPARISON =====")

    print(
        aggregate.round(4).to_string(index=False)
    )

    # ========================================================
    # 8. ORIGINAL RESEARCH PROTECTION
    # ========================================================

    assert simulate43K8B is original_strict
    assert simulate43K8F is original_halt

    assert simulate43K8B.__code__ is original_strict_code
    assert simulate43K8F.__code__ is original_halt_code

    assert len(COMBINED_CURVES43K8G) == 595
    assert len(COMBINED_ALLOCATION_RESULTS43K8I5) == 96

    integrity43J5()

    print("\nOriginal strict engine: UNCHANGED")
    print("Original halt engine: UNCHANGED")
    print("Original research integrity: PASS")

    # ========================================================
    # 9. PERSISTENT RESEARCH RESULTS
    # ========================================================

    root = Path(
        "./research_inputs"
        "/Complete_Research/stock_v4"
        "/research_experiments"
    )

    assert root.is_dir(), (
        "Research Drive directory unavailable"
    )

    timestamp = datetime.now(
        timezone.utc
    ).strftime("%Y%m%d_%H%M%S_%f")

    output = (
        root
        / "43K8J2B_reinvestment_engine_v1"
        / timestamp
    )

    output.mkdir(
        parents=True,
        exist_ok=False
    )

    def digest(path):

        h = hashlib.sha256()

        with path.open("rb") as f:

            for block in iter(
                lambda: f.read(1024 * 1024),
                b""
            ):
                h.update(block)

        return h.hexdigest()

    manifest = {}

    def save_frame(filename, frame):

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

        manifest[filename] = digest(path)

        print(
            filename,
            "| Rows:", len(clean),
            "| EXACT READBACK PASS"
        )

    print("\n===== SAVING RESEARCH RESULTS =====")

    save_frame(
        "reinvestment_results.parquet",
        results
    )

    save_frame(
        "reinvestment_aggregate.parquet",
        aggregate
    )

    save_frame(
        "reinvestment_controls.parquet",
        controls
    )

    portfolio_paths = pd.concat(
        [
            curve.reset_index().assign(
                Strategy=strategy,
                Cash_Policy=policy
            )
            for (strategy, policy), curve
            in curves.items()
        ],
        ignore_index=True
    )

    assert len(portfolio_paths) == 16 * 2766

    save_frame(
        "reinvestment_portfolio_paths.parquet",
        portfolio_paths
    )

    for filename, source in [
        ("strict_cash_engine.py", strict_cash_source),
        ("halt_cash_engine.py", halt_cash_source)
    ]:

        ast.parse(source)

        path = output / filename

        path.write_text(
            source,
            encoding="utf-8"
        )

        assert path.read_text(
            encoding="utf-8"
        ) == source

        manifest[filename] = digest(path)

        print(filename, "| SOURCE READBACK PASS")

    treasury = results[
        results["Cash Policy"] == "TREASURY_100"
    ]

    summary = {
        "status": "REINVESTMENT_ENGINE_PILOT_PASS",
        "historical_sessions": len(dates),
        "historical_securities": len(assets),
        "pilot_strategies": len(strategies),
        "cash_policies": len(policies),
        "pilot_portfolios": len(results),
        "pure_cash_controls_passed": len(policies),
        "original_portfolio_controls_passed":
            len(control_cases),
        "portfolio_paths_saved": len(curves),
        "portfolio_rows_saved": len(portfolio_paths),
        "rebalance_frequency": frequency,
        "initial_capital": capital,
        "distribution_settlement_sessions": 21,
        "terminal_settlement_sessions": 21,
        "settlement_timing_hypothetical": True,
        "interest_compounded": True,
        "interest_available_for_trading": True,
        "interest_on_receivables": False,
        "interest_credit_before_open_assumed": True,
        "actual_broker_interest_verified": False,
        "treasury_rate_publication_vintage_verified": False,
        "highest_treasury_cagr_pct": float(
            treasury["Annual Return %"].max()
        ),
        "mean_treasury_improvement_pp": float(
            treasury["CAGR Improvement PP"].mean()
        ),
        "mean_treasury_interest": float(
            treasury["Interest Earned"].mean()
        ),
        "maximum_accounting_error": float(
            results["Maximum Accounting Error"].max()
        ),
        "original_engine_modified": False,
        "original_targets_modified": False,
        "original_research_integrity_passed": True,
        "original_595_portfolios_preserved": True,
        "optimized_96_grid_rerun": False,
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
        json.dumps(
            summary,
            indent=2,
            allow_nan=False
        )
    )

    manifest["summary.json"] = digest(summary_path)

    manifest_path = output / "sha256_manifest.json"

    manifest_path.write_text(
        json.dumps(manifest, indent=2)
    )

    saved_manifest = json.loads(
        manifest_path.read_text()
    )

    for filename, expected in saved_manifest.items():

        assert digest(output / filename) == expected

    print("\nPersistent result checksums: PASS")

    print("\n===== FINAL REINVESTMENT SUMMARY =====")

    print(json.dumps(summary, indent=2))

    print("\nOriginal research integrity: PASS")
    print("Original 595 portfolios: PRESERVED")
    print("Original 96 allocation results: PRESERVED")
    print("Broker orders submitted: 0")
    print("CELL 43K.8J.2B: COMPLETE")

    return (
        strict_cash_engine,
        halt_cash_engine,
        execute_cash,
        results,
        aggregate,
        curves,
        controls,
        summary
    )


(
    CASH_STRICT_ENGINE43K8J2B,
    CASH_HALT_ENGINE43K8J2B,
    EXECUTE_CASH43K8J2B,
    REINVESTMENT_RESULTS43K8J2B,
    REINVESTMENT_AGGREGATE43K8J2B,
    REINVESTMENT_CURVES43K8J2B,
    REINVESTMENT_CONTROLS43K8J2B,
    summary43K8J2B
) = run_reinvestment43K8J2B()