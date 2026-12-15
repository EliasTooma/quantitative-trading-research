# ============================================================
# CELL 43K.7 - EXPANDED SIGNAL RECONSTRUCTION
# STOCK V4 EXTENDED RESEARCH
# ============================================================

import ast
import hashlib
import json
import re
import time
import pandas as pd

from pathlib import Path

started_fix43K7 = time.perf_counter()

print("STOCK V4 - EXPANDED SIGNAL RECONSTRUCTION")
print("Broker execution: DISABLED")

# ============================================================
# 1. RESEARCH PREFLIGHT
# ============================================================

assert summary43K6B["status"] == "PRICE_RECONSTRUCTION_PASS"

assert (
    summary43K6C["status"]
    == "POINT_IN_TIME_ELIGIBILITY_PASS"
)

integrity43J5()

assert len(UNIVERSE43C) == 119
assert len(CURVES43G) == 119
assert len(RETURNS43C) == 627

print("Research prerequisites: PASS")

# ============================================================
# 2. VERIFY ALL THREE ELIGIBILITY WINDOWS
# ============================================================

eligibility_fix43K7 = ELIGIBLE_CLOSE43K6C

assert eligibility_fix43K7.shape == (3520, 782)

assert eligibility_fix43K7.index.is_unique
assert eligibility_fix43K7.columns.is_unique
assert eligibility_fix43K7.index.is_monotonic_increasing
assert not eligibility_fix43K7.isna().any().any()

calendar_fix43K7 = pd.DatetimeIndex(
    eligibility_fix43K7.index
)

research_dates_fix43K7 = pd.DatetimeIndex(
    RESEARCH_DATES43K6C
)

research_positions_fix43K7 = (
    calendar_fix43K7.get_indexer(
        research_dates_fix43K7
    )
)

assert (
    research_positions_fix43K7 > 0
).all()

signal_dates_fix43K7 = calendar_fix43K7[
    research_positions_fix43K7 - 1
]

assert len(research_dates_fix43K7) == 2766
assert len(signal_dates_fix43K7) == 2766

assert signal_dates_fix43K7[0] == pd.Timestamp(
    "2014-12-31"
)

assert signal_dates_fix43K7[-1] == pd.Timestamp(
    "2025-12-30"
)

full_eligibility_fix43K7 = (
    eligibility_fix43K7
)

research_eligibility_fix43K7 = (
    eligibility_fix43K7.loc[
        research_dates_fix43K7
    ]
)

signal_eligibility_fix43K7 = (
    eligibility_fix43K7.loc[
        signal_dates_fix43K7
    ]
)

def eligibility_counts_fix43K7(matrix):

    return {
        "Sessions": int(len(matrix)),

        "Eligible Member Days": int(
            matrix.sum().sum()
        ),

        "Eligible Securities": int(
            matrix.any(axis=0).sum()
        )
    }

eligibility_audit_fix43K7 = pd.DataFrame({

    "FULL_HISTORY":
        eligibility_counts_fix43K7(
            full_eligibility_fix43K7
        ),

    "RESEARCH_EXECUTION":
        eligibility_counts_fix43K7(
            research_eligibility_fix43K7
        ),

    "RESEARCH_SIGNAL":
        eligibility_counts_fix43K7(
            signal_eligibility_fix43K7
        )

}).T

print("\n===== CORRECTED ELIGIBILITY VALIDATION =====")

print(eligibility_audit_fix43K7.to_string())

assert int(
    full_eligibility_fix43K7.sum().sum()
) == summary43K6C[
    "eligible_member_days_all_years"
] == 1528511

assert int(
    full_eligibility_fix43K7.any(axis=0).sum()
) == 745

assert int(
    research_eligibility_fix43K7.sum().sum()
) == 1382033

assert int(
    research_eligibility_fix43K7.any(axis=0).sum()
) == 728

assert int(
    signal_eligibility_fix43K7.sum().sum()
) == 1382033

assert int(
    signal_eligibility_fix43K7.any(axis=0).sum()
) == 728

print("\nFull historical eligibility: PASS")
print("Research execution eligibility: PASS")
print("Research signal eligibility: PASS")
print("Signal-execution timing: PASS")

# ============================================================
# 3. PERSISTENT CORRECTED SOURCE LOCATION
# ============================================================

