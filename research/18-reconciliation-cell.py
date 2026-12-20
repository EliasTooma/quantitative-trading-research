# ============================================================
# CELL 43K.8K.1B
# STOCK V4 - ORIGINAL BENCHMARK RECONCILIATION
# AND EXPOSURE-MATCHED PERFORMANCE ANALYSIS
# ============================================================

import ast
import inspect
import textwrap
import hashlib
import numpy as np
import pandas as pd
import json


def repair_matched_benchmarks43K8K1B():

    print("STOCK V4 - BENCHMARK RECONCILIATION")
    print("Broker execution: DISABLED")

    integrity43J5()

    assert len(COMBINED_CURVES43K8G) == 595
    assert len(OPTIMIZED_CASH_RESULTS43K8J3) == 864
    assert len(OPTIMIZED_CASH_UNIQUE43K8J3) == 828

    assert callable(run_matched_benchmarks43K8K1)

    assert isinstance(
        BENCHMARK_CURVES43K8G,
        dict
    )

    assert {"SPY", "QQQ"}.issubset(
        BENCHMARK_CURVES43K8G
    )

    print("Original research integrity: PASS")
    print("Original benchmark curves: AVAILABLE")

    dates = pd.DatetimeIndex(
        ENGINE_INPUTS43K8B["dates"]
    )

    capital = 5000.0

    expected = {
        "SPY": float(summary43K8J3["spy_cagr_pct"]),
        "QQQ": float(summary43K8J3["qqq_cagr_pct"])
    }

    assert len(dates) == 2766
    assert dates.is_unique
    assert dates.is_monotonic_increasing

    # ========================================================
    # 1. ORIGINAL BENCHMARK SPECIFICATION
    # ========================================================

    original_metrics = (
        BENCHMARK_METRICS43K8G
        .copy(deep=True)
    )

    full_metrics = original_metrics[
        original_metrics["Period"] == "FULL_2015_2025"
    ].copy()

    assert len(full_metrics) == 2

    print("\n===== ORIGINAL BENCHMARK METRICS =====")

    print(
        full_metrics.to_string(index=False)
    )

    print("\n===== ORIGINAL CURVE STRUCTURE =====")

    for symbol in ["SPY", "QQQ"]:

        obj = BENCHMARK_CURVES43K8G[symbol]

        print("\nBenchmark:", symbol)
        print("Object:", type(obj).__name__)
        print("Shape:", getattr(obj, "shape", None))

        if isinstance(obj, pd.DataFrame):

            print("Columns:", obj.columns.tolist())
            print(obj.head(3).to_string())

        elif isinstance(obj, pd.Series):

            print(obj.head(3).to_string())

        elif isinstance(obj, dict):

            print("Keys:", list(obj.keys())[:30])

        elif isinstance(obj, np.ndarray):

            print("First observations:", obj[:3])

    # ========================================================
    # 2. INDEPENDENT PERFORMANCE CALCULATION
    # ========================================================

    def calculate(r):

        r = np.asarray(r, dtype=float).reshape(-1)

        assert len(r) == len(dates)
        assert np.isfinite(r).all()
        assert (r > -1).all()

        equity = capital * np.cumprod(1.0 + r)

        wealth = np.r_[capital, equity]

        drawdown = (
            wealth / np.maximum.accumulate(wealth)
            - 1.0
        )

        return {
            "CAGR": float(
                (
                    (equity[-1] / capital)
                    ** (252 / len(r))
                    - 1
                ) * 100
            ),
            "Sharpe": float(
                r.mean()
                / r.std(ddof=1)
                * np.sqrt(252)
            ),
            "Drawdown": float(
                drawdown.min() * 100
            ),
            "Final Equity": float(equity[-1])
        }

    candidates = {
        "SPY": [],
        "QQQ": []
    }

    def add_candidate(symbol, name, values):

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

            if np.max(np.abs(r)) > 2:
                return

            if r.std(ddof=1) <= 0:
                return

            result = calculate(r)

            ref = full_metrics.loc[
                full_metrics["Benchmark"] == symbol
            ].iloc[0]

            errors = {
                "CAGR Error": abs(
                    result["CAGR"]
                    - expected[symbol]
                ),
                "Sharpe Error": abs(
                    result["Sharpe"]
                    - float(ref["Sharpe (Zero RF)"])
                ),
                "Drawdown Error": abs(
                    result["Drawdown"]
                    - float(ref["Maximum Drawdown %"])
                ),
                "Equity Error": abs(
                    result["Final Equity"]
                    - float(ref["Final Equity"])
                )
            }

            passed = (
                errors["CAGR Error"] < 1e-6
                and errors["Sharpe Error"] < 1e-6
                and errors["Drawdown Error"] < 1e-5
                and errors["Equity Error"] < .001
            )

            candidates[symbol].append({
                "Source": name,
                "Returns": r.copy(),
                "Passed": bool(passed),
                **result,
                **errors
            })

        except (ValueError, TypeError, AssertionError):

            return

    # ========================================================
    # 3. EXTRACT ORIGINAL BENCHMARK PATHS
    # ========================================================

    def inspect_values(
        symbol,
        label,
        values
    ):

        if isinstance(values, pd.Series):

            if isinstance(
                values.index,
                pd.DatetimeIndex
            ):

                if not values.index.is_unique:
                    return

                if not dates.isin(values.index).all():
                    return

                values = values.reindex(dates)

        try:

            arr = np.asarray(
                values,
                dtype=float
            ).reshape(-1)

        except (ValueError, TypeError):

            return

        if not np.isfinite(arr).all():
            return

        if len(arr) == len(dates):

            add_candidate(
                symbol,
                label + " | direct returns",
                arr
            )

            if (arr > 0).all():

                equity_returns = (
                    arr / np.r_[capital, arr[:-1]]
                    - 1.0
                )

                add_candidate(
                    symbol,
                    label + " | equity reconstruction",
                    equity_returns
                )

        elif len(arr) == len(dates) + 1:

            if (
                (arr > 0).all()
                and np.isclose(arr[0], capital)
            ):

                add_candidate(
                    symbol,
                    label + " | initial capital included",
                    arr[1:] / arr[:-1] - 1.0
                )

    for symbol in ["SPY", "QQQ"]:

        obj = BENCHMARK_CURVES43K8G[symbol]

        if isinstance(obj, pd.DataFrame):

            frame = obj.copy(deep=False)

            if (
                not isinstance(
                    frame.index,
                    pd.DatetimeIndex
                )
                and "Date" in frame.columns
            ):

                frame = frame.copy()

                frame["Date"] = pd.to_datetime(
                    frame["Date"]
                )

                frame = frame.set_index("Date")

            for col in frame.columns:

                name = str(col).lower()

                if any(
                    keyword in name
                    for keyword in [
                        "equity",
                        "return",
                        "wealth",
                        "balance",
                        "value",
                        "dlyret"
                    ]
                ):

                    inspect_values(
                        symbol,
                        "BENCHMARK_CURVES43K8G | "
                        + str(col),
                        frame[col]
                    )

        elif isinstance(
            obj,
            (pd.Series, np.ndarray, list, tuple)
        ):

            inspect_values(
                symbol,
                "BENCHMARK_CURVES43K8G",
                obj
            )

        elif isinstance(obj, dict):

            for key, value in obj.items():

                if isinstance(
                    value,
                    (
                        pd.Series,
                        np.ndarray,
                        list,
                        tuple
                    )
                ):

                    inspect_values(
                        symbol,
                        "BENCHMARK_CURVES43K8G | "
                        + str(key),
                        value
                    )

    # ========================================================
    # 4. RAW CRSP FIRST-SESSION EXECUTION AUDIT
    # ========================================================

    print("\n===== FIRST SESSION EXECUTION AUDIT =====")

    raw = bench_raw43K8G.copy(deep=True)

    raw.columns = [
        str(c).lower()
        for c in raw.columns
    ]

    raw["dlycaldt"] = pd.to_datetime(
        raw["dlycaldt"]
    )

    raw["permno"] = pd.to_numeric(
        raw["permno"]
    )

    identifiers = {
        "SPY": 84398,
        "QQQ": 86755
    }

    first_session_verified = {}

    raw_open_returns = {}

    for symbol, permno in identifiers.items():

        temp = (
            raw.loc[
                raw["permno"] == permno
            ]
            .sort_values("dlycaldt")
            .set_index("dlycaldt")
        )

        assert temp.index.is_unique

        temp = temp.reindex(dates)

        normal_returns = pd.to_numeric(
            temp["dlyret"],
            errors="coerce"
        ).to_numpy(dtype=float)

        assert np.isfinite(normal_returns).all()

        first_open = float(
            temp["dlyopen"].iloc[0]
        )

        first_close = float(
            temp["dlyclose"].iloc[0]
        )

        assert first_open > 0
        assert first_close > 0

        intraday_first = (
            first_close / first_open - 1.0
        )

        open_entry = normal_returns.copy()

        open_entry[0] = intraday_first

        raw_open_returns[symbol] = open_entry.copy()

        zero_first = normal_returns.copy()
        zero_first[0] = 0.0

        add_candidate(
            symbol,
            "CRSP | all close-to-close",
            normal_returns
        )

        add_candidate(
            symbol,
            "CRSP | first open-to-close",
            open_entry
        )

        add_candidate(
            symbol,
            "CRSP | first session zero control",
            zero_first
        )

        normal_result = calculate(normal_returns)
        open_result = calculate(open_entry)

        first_session_verified[symbol] = bool(
            abs(
                open_result["CAGR"]
                - expected[symbol]
            ) < 1e-6
        )

        print("\n", symbol)

        print("First date:", dates[0])
        print("First open:", first_open)
        print("First close:", first_close)

        print(
            "First close-to-close return %:",
            round(normal_returns[0] * 100, 8)
        )

        print(
            "First open-to-close return %:",
            round(intraday_first * 100, 8)
        )

        print(
            "All close-to-close CAGR:",
            round(normal_result["CAGR"], 8)
        )

        print(
            "First open-entry CAGR:",
            round(open_result["CAGR"], 8)
        )

        print(
            "Original benchmark CAGR:",
            round(expected[symbol], 8)
        )

        print(
            "First-session explanation verified:",
            first_session_verified[symbol]
        )

    # ========================================================
    # 5. SELECT VERIFIED ORIGINAL BENCHMARKS
    # ========================================================

    verified = {}
    source_names = {}

    print("\n===== BENCHMARK CANDIDATE VALIDATION =====")

    for symbol in ["SPY", "QQQ"]:

        options = candidates[symbol]

        print("\n", symbol)

        report = pd.DataFrame([
            {
                k: v
                for k, v in item.items()
                if k != "Returns"
            }
            for item in options
        ])

        if len(report):

            print(
                report.round(10).to_string(index=False)
            )

        matched = [
            item for item in options
            if item["Passed"]
        ]

        # Prefer the actual original benchmark curve.
        # Otherwise allow the verified opening convention.

        accepted = [
            item for item in matched
            if (
                item["Source"].startswith(
                    "BENCHMARK_CURVES43K8G"
                )
                or item["Source"] == (
                    "CRSP | first open-to-close"
                )
            )
        ]

        if not accepted:

            print(
                "\nOriginal benchmark not fully reconciled:",
                symbol
            )

            continue

        accepted.sort(
            key=lambda item: (
                not item["Source"].startswith(
                    "BENCHMARK_CURVES43K8G"
                ),
                item["Equity Error"]
            )
        )

        chosen = accepted[0]

        # Reconcile all accepted daily paths when available.

        for other in accepted[1:]:

            np.testing.assert_allclose(
                chosen["Returns"],
                other["Returns"],
                atol=1e-10,
                rtol=1e-9,
                err_msg=(
                    symbol
                    + " | Verified paths disagree"
                )
            )

        verified[symbol] = chosen["Returns"].copy()

        source_names[symbol] = chosen["Source"]

        print("\nSelected source:", chosen["Source"])
        print("Annual return: PASS")
        print("Sharpe ratio: PASS")
        print("Maximum drawdown: PASS")
        print("Final equity: PASS")

    if len(verified) != 2:

        print("\nBENCHMARK REVIEW REQUIRED")
        print("No original research modified.")
        print("No alternative benchmarks substituted.")
        print("Broker execution: DISABLED")

        return (
            None,
            None,
            {
                "status": "BENCHMARK_REVIEW_REQUIRED"
            },
            verified
        )

    # ========================================================
    # 6. REUSE ORIGINAL MATCHED BENCHMARK RESEARCH
    # ========================================================

    print("\n===== RESEARCH FUNCTION RECONSTRUCTION =====")

    original_source = textwrap.dedent(
        inspect.getsource(
            run_matched_benchmarks43K8K1
        )
    )

    original_digest = hashlib.sha256(
        original_source.encode()
    ).hexdigest()

    start_marker = '    candidates = {'

    end_marker = (
        '    def metrics(r):'
    )

    assert original_source.count(
        start_marker
    ) == 1

    assert original_source.count(
        end_marker
    ) == 1

    start = original_source.index(start_marker)
    end = original_source.index(end_marker)

    assert start < end

    replacement = """
    benchmark_returns = {
        symbol: np.asarray(
            values,
            dtype=float
        ).copy()
        for symbol, values in
        VERIFIED_BENCHMARK_RETURNS_LOCAL.items()
    }

    benchmark_sources = dict(
        VERIFIED_BENCHMARK_SOURCES_LOCAL
    )

    assert set(benchmark_returns) == {"SPY", "QQQ"}

    for symbol, values in benchmark_returns.items():

        assert len(values) == len(dates)
        assert np.isfinite(values).all()

        assert abs(
            cagr(values) - expected[symbol]
        ) < 1e-6

    print("Verified original benchmark injection: PASS")

"""

    repaired_source = (
        original_source[:start]
        + replacement
        + original_source[end:]
    )

    repaired_source = repaired_source.replace(
        "def run_matched_benchmarks43K8K1():",
        "def run_verified_matched43K8K1B():",
        1
    )

    repaired_source = repaired_source.replace(
        "43K8K1_exposure_matched_v1",
        "43K8K1B_verified_exposure_matched_v1"
    )

    repaired_source = repaired_source.replace(
        "CELL 43K.8K.1: COMPLETE",
        "CELL 43K.8K.1B: ANALYSIS COMPLETE"
    )

    ast.parse(repaired_source)

    namespace = dict(
        run_matched_benchmarks43K8K1.__globals__
    )

    namespace[
        "VERIFIED_BENCHMARK_RETURNS_LOCAL"
    ] = verified

    namespace[
        "VERIFIED_BENCHMARK_SOURCES_LOCAL"
    ] = source_names

    exec(
        compile(
            repaired_source,
            "<verified-exposure-matched-analysis>",
            "exec",
            dont_inherit=True
        ),
        namespace
    )

    print("Original research source: PRESERVED")
    print("Original validation controls: RETAINED")
    print("Independent research copy: CONSTRUCTED")
    print("Original SHA256:", original_digest)

    # ========================================================
    # 7. EXECUTE 1,104 BENCHMARK COMPARISONS
    # ========================================================

    print("\n===== EXECUTING MATCHED COMPARISONS =====")

    results, aggregate, summary = namespace[
        "run_verified_matched43K8K1B"
    ]()

    assert summary["status"] == (
        "AVERAGE_EXPOSURE_MATCHING_COMPLETE"
    )

    assert len(results) == 1104

    assert summary["portfolios_reviewed"] == 552

    assert hashlib.sha256(
        textwrap.dedent(
            inspect.getsource(
                run_matched_benchmarks43K8K1
            )
        ).encode()
    ).hexdigest() == original_digest

    integrity43J5()

    print("\n===== FINAL VERIFICATION =====")
    print("Original benchmark curves: VERIFIED")
    print("Historical comparisons:", len(results))
    print("Original research integrity: PASS")
    print("Original portfolios modified: NO")
    print("New strategy backtests: 0")
    print("Broker orders submitted: 0")
    print("CELL 43K.8K.1B: COMPLETE")

    return (
        results,
        aggregate,
        summary,
        verified
    )


(
    MATCHED_RESULTS43K8K1B,
    MATCHED_AGGREGATE43K8K1B,
    summary43K8K1B,
    VERIFIED_BENCHMARK_RETURNS43K8K1B
) = repair_matched_benchmarks43K8K1B()