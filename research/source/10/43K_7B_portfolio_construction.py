# ============================================================
# CELL 43K.7B - EXPANDED PORTFOLIO CONSTRUCTION
# STOCK V4 - CORRECTED ALLOCATION IMPLEMENTATION
# ============================================================

import ast
import hashlib
import json
import time

from pathlib import Path

started_fix43K7B = time.perf_counter()

print("STOCK V4 - PORTFOLIO CONSTRUCTION CORRECTION")
print("Broker execution: DISABLED")

# ============================================================
# 1. PREFLIGHT
# ============================================================

assert summary43K7["status"] == (
    "EXPANDED_SIGNAL_RECONSTRUCTION_PASS"
)

assert summary43K6C["status"] == (
    "POINT_IN_TIME_ELIGIBILITY_PASS"
)

assert len(SIGNALS43K7) == 8
assert len(UNIVERSE43C) == 119
assert len(CURVES43G) == 119
assert len(RETURNS43C) == 627

integrity43J5()

print("Research prerequisites: PASS")
print("Original research integrity: PASS")

# ============================================================
# 2. PERSISTENT SOURCE LOCATION
# ============================================================

FIX_ROOT43K7B = Path(
    "research_output"
    "/stock_v4"
    "/runtime_checkpoints/incremental_v2"
    "/recovery_sources/43K7B_allocation_fix_v1"
)

FIX_SOURCE43K7B = (
    FIX_ROOT43K7B / "43K7B_corrected.py"
)

FIX_MANIFEST43K7B = (
    FIX_ROOT43K7B / "source_manifest.json"
)

FIX_ROOT43K7B.mkdir(
    parents=True,
    exist_ok=True
)

# ============================================================
# 3. CORRECTED HISTORICAL INDUSTRY CONSTRAINT FUNCTION
# ============================================================

# Instead of approximating the original constraint
# calculations, execute the actual original function
# separately for each historical classification pattern.

CONSTRAINT_SOURCE_FIX43K7B = """
def constrain_dynamic43K7B(
    raw_target,
    industry_ids
):

    assets = list(raw_target.columns)

    ids = np.asarray(
        industry_ids,
        dtype=int
    )

    raw = raw_target.to_numpy(
        dtype=np.float64
    )

    assert ids.shape == raw.shape
    assert np.isfinite(raw).all()
    assert (raw >= -1e-10).all()
    assert ids.min() >= 0

    assert not np.any(
        (raw > 1e-10)
        & (ids == 0)
    )

    maximum_industry = int(ids.max())

    groups = list(
        range(1, maximum_industry + 1)
    )

    if np.any(ids == 0):
        groups.append(0)

    assert groups

    namespace = allocation_namespace43K7B(
        assets,
        groups,
        dict(zip(assets, ids[0].tolist()))
    )

    original_constraint = namespace[
        "constrain_targets43J10"
    ]

    # Group dates by their historical industry mapping.
    # No future classifications are assigned to earlier dates.

    patterns = {}

    for i in range(len(ids)):

        key = ids[i].tobytes()

        if key not in patterns:

            patterns[key] = (
                ids[i].copy(),
                []
            )

        patterns[key][1].append(i)

    # Static-industry control:
    # use exactly the original matrix operation.

    if len(patterns) == 1:

        namespace["SECTOR38"] = dict(
            zip(assets, ids[0].tolist())
        )

        result = original_constraint(
            raw_target
        )

        assert result.shape == raw_target.shape

        return result

    # Historical dynamic-industry universe:
    # apply the same original function to each
    # group of identically classified dates.

    output = np.zeros_like(
        raw,
        dtype=np.float64
    )

    for group_ids, rows in patterns.values():

        namespace["SECTOR38"] = dict(
            zip(assets, group_ids.tolist())
        )

        constrained = original_constraint(
            raw_target.iloc[rows]
        )

        output[rows] = constrained.to_numpy(
            dtype=np.float64
        )

    assert np.isfinite(output).all()

    assert (
        output >= -1e-10
    ).all()

    assert (
        output <= raw + 1e-10
    ).all()

    assert (
        output.sum(axis=1)
        <= 1.0 + 1e-10
    ).all()

    assert not np.any(
        (output > 1e-10)
        & (ids == 0)
    )

    return pd.DataFrame(
        output,
        index=raw_target.index,
        columns=raw_target.columns
    )
"""

# ============================================================
# 4. RECOVER ORIGINAL FAILED SOURCE
# ============================================================