FIX_ROOT43K7 = Path(
    "research_output"
    "/stock_v4"
    "/runtime_checkpoints/incremental_v2"
    "/recovery_sources/43K7_eligibility_fix_v1"
)

FIX_SOURCE43K7 = (
    FIX_ROOT43K7 / "43K7_corrected.py"
)

FIX_MANIFEST43K7 = (
    FIX_ROOT43K7 / "source_manifest.json"
)

FIX_ROOT43K7.mkdir(
    parents=True,
    exist_ok=True
)

# ============================================================
# 4. IDENTIFY INCORRECT FULL-MATRIX ASSERTIONS
# ============================================================

def find_eligibility_assertions_fix43K7(source):

    tree = ast.parse(source)

    corrections = []

    replacements = {
        1382033: 1528511,
        728: 745
    }

    for node in ast.walk(tree):

        if not isinstance(node, ast.Assert):
            continue

        if not isinstance(node.test, ast.Compare):
            continue

        comparison = node.test

        if len(comparison.ops) != 1:
            continue

        if not isinstance(comparison.ops[0], ast.Eq):
            continue

        left = comparison.left
        right = comparison.comparators[0]

        for expression, constant in (
            (left, right),
            (right, left)
        ):

            if not isinstance(constant, ast.Constant):
                continue

            if constant.value not in replacements:
                continue

            if type(constant.value) is not int:
                continue

            expression_nodes = list(
                ast.walk(expression)
            )

            matrix_reference = any(

                isinstance(item, ast.Name)

                and item.id
                == "SIGNAL_ELIGIBILITY43K7"

                for item in expression_nodes
            )

            if not matrix_reference:
                continue

            # Do not change assertions that already
            # restrict the matrix to a particular period.

            restricted_window = any(

                isinstance(item, ast.Subscript)

                or (

                    isinstance(item, ast.Attribute)

                    and item.attr in {
                        "loc",
                        "iloc",
                        "reindex",
                        "filter",
                        "query",
                        "truncate",
                        "head",
                        "tail"
                    }
                )

                for item in expression_nodes
            )

            if restricted_window:
                continue

            methods = [

                item.attr

                for item in expression_nodes

                if isinstance(item, ast.Attribute)
            ]

            if constant.value == 1382033:

                if methods.count("sum") < 2:
                    continue

            elif constant.value == 728:

                if "any" not in methods:
                    continue

                if "sum" not in methods:
                    continue

            corrections.append({

                "line": constant.lineno,

                "column": constant.col_offset,

                "end_line": constant.end_lineno,

                "end_column": constant.end_col_offset,

                "original_value": constant.value,

                "corrected_value":
                    replacements[constant.value],

                "original_assertion":
                    ast.get_source_segment(
                        source, node
                    )
            })

    return corrections

# ============================================================
# 5. RECOVER THE ORIGINAL FAILED CELL
# ============================================================

if FIX_SOURCE43K7.exists() and FIX_MANIFEST43K7.exists():

    manifest_fix43K7 = json.loads(
        FIX_MANIFEST43K7.read_text(
            encoding="utf-8"
        )
    )

    corrected_source_fix43K7 = (
        FIX_SOURCE43K7.read_text(
            encoding="utf-8"
        )
    )

    assert hashlib.sha256(
        corrected_source_fix43K7.encode("utf-8")
    ).hexdigest() == manifest_fix43K7[
        "corrected_source_sha256"
    ]

    print("\nExisting corrected source: VERIFIED")

