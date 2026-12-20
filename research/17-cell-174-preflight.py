# ============================================================
# CELL 43K.8J.2A - REINVESTMENT ENGINE PREFLIGHT
# STOCK V4 RESEARCH
# ============================================================

import ast
import inspect
import textwrap
import hashlib
import numpy as np
import pandas as pd

def reinvestment_preflight43K8J2A():

    ns = globals()

    print("STOCK V4 - REINVESTMENT ENGINE PREFLIGHT")
    print("Broker execution: DISABLED")

    required = [
        "simulate43K8B",
        "ENGINE_INPUTS43K8B",
        "ENGINE_SIGNALS43K8B",
        "ENGINE_ASSETS43K8B",
        "TARGETS43K7B",
        "SIGNALS43K7",
        "SIGNAL_ELIGIBILITY43K7",
        "INDUSTRY43K6C",
        "MARKET_REGIME43K7",
        "HALT_ENGINE_SOURCE43K8F",
        "HALT_POLICY43K8F",
        "COMBINED_CURVES43K8G",
        "COMBINED_ALLOCATION_RESULTS43K8I5",
        "CASH_FACTORS43K8J1",
        "summary43K8J1",
        "integrity43J5"
    ]

    print("\n===== RUNTIME INVENTORY =====")

    missing = []

    for name in required:

        available = name in ns

        print(
            name,
            "|",
            "AVAILABLE" if available else "MISSING"
        )

        if not available:
            missing.append(name)

    if "integrity43J5" in ns:
        ns["integrity43J5"]()
        print("\nOriginal research integrity: PASS")

    print("\n===== ENGINE INVENTORY =====")

    for name in [
        "simulate43K8B",
        "simulate43K8F",
        "simulate_strategy43K8B",
        "run_combined_allocation43K8I5"
    ]:

        obj = ns.get(name)

        if not callable(obj):
            print(name, "| NOT AVAILABLE")
            continue

        print("\nFunction:", name)
        print("Signature:", inspect.signature(obj))

        try:

            source = textwrap.dedent(
                inspect.getsource(obj)
            )

            print("Source lines:", len(source.splitlines()))

            print(
                "Source SHA256:",
                hashlib.sha256(
                    source.encode()
                ).hexdigest()
            )

            tree = ast.parse(source)

            if name == "run_combined_allocation43K8I5":

                print("\n===== ALLOCATION HELPERS =====")

                for node in ast.walk(tree):

                    if not isinstance(node, ast.FunctionDef):
                        continue

                    if node.name == name:
                        continue

                    print(
                        node.name,
                        "|",
                        ast.unparse(node.args)
                    )

                    if node.name in [
                        "select_positions",
                        "allocate",
                        "exposure_request",
                        "execute_candidate"
                    ]:

                        print("\n", ast.unparse(node))

                print("\n===== ALLOCATION CALLS =====")

                for i, line in enumerate(
                    source.splitlines(), 1
                ):

                    if any(x in line for x in [
                        "select_positions(",
                        "allocate(",
                        "exposure_request(",
                        "execute_candidate(",
                        "simulate43K8",
                        "policies =",
                        "position_limits",
                        "original =",
                        "schedule =",
                        "signal_map"
                    ]):

                        print(f"{i:04d} | {line}")

            elif name in [
                "simulate43K8B",
                "simulate43K8F"
            ]:

                print("\nAccounting insertion points:")

                for i, line in enumerate(
                    source.splitlines(), 1
                ):

                    if any(x in line for x in [
                        "previous_equity",
                        "expected_equity",
                        "opening_equity",
                        "daily_return =",
                        "for i, date",
                        "cash +=",
                        "cash -=",
                        "cash = float",
                        "settled_today",
                        "receivable_value()",
                        "rows.append"
                    ]):

                        print(f"{i:04d} | {line}")

        except Exception as exc:

            print(
                "Source inspection unavailable:",
                type(exc).__name__,
                str(exc)
            )

    print("\n===== HALT ENGINE SOURCE =====")

    halt_source = ns.get("HALT_ENGINE_SOURCE43K8F")

    if isinstance(halt_source, str):

        print("Source length:", len(halt_source))

        try:

            tree = ast.parse(halt_source)

            for node in tree.body:

                if isinstance(node, ast.FunctionDef):

                    print(
                        node.name,
                        "|",
                        ast.unparse(node.args)
                    )

            print("Halt source parsing: PASS")

        except Exception as exc:
            print("Halt source parsing:", str(exc))

    print("\n===== CASH FACTOR VALIDATION =====")

    factors = ns.get("CASH_FACTORS43K8J1")

    print("Container type:", type(factors).__name__)

    if isinstance(factors, (dict, pd.DataFrame)):

        for key in factors:

            values = np.asarray(
                factors[key],
                dtype=float
            )

            print(
                key,
                "| Shape:", values.shape,
                "| Finite:", np.isfinite(values).all(),
                "| Min:", round(float(values.min()), 10),
                "| Max:", round(float(values.max()), 10),
                "| First:", float(values.flat[0])
            )

    print("\n===== OPTIMIZED ALLOCATION RESULTS =====")

    results = ns.get(
        "COMBINED_ALLOCATION_RESULTS43K8I5"
    )

    if isinstance(results, pd.DataFrame):

        print("Shape:", results.shape)
        print("Columns:", results.columns.tolist())

        for col in [
            "Strategy",
            "Position Limit",
            "Policy",
            "Accounting"
        ]:

            if col in results.columns:

                print("\n", col)

                print(
                    results[col]
                    .value_counts(dropna=False)
                    .to_string()
                )

    print("\n===== EXISTING PORTFOLIO STRUCTURE =====")

    curves = ns.get("COMBINED_CURVES43K8G")

    if isinstance(curves, dict) and curves:

        key = next(iter(curves))
        curve = curves[key]

        print("Portfolio count:", len(curves))
        print("Example key:", key)
        print("Curve shape:", curve.shape)
        print("Curve columns:", curve.columns.tolist())

    print("\n===== ADDITIONAL ALLOCATION OBJECTS =====")

    for name in sorted(list(ns)):

        if "43K8I5" in name:

            obj = ns[name]

            print(
                name,
                "|",
                type(obj).__name__,
                "|",
                getattr(obj, "shape", "")
            )

    print("\n===== CURRENT CHECKPOINT =====")

    state = ns.get("AUTO_STATE43KR6B", {})

    for key in [
        "enabled",
        "last_research_stage",
        "next_research_stage"
    ]:

        print(key, ":", state.get(key))

    print("\n===== PREFLIGHT SUMMARY =====")

    print("Missing required objects:", missing)
    print("Original portfolios modified: NO")
    print("Original engines modified: NO")
    print("New backtests executed: 0")
    print("Checkpoint advanced: NO")
    print("Broker orders submitted: 0")
    print("CELL 43K.8J.2A: COMPLETE")


reinvestment_preflight43K8J2A()