if (
    FIX_SOURCE43K7B.is_file()

    and

    FIX_MANIFEST43K7B.is_file()
):

    saved_manifest_fix43K7B = json.loads(
        FIX_MANIFEST43K7B.read_text(
            encoding="utf-8"
        )
    )

    corrected_source_fix43K7B = (
        FIX_SOURCE43K7B.read_text(
            encoding="utf-8"
        )
    )

    assert hashlib.sha256(

        corrected_source_fix43K7B.encode(
            "utf-8"
        )

    ).hexdigest() == saved_manifest_fix43K7B[
        "corrected_source_sha256"
    ]

    print("\nExisting corrected source: VERIFIED")

else:

    history_fix43K7B = list(

        get_ipython()

        .history_manager

        .input_hist_raw
    )

    candidates_fix43K7B = []

    for i, source in enumerate(
        history_fix43K7B
    ):

        if not isinstance(source, str):
            continue

        try:

            tree = ast.parse(source)

        except SyntaxError:

            continue

        function_names = {

            node.name

            for node in tree.body

            if isinstance(
                node,
                ast.FunctionDef
            )
        }

        if not {

            "allocation_namespace43K7B",

            "constrain_dynamic43K7B",

            "build_expanded_targets43K7B"

        }.issubset(function_names):

            continue

        if "summary43K7B" not in source:
            continue

        if "ORIGINAL_CONTROL_TARGETS43K7B" not in source:
            continue

        candidates_fix43K7B.append(
            (i, source)
        )

    assert candidates_fix43K7B, (

        "Previous Cell 43K.7B unavailable "
        "in the current runtime history."
    )

    (
        original_index_fix43K7B,

        original_source_fix43K7B

    ) = candidates_fix43K7B[-1]

    original_source_hash_fix43K7B = hashlib.sha256(

        original_source_fix43K7B.encode(
            "utf-8"
        )

    ).hexdigest()

    original_tree_fix43K7B = ast.parse(
        original_source_fix43K7B
    )

    corrected_tree_fix43K7B = ast.parse(
        original_source_fix43K7B
    )

    print("\n===== ORIGINAL SOURCE RECOVERY =====")

    print(

        "Execution index:",

        original_index_fix43K7B
    )

    print(

        "Original source lines:",

        len(
            original_source_fix43K7B.splitlines()
        )
    )

    print(

        "Original source SHA256:",

        original_source_hash_fix43K7B
    )

    # ========================================================
    # 5. REPLACE THE INDUSTRY CONSTRAINT ADAPTER
    # ========================================================

    replacement_constraint_fix43K7B = ast.parse(

        CONSTRAINT_SOURCE_FIX43K7B

    ).body[0]

    constraint_replacements43K7B = 0

    for i, node in enumerate(
        corrected_tree_fix43K7B.body
    ):

        if (

            isinstance(node, ast.FunctionDef)

            and

            node.name == "constrain_dynamic43K7B"
        ):

            corrected_tree_fix43K7B.body[i] = (
                replacement_constraint_fix43K7B
            )

            constraint_replacements43K7B += 1

    assert constraint_replacements43K7B == 1

    print("\nOriginal constraint function reuse: CONFIGURED")

    # ========================================================
    # 6. CORRECT INDUSTRY IDENTIFIER MAPPING
    # ========================================================

    builder_nodes_fix43K7B = [

        node

        for node in corrected_tree_fix43K7B.body

        if isinstance(
            node,
            ast.FunctionDef
        )

        and node.name
        == "build_expanded_targets43K7B"
    ]

    assert len(builder_nodes_fix43K7B) == 1

    builder_fix43K7B = (
        builder_nodes_fix43K7B[0]
    )

    # For the original 11-industry control,
    # reproduce the original 11-element sector array.
    # Do not insert an unnecessary zero category.

    replacement_groups_fix43K7B = ast.parse(
        """
groups = list(
    range(1, maximum_industry + 1)
)

if np.any(industry_array == 0):
    groups.append(0)

group_lookup = np.full(
    maximum_industry + 1,
    -1,
    dtype=int
)

for group_position, group_code in enumerate(groups):
    group_lookup[group_code] = group_position

assert (
    group_lookup[industry_array] >= 0
).all()
"""
    ).body

    group_replacements43K7B = 0

    new_builder_body43K7B = []

    for node in builder_fix43K7B.body:

        if (

            isinstance(node, ast.Assign)

            and len(node.targets) == 1

            and isinstance(
                node.targets[0],
                ast.Name
            )

            and node.targets[0].id == "groups"
        ):

            new_builder_body43K7B.extend(

                replacement_groups_fix43K7B
            )

            group_replacements43K7B += 1

        else:

            new_builder_body43K7B.append(
                node
            )

    builder_fix43K7B.body = (
        new_builder_body43K7B
    )

    assert group_replacements43K7B == 1

    # ========================================================
    # 7. USE ACTUAL INITIAL CLASSIFICATION MAPPING
    # ========================================================

    namespace_replacements43K7B = 0

    for node in builder_fix43K7B.body:

        if not isinstance(node, ast.Assign):
            continue

        if len(node.targets) != 1:
            continue

        target = node.targets[0]

        if not isinstance(target, ast.Name):
            continue

        if target.id != "namespace":
            continue

        assert isinstance(
            node.value,
            ast.Call
        )

        assert isinstance(
            node.value.func,
            ast.Name
        )

        assert node.value.func.id == (
            "allocation_namespace43K7B"
        )

        assert len(node.value.args) == 3

        node.value.args[2] = ast.parse(

            "dict(zip(assets, industry_array[0].tolist()))",

            mode="eval"

        ).body

        namespace_replacements43K7B += 1

    assert namespace_replacements43K7B == 1

    # ========================================================
    # 8. CORRECT DYNAMIC SECTOR IDS
    # ========================================================

    id_replacements43K7B = 0

    for node in ast.walk(
        builder_fix43K7B
    ):

        if not isinstance(node, ast.Assign):
            continue

        for target in node.targets:

            if not isinstance(
                target,
                ast.Subscript
            ):
                continue

            if not isinstance(
                target.value,
                ast.Name
            ):
                continue

            if target.value.id != "namespace":
                continue

            if not isinstance(
                target.slice,
                ast.Constant
            ):
                continue

            if target.slice.value != (
                "SECTOR_ID43J10"
            ):
                continue

            node.value = ast.parse(

                "group_lookup[ids]",

                mode="eval"

            ).body

            id_replacements43K7B += 1

    assert id_replacements43K7B == 1

    print("Industry category correction: PASS")
    print("Original sector identifier mapping: PRESERVED")

    # ========================================================
    # 9. VERIFY NO OTHER RESEARCH CODE WAS MODIFIED
    # ========================================================

    modified_functions43K7B = {

        "constrain_dynamic43K7B",

        "build_expanded_targets43K7B"
    }

    def unchanged_statements_fix43K7B(tree):

        return [

            ast.dump(
                node,
                include_attributes=False
            )

            for node in tree.body

            if not (

                isinstance(
                    node,
                    ast.FunctionDef
                )

                and node.name
                in modified_functions43K7B
            )
        ]

    assert (

        unchanged_statements_fix43K7B(
            original_tree_fix43K7B
        )

        ==

        unchanged_statements_fix43K7B(
            corrected_tree_fix43K7B
        )
    )

    corrected_tree_fix43K7B = (
        ast.fix_missing_locations(
            corrected_tree_fix43K7B
        )
    )

    corrected_source_fix43K7B = (

        "# STOCK V4 - CORRECTED PORTFOLIO CONSTRUCTION\n"

        +

        ast.unparse(
            corrected_tree_fix43K7B
        )

        +

        "\n"
    )

    compile(

        corrected_source_fix43K7B,

        str(FIX_SOURCE43K7B),

        "exec"
    )

    corrected_source_hash_fix43K7B = hashlib.sha256(

        corrected_source_fix43K7B.encode(
            "utf-8"
        )

    ).hexdigest()

    manifest_fix43K7B = {

        "stage": "43K.7B",

        "original_execution_index":
            original_index_fix43K7B,

        "original_source_sha256":
            original_source_hash_fix43K7B,

        "corrected_source_sha256":
            corrected_source_hash_fix43K7B,

        "modified_adapter_functions":
            sorted(
                modified_functions43K7B
            ),

        "original_constraint_function_reused":
            True,

        "unnecessary_control_sector_removed":
            True,

        "original_stock_caps_modified":
            False,

        "original_position_limits_modified":
            False,

        "original_strategy_formulas_modified":
            False,

        "validation_tolerance_relaxed":
            False,

        "broker_execution":
            False
    }

    if FIX_SOURCE43K7B.exists():

        assert FIX_SOURCE43K7B.read_bytes() == (

            corrected_source_fix43K7B.encode(
                "utf-8"
            )
        )

    else:

        with FIX_SOURCE43K7B.open("xb") as file:

            file.write(

                corrected_source_fix43K7B.encode(
                    "utf-8"
                )
            )

    if not FIX_MANIFEST43K7B.exists():

        with FIX_MANIFEST43K7B.open(

            "x",

            encoding="utf-8"

        ) as file:

            json.dump(

                manifest_fix43K7B,

                file,

                indent=2
            )

    print("\nUnrelated research statements unchanged: PASS")
    print("Original strategy definitions preserved: PASS")
    print("Validation tolerance preserved: PASS")
    print("Corrected source syntax: PASS")