else:

    history_fix43K7 = list(
        get_ipython().history_manager.input_hist_raw
    )

    source_candidates_fix43K7 = []

    for history_index, source in enumerate(
        history_fix43K7
    ):

        if not isinstance(source, str):
            continue

        if not re.search(

            r"(?m)^\s*#\s*CELL\s+43K\.7\s*[-:]",

            source

        ):
            continue

        if "summary43K7" not in source:
            continue

        if "SIGNAL_ELIGIBILITY43K7" not in source:
            continue

        try:

            corrections = (
                find_eligibility_assertions_fix43K7(
                    source
                )
            )

        except SyntaxError:

            continue

        member_day_error = any(

            item["original_value"] == 1382033

            for item in corrections
        )

        if member_day_error:

            source_candidates_fix43K7.append(
                (
                    history_index,
                    source,
                    corrections
                )
            )

    assert source_candidates_fix43K7, (

        "Original failed Cell 43K.7 was not found "
        "in this runtime's execution history."
    )

    (
        original_index_fix43K7,

        original_source_fix43K7,

        corrections_fix43K7

    ) = source_candidates_fix43K7[-1]

    original_source_hash_fix43K7 = hashlib.sha256(

        original_source_fix43K7.encode("utf-8")

    ).hexdigest()

    print("\n===== ORIGINAL SOURCE RECOVERY =====")

    print(
        "Execution index:",
        original_index_fix43K7
    )

    print(
        "Original source lines:",
        len(original_source_fix43K7.splitlines())
    )

    print(
        "Original source SHA256:",
        original_source_hash_fix43K7
    )

    print(
        "Incorrect assertions identified:",
        len(corrections_fix43K7)
    )

    # ========================================================
    # 6. CORRECT ONLY THE INVALID NUMERIC ASSERTIONS
    # ========================================================

    source_lines_fix43K7 = (
        original_source_fix43K7
        .encode("utf-8")
        .splitlines(keepends=True)
    )

    for correction in sorted(

        corrections_fix43K7,

        key=lambda item: (
            item["line"],
            item["column"]
        ),

        reverse=True

    ):

        assert (
            correction["line"]
            == correction["end_line"]
        )

        line_index = correction["line"] - 1

        line = source_lines_fix43K7[line_index]

        start = correction["column"]
        end = correction["end_column"]

        original_literal = line[start:end]

        assert int(
            original_literal.decode("utf-8")
        ) == correction["original_value"]

        replacement = str(

            correction["corrected_value"]

        ).encode("utf-8")

        source_lines_fix43K7[line_index] = (

            line[:start]

            + replacement

            + line[end:]
        )

        print(
            "Line", correction["line"], "|",
            correction["original_value"],
            "->",
            correction["corrected_value"]
        )

    corrected_source_fix43K7 = (

        b"".join(source_lines_fix43K7)

        .decode("utf-8")
    )

    # ========================================================
    # 7. VERIFY THAT STRATEGY CODE WAS NOT CHANGED
    # ========================================================

    original_tree_fix43K7 = ast.parse(
        original_source_fix43K7
    )

    corrected_tree_fix43K7 = ast.parse(
        corrected_source_fix43K7
    )

    original_non_assertions_fix43K7 = [

        ast.dump(node, include_attributes=False)

        for node in original_tree_fix43K7.body

        if not isinstance(node, ast.Assert)
    ]

    corrected_non_assertions_fix43K7 = [

        ast.dump(node, include_attributes=False)

        for node in corrected_tree_fix43K7.body

        if not isinstance(node, ast.Assert)
    ]

    assert (

        original_non_assertions_fix43K7

        == corrected_non_assertions_fix43K7
    )

    assert not find_eligibility_assertions_fix43K7(
        corrected_source_fix43K7
    )

    corrected_source_hash_fix43K7 = hashlib.sha256(

        corrected_source_fix43K7.encode("utf-8")

    ).hexdigest()

    compile(

        corrected_source_fix43K7,

        str(FIX_SOURCE43K7),

        "exec"
    )

    manifest_fix43K7 = {

        "stage": "43K.7",

        "original_execution_index":
            original_index_fix43K7,

        "original_source_sha256":
            original_source_hash_fix43K7,

        "corrected_source_sha256":
            corrected_source_hash_fix43K7,

        "corrections":
            corrections_fix43K7,

        "strategy_formulas_modified": False,

        "eligibility_rules_modified": False,

        "original_engine_modified": False,

        "broker_execution": False
    }

    # Never overwrite a different existing source.

    if FIX_SOURCE43K7.exists():

        assert FIX_SOURCE43K7.read_bytes() == (
            corrected_source_fix43K7.encode("utf-8")
        )

    else:

        with FIX_SOURCE43K7.open("xb") as file:

            file.write(
                corrected_source_fix43K7.encode("utf-8")
            )

    if not FIX_MANIFEST43K7.exists():

        with FIX_MANIFEST43K7.open(
            "x",
            encoding="utf-8"
        ) as file:

            json.dump(
                manifest_fix43K7,
                file,
                indent=2
            )

    print("\nStrategy formulas unchanged: PASS")
    print("Eligibility rules unchanged: PASS")
    print("Corrected source syntax: PASS")