# ============================================================
# 10. VERIFY CORRECTED PERSISTENT SOURCE
# ============================================================

assert FIX_SOURCE43K7B.is_file()
assert FIX_MANIFEST43K7B.is_file()

saved_manifest_fix43K7B = json.loads(

    FIX_MANIFEST43K7B.read_text(
        encoding="utf-8"
    )
)

saved_source_fix43K7B = (
    FIX_SOURCE43K7B.read_bytes()
)

assert hashlib.sha256(

    saved_source_fix43K7B

).hexdigest() == saved_manifest_fix43K7B[
    "corrected_source_sha256"
]

assert saved_manifest_fix43K7B[
    "validation_tolerance_relaxed"
] is False

assert saved_manifest_fix43K7B[
    "original_strategy_formulas_modified"
] is False

print("\n===== CORRECTED SOURCE CHECKPOINT =====")

print("Source:", FIX_SOURCE43K7B)

print(

    "SHA256:",

    saved_manifest_fix43K7B[
        "corrected_source_sha256"
    ]
)

print("Persistent source verification: PASS")

# ============================================================
# 11. REEXECUTE COMPLETE PORTFOLIO CONSTRUCTION
# ============================================================

print("\n===== BEGIN CORRECTED PORTFOLIO CONSTRUCTION =====")

exec(

    compile(

        saved_source_fix43K7B.decode(
            "utf-8"
        ),

        str(FIX_SOURCE43K7B),

        "exec"
    ),

    globals(),

    globals()
)

# ============================================================
# 12. STRICT FINAL VALIDATION
# ============================================================

assert summary43K7B["status"] == (

    "EXPANDED_PORTFOLIO_CONSTRUCTION_PASS"
)

assert len(TARGETS43K7B) == 119
assert len(BASE_TARGETS43K7B) == 9
assert len(TARGET_AUDIT43K7B) == 119
assert len(ALLOCATION_CONTROL43K7B) == 119

assert set(TARGETS43K7B) == set(
    UNIVERSE43C
)

assert (

    ALLOCATION_CONTROL43K7B["Status"] == "PASS"

).all()

assert float(

    ALLOCATION_CONTROL43K7B[
        "Maximum Weight Error"
    ].max()

) <= 1e-9

assert (

    TARGET_AUDIT43K7B[
        "Eligibility Violations"
    ].sum()

) == 0

assert summary43K7B[
    "portfolio_prefix_controls_passed"
] == 119

assert summary43K7B[
    "maximum_prefix_allocation_error"
] <= 1e-9

assert summary43K7B[
    "broker_execution"
] is False

integrity43J5()

# ============================================================
# 13. SAVE CORRECTION PROVENANCE
# ============================================================

summary43K7B.update({

    "allocation_adapter_corrected":
        True,

    "original_constraint_function_reused":
        True,

    "original_sector_identifier_mapping_preserved":
        True,

    "validation_tolerance_relaxed":
        False,

    "original_strategy_formulas_modified":
        False,

    "corrected_source_path":
        str(FIX_SOURCE43K7B),

    "corrected_source_sha256":
        saved_manifest_fix43K7B[
            "corrected_source_sha256"
        ],

    "correction_total_elapsed_seconds":
        round(

            time.perf_counter()
            - started_fix43K7B,

            2
        )
})

print("\n===== FINAL CORRECTED CELL 43K.7B SUMMARY =====")

print(

    json.dumps(

        summary43K7B,

        indent=2,

        default=str
    )
)

print("\nOriginal allocation controls: PASS")
print("Historical portfolio constraints: PASS")
print("Portfolio prefix invariance: PASS")
print("Corrected source saved: PASS")
print("Original research integrity: PASS")
print("Automatic checkpoint: AWAITING POST-EXECUTION")
print("Next research stage: 43K.7C")
print("Broker orders submitted: 0")
print("CELL 43K.7B: COMPLETE")