# ============================================================
# 8. VERIFY PERSISTENT SOURCE BEFORE EXECUTION
# ============================================================

assert FIX_SOURCE43K7.is_file()
assert FIX_MANIFEST43K7.is_file()

saved_manifest_fix43K7 = json.loads(
    FIX_MANIFEST43K7.read_text(
        encoding="utf-8"
    )
)

saved_source_fix43K7 = (
    FIX_SOURCE43K7.read_bytes()
)

assert hashlib.sha256(

    saved_source_fix43K7

).hexdigest() == saved_manifest_fix43K7[
    "corrected_source_sha256"
]

assert (

    saved_manifest_fix43K7[
        "strategy_formulas_modified"
    ] is False
)

assert (

    saved_manifest_fix43K7[
        "eligibility_rules_modified"
    ] is False
)

print("\n===== CORRECTED SOURCE CHECKPOINT =====")

print("Source:", FIX_SOURCE43K7)

print(
    "SHA256:",
    saved_manifest_fix43K7[
        "corrected_source_sha256"
    ]
)

print("Persistent source verification: PASS")

# ============================================================
# 9. EXECUTE THE COMPLETE CORRECTED RESEARCH CELL
# ============================================================

print("\n===== BEGIN CORRECTED SIGNAL RECONSTRUCTION =====")

exec(

    compile(

        saved_source_fix43K7.decode("utf-8"),

        str(FIX_SOURCE43K7),

        "exec"
    ),

    globals(),

    globals()
)

# ============================================================
# 10. FINAL RESEARCH VALIDATION
# ============================================================

required_objects_fix43K7 = [

    "SIGNALS43K7",

    "MARKET_REGIME43K7",

    "SIGNAL_ELIGIBILITY43K7",

    "SIGNAL_AUDIT43K7",

    "summary43K7"
]

for name in required_objects_fix43K7:

    assert name in globals(), (
        "Missing required research object", name
    )

assert summary43K7["status"] == (
    "EXPANDED_SIGNAL_RECONSTRUCTION_PASS"
)

assert SIGNAL_ELIGIBILITY43K7.shape == (
    3520, 782
)

assert int(
    SIGNAL_ELIGIBILITY43K7.sum().sum()
) == 1528511

assert int(
    SIGNAL_ELIGIBILITY43K7.any(axis=0).sum()
) == 745

assert int(

    SIGNAL_ELIGIBILITY43K7.loc[
        signal_dates_fix43K7
    ].sum().sum()

) == 1382033

assert int(

    SIGNAL_ELIGIBILITY43K7.loc[
        signal_dates_fix43K7
    ].any(axis=0).sum()

) == 728

pd.testing.assert_frame_equal(

    SIGNAL_ELIGIBILITY43K7.astype(bool),

    ELIGIBLE_CLOSE43K6C.astype(bool)
)

integrity43J5()

# ============================================================
# 11. REGISTER SOURCE PROVENANCE IN RESEARCH SUMMARY
# ============================================================

summary43K7.update({

    "eligibility_period_assertions_corrected": True,

    "full_historical_eligible_member_days":
        1528511,

    "full_historical_eligible_securities":
        745,

    "research_signal_eligible_member_days":
        1382033,

    "research_signal_eligible_securities":
        728,

    "corrected_source_path":
        str(FIX_SOURCE43K7),

    "corrected_source_sha256":
        saved_manifest_fix43K7[
            "corrected_source_sha256"
        ],

    "original_strategy_formulas_modified":
        False,

    "original_eligibility_rules_modified":
        False,

    "original_research_integrity_passed":
        True,

    "production_approved":
        False,

    "broker_execution":
        False
})

print("\n===== FINAL CORRECTED CELL 43K.7 SUMMARY =====")

print(
    json.dumps(
        summary43K7,
        indent=2,
        default=str
    )
)

print("\nHistorical eligibility: PASS")
print("Research-period eligibility: PASS")
print("Original strategy formulas preserved: PASS")
print("Original research integrity: PASS")
print("Corrected source saved: PASS")

print(
    "Elapsed seconds:",
    round(
        time.perf_counter() - started_fix43K7,
        2
    )
)

print("Automatic checkpoint: AWAITING POST-EXECUTION")
print("Next research stage: 43K.7B")
print("Broker orders submitted: 0")
print("CELL 43K.7: COMPLETE")