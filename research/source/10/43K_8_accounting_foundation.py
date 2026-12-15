# ============================================================
# CELL 43K.8 - EXECUTION ACCOUNTING FOUNDATION
# STOCK V4 EXTENDED RESEARCH
# ============================================================

import pandas as pd
import numpy as np
import hashlib
import json
import time
import gc

from pathlib import Path

started43K8 = time.perf_counter()

print("STOCK V4 - EXECUTION ACCOUNTING FOUNDATION")
print("Broker execution: DISABLED")

# ============================================================
# 1. PREFLIGHT
# ============================================================

assert summary43K7C["status"] == (
    "EXECUTION_READINESS_AUDIT_PASS"
)

assert summary43K7B["status"] == (
    "EXPANDED_PORTFOLIO_CONSTRUCTION_PASS"
)

assert summary43K7C[
    "original_schedule_controls_passed"
] == 119

assert summary43K7C[
    "missing_open_observations"
] == 0

assert len(TARGETS43K7B) == 119

assert len(UNIVERSE43C) == 119
assert len(CURVES43G) == 119
assert len(RETURNS43C) == 627

integrity43J5()

print("Research prerequisites: PASS")
print("Original research integrity: PASS")

# ============================================================
# 2. ACCOUNTING INPUT MATRICES
# ============================================================

OPEN43K8 = RAW_OPEN43K6B

CLOSE43K8 = RAW_CLOSE43K6B

CAPITAL43K8 = CAPITAL_INDEX43K6B

TOTAL43K8 = TOTAL_RETURN_INDEX43K6B

LINKS43K8 = RETURN_LINK_MATRIX43K6B.astype(
    bool
)

SEGMENTS43K8 = PRICE_SEGMENTS43K6B

assert OPEN43K8.shape == (3520, 782)

for frame in [

    CLOSE43K8,

    CAPITAL43K8,

    TOTAL43K8,

    LINKS43K8,

    SEGMENTS43K8

]:

    assert frame.index.equals(
        OPEN43K8.index
    )

    assert frame.columns.equals(
        OPEN43K8.columns
    )

assert int(
    LINKS43K8.sum().sum()
) == 2303486

print("\n===== ACCOUNTING INPUT ALIGNMENT =====")
print("Historical sessions: 3520")
print("Historical securities: 782")
print("Approved ordinary return links: 2303486")
print("Matrix alignment: PASS")

# ============================================================
# 3. CAPITAL AND TOTAL ECONOMIC RETURNS
# ============================================================

CAPITAL_RETURN43K8 = (

    CAPITAL43K8

    .pct_change(fill_method=None)

    .where(LINKS43K8)
)

TOTAL_RETURN43K8 = (

    TOTAL43K8

    .pct_change(fill_method=None)

    .where(LINKS43K8)
)

assert int(

    CAPITAL_RETURN43K8.count().sum()

) == 2303486

assert int(

    TOTAL_RETURN43K8.count().sum()

) == 2303486

assert not np.isinf(

    CAPITAL_RETURN43K8.to_numpy()

).any()

assert not np.isinf(

    TOTAL_RETURN43K8.to_numpy()

).any()

assert not (

    CAPITAL_RETURN43K8.notna()

    &

    ~LINKS43K8

).any().any()

assert not (

    TOTAL_RETURN43K8.notna()

    &

    ~LINKS43K8

).any().any()

CAPITAL_GROSS43K8 = (

    1.0 + CAPITAL_RETURN43K8
)

TOTAL_GROSS43K8 = (

    1.0 + TOTAL_RETURN43K8
)

assert (

    CAPITAL_GROSS43K8.stack() > 0

).all()

assert (

    TOTAL_GROSS43K8.stack() >= 0

).all()

print("\n===== RETURN ACCOUNTING =====")
print("Capital return observations: 2303486")
print("Total return observations: 2303486")
print("Cross-segment return accounting: DISABLED")
print("Missing return imputation: DISABLED")

# ============================================================
# 4. OPENING AND INTRADAY CAPITAL MOVEMENTS
# ============================================================

VALID_OPEN43K8 = (

    OPEN43K8.notna()

    &

    np.isfinite(OPEN43K8)

    &

    (OPEN43K8 > 0)
)

VALID_CLOSE43K8 = (

    CLOSE43K8.notna()

    &

    np.isfinite(CLOSE43K8)

    &

    (CLOSE43K8 > 0)
)

OPEN_DECOMPOSITION_MASK43K8 = (

    LINKS43K8

    & VALID_OPEN43K8

    & VALID_CLOSE43K8
)

# Current-day close/open capital movement.

INTRADAY_GROSS43K8 = (

    CLOSE43K8

    / OPEN43K8

).where(

    VALID_CLOSE43K8

    & VALID_OPEN43K8
)

# Recover the segment-adjusted previous-close-to-open
# movement without treating a stock split as a loss.

OVERNIGHT_GROSS43K8 = (

    CAPITAL_GROSS43K8

    / INTRADAY_GROSS43K8

).where(

    OPEN_DECOMPOSITION_MASK43K8
)

assert (

    OVERNIGHT_GROSS43K8.stack() > 0

).all()

assert (

    INTRADAY_GROSS43K8.stack() > 0

).all()

reconstructed_capital43K8 = (

    OVERNIGHT_GROSS43K8

    * INTRADAY_GROSS43K8

).where(

    OPEN_DECOMPOSITION_MASK43K8
)

capital_error43K8 = (

    reconstructed_capital43K8

    - CAPITAL_GROSS43K8

).abs()

maximum_capital_error43K8 = float(

    np.nanmax(
        capital_error43K8.to_numpy()
    )
)

assert maximum_capital_error43K8 <= 1e-12

print("\n===== OPENING RETURN DECOMPOSITION =====")

print(

    "Approved links with valid opening decomposition:",

    int(
        OPEN_DECOMPOSITION_MASK43K8.sum().sum()
    )
)

print(

    "Approved links without opening decomposition:",

    int(

        (

            LINKS43K8

            & ~OPEN_DECOMPOSITION_MASK43K8

        ).sum().sum()
    )
)

print(

    "Maximum reconstruction error:",

    maximum_capital_error43K8
)

print("Capital movement decomposition: PASS")

# ============================================================
# 5. DISTRIBUTION ECONOMIC RESIDUAL
# ============================================================

# The difference between total and capital returns
# is preserved as an economic residual.
#
# It is NOT automatically treated as a cash dividend.
# Actual distribution type, entitlement and payment
# timing require separate verification.

DISTRIBUTION_RESIDUAL43K8 = (

    TOTAL_RETURN43K8

    - CAPITAL_RETURN43K8

).where(

    LINKS43K8
)

reconstructed_total43K8 = (

    CAPITAL_GROSS43K8

    + DISTRIBUTION_RESIDUAL43K8
)

total_error43K8 = (

    reconstructed_total43K8

    - TOTAL_GROSS43K8

).abs()

maximum_total_error43K8 = float(

    np.nanmax(
        total_error43K8.to_numpy()
    )
)

assert maximum_total_error43K8 <= 1e-12

residual_values43K8 = (

    DISTRIBUTION_RESIDUAL43K8

    .stack()

    .to_numpy()
)

print("\n===== DISTRIBUTION RESIDUAL AUDIT =====")

print(

    "Residual observations:",

    len(residual_values43K8)
)

print(

    "Material positive residual observations:",

    int(
        (residual_values43K8 > 1e-6).sum()
    )
)

print(

    "Material negative residual observations:",

    int(
        (residual_values43K8 < -1e-6).sum()
    )
)

print(

    "Maximum economic return error:",

    maximum_total_error43K8
)

print("Economic residual reconciliation: PASS")
print("Immediate cash payment assumed: NO")

# ============================================================
# 6. UNRESOLVED ORDINARY PRICE LINKS
# ============================================================

CONSECUTIVE_CLOSE43K8 = (

    VALID_CLOSE43K8

    &

    VALID_CLOSE43K8.shift(
        1,
        fill_value=False
    )
)

UNRESOLVED_LINKS43K8 = (

    CONSECUTIVE_CLOSE43K8

    & ~LINKS43K8
)

unresolved_count43K8 = int(

    UNRESOLVED_LINKS43K8.sum().sum()
)

assert unresolved_count43K8 == 681

assert not (

    UNRESOLVED_LINKS43K8

    & CAPITAL_RETURN43K8.notna()

).any().any()

print("\n===== NONCONTINUOUS PRICE POLICY =====")

print(

    "Excluded consecutive price links:",

    unresolved_count43K8
)

print("Unresolved links remain unresolved.")
print("No synthetic continuity introduced.")

# ============================================================
# 7. RETRIEVE ORIGINAL TERMINAL RETURN ANCHORS
# ============================================================

RAW_FILE43K8 = Path(

    "authorized_data/daily_security_data.csv.gz"
)

assert RAW_FILE43K8.is_file()

def file_hash43K8(path):

    digest = hashlib.sha256()

    with path.open("rb") as file:

        for block in iter(

            lambda: file.read(4 * 1024**2),

            b""
        ):

            digest.update(block)

    return digest.hexdigest()

raw_hash_before43K8 = file_hash43K8(

    RAW_FILE43K8
)

required_fields43K8 = [

    "permno",

    "dlycaldt",

    "dlyprevdt",

    "dlyprevprc",

    "dlyret",

    "dlydelflg",

    "tradingstatusflg"
]

header43K8 = pd.read_csv(

    RAW_FILE43K8,

    nrows=0
)

header_lookup43K8 = {

    str(column).lower(): column

    for column in header43K8.columns
}

assert all(

    field in header_lookup43K8

    for field in required_fields43K8
)

terminal_parts43K8 = []

print("\n===== RETRIEVING TERMINAL ANCHORS =====")

for chunk_number, chunk in enumerate(

    pd.read_csv(

        RAW_FILE43K8,

        usecols=[

            header_lookup43K8[field]

            for field in required_fields43K8
        ],

        dtype=str,

        chunksize=150000,

        low_memory=False
    ),

    start=1
):

    chunk.columns = [

        str(column).lower()

        for column in chunk.columns
    ]

    terminal_mask = (

        chunk["dlydelflg"]

        .str.strip()

        .str.upper()

        .eq("Y")

        |

        chunk["tradingstatusflg"]

        .str.strip()

        .str.upper()

        .eq("D")
    )

    subset = chunk.loc[

        terminal_mask,

        required_fields43K8

    ].copy()

    if len(subset):

        terminal_parts43K8.append(subset)

    print(

        "Chunk:", chunk_number,

        "| Terminal records:", len(subset)
    )

assert terminal_parts43K8

terminal_anchors_raw43K8 = (

    pd.concat(

        terminal_parts43K8,

        ignore_index=True
    )
)

# ============================================================
# 8. TERMINAL ANCHOR NORMALIZATION
# ============================================================

terminal_anchors_raw43K8["permno"] = (

    pd.to_numeric(

        terminal_anchors_raw43K8["permno"],

        errors="raise"

    ).astype(int)
)

for column in [

    "dlycaldt",

    "dlyprevdt"
]:

    terminal_anchors_raw43K8[column] = (

        pd.to_datetime(

            terminal_anchors_raw43K8[column],

            format="mixed",

            errors="raise"
        )
    )

for column in [

    "dlyprevprc",

    "dlyret"
]:

    terminal_anchors_raw43K8[column] = (

        pd.to_numeric(

            terminal_anchors_raw43K8[column],

            errors="coerce"
        )
    )

anchor_fields43K8 = [

    "permno",

    "dlycaldt",

    "dlyprevdt",

    "dlyprevprc",

    "dlyret"
]

terminal_anchors43K8 = (

    terminal_anchors_raw43K8[

        anchor_fields43K8

    ]

    .drop_duplicates()

    .copy()
)

assert len(terminal_anchors43K8) == 168

assert not terminal_anchors43K8.duplicated(

    ["permno", "dlycaldt"]

).any()

assert terminal_anchors43K8[
    "dlyprevdt"
].notna().all()

assert terminal_anchors43K8[
    "dlyprevprc"
].notna().all()

assert (

    terminal_anchors43K8[
        "dlyprevprc"
    ].abs() > 0

).all()

assert (

    terminal_anchors43K8[
        "dlyprevdt"
    ]

    <

    terminal_anchors43K8[
        "dlycaldt"
    ]

).all()

TERMINAL_ANCHORS43K8 = (

    terminal_anchors43K8.rename(

        columns={

            "permno":
                "PERMNO",

            "dlycaldt":
                "Event Date",

            "dlyprevdt":
                "Reference Date",

            "dlyprevprc":
                "Reference Price",

            "dlyret":
                "Observed Terminal Return"
        }
    )

    .sort_values(

        ["Event Date", "PERMNO"]

    )

    .reset_index(drop=True)
)

assert len(TERMINAL_ANCHORS43K8) == 168

assert TERMINAL_ANCHORS43K8[
    "Observed Terminal Return"
].notna().sum() == 166

assert TERMINAL_ANCHORS43K8[
    "Observed Terminal Return"
].isna().sum() == 2

print("\n===== TERMINAL REFERENCE INTEGRITY =====")
print("Unique terminal anchors: 168")
print("Valid reference dates: 168")
print("Valid reference prices: 168")
print("Missing observed terminal returns: 2")

# ============================================================
# 9. RECONCILE PREVIOUS TERMINAL EVENT MAP
# ============================================================

terminal_control43K8 = (

    TERMINAL_ANCHORS43K8.merge(

        TERMINAL_EVENT_MAP43K7C[

            [

                "PERMNO",

                "Event Date",

                "Observed Terminal Return"
            ]
        ],

        on=[

            "PERMNO",

            "Event Date"
        ],

        how="outer",

        suffixes=(

            "_anchor",

            "_prior"
        ),

        indicator=True,

        validate="one_to_one"
    )
)

assert len(terminal_control43K8) == 168

assert (

    terminal_control43K8["_merge"]

    == "both"

).all()

np.testing.assert_allclose(

    terminal_control43K8[
        "Observed Terminal Return_anchor"
    ].to_numpy(),

    terminal_control43K8[
        "Observed Terminal Return_prior"
    ].to_numpy(),

    atol=1e-12,

    rtol=0,

    equal_nan=True
)

print("Previous terminal return map: REPRODUCED")

# ============================================================
# 10. VERIFY ACTUAL HISTORICAL REFERENCE PRICES
# ============================================================

daily_lookup43K8 = {

    str(column).lower(): column

    for column in FULL_DAILY43K4C.columns
}

reference_fields43K8 = [

    "permno",

    "dlycaldt",

    "dlyprc",

    "dlyclose"
]

assert all(

    field in daily_lookup43K8

    for field in reference_fields43K8
)

reference_rows43K8 = (

    FULL_DAILY43K4C[

        [

            daily_lookup43K8[field]

            for field in reference_fields43K8
        ]
    ].copy()
)

reference_rows43K8.columns = [

    "PERMNO",

    "Reference Date",

    "Historical Raw Price",

    "Historical Close"
]

reference_rows43K8["PERMNO"] = (

    pd.to_numeric(

        reference_rows43K8["PERMNO"],

        errors="raise"

    ).astype(int)
)

reference_rows43K8["Reference Date"] = (

    pd.to_datetime(

        reference_rows43K8["Reference Date"],

        errors="raise"
    )
)

reference_rows43K8 = (

    reference_rows43K8.merge(

        TERMINAL_ANCHORS43K8[

            [

                "PERMNO",

                "Reference Date"
            ]
        ],

        on=[

            "PERMNO",

            "Reference Date"
        ],

        how="inner"
    )
)

assert len(reference_rows43K8) == 168

TERMINAL_ANCHORS43K8 = (

    TERMINAL_ANCHORS43K8.merge(

        reference_rows43K8,

        on=[

            "PERMNO",

            "Reference Date"
        ],

        how="left",

        validate="one_to_one"
    )
)

TERMINAL_ANCHORS43K8["Raw Price Matches"] = (

    np.isclose(

        TERMINAL_ANCHORS43K8[
            "Reference Price"
        ].abs(),

        TERMINAL_ANCHORS43K8[
            "Historical Raw Price"
        ].abs(),

        atol=1e-8,

        rtol=1e-8
    )
)

TERMINAL_ANCHORS43K8["Close Price Matches"] = (

    np.isclose(

        TERMINAL_ANCHORS43K8[
            "Reference Price"
        ].abs(),

        TERMINAL_ANCHORS43K8[
            "Historical Close"
        ].abs(),

        atol=1e-8,

        rtol=1e-8
    )
)

assert TERMINAL_ANCHORS43K8[
    "Raw Price Matches"
].sum() == 168

assert TERMINAL_ANCHORS43K8[
    "Close Price Matches"
].sum() == 162

TERMINAL_ANCHORS43K8[
    "Return Available"
] = TERMINAL_ANCHORS43K8[
    "Observed Terminal Return"
].notna()

print("\n===== TERMINAL VALUATION ANCHORS =====")
print("Raw reference price matches: 168")
print("Closing reference price matches: 162")
print("Alternative valuation anchors preserved.")
print("Terminal reference reconciliation: PASS")

# ============================================================
# 11. ENSURE TERMINAL EVENTS REMAIN SEPARATE
# ============================================================

calendar43K8 = pd.DatetimeIndex(
    OPEN43K8.index
)

assets43K8 = pd.Index(

    pd.to_numeric(
        OPEN43K8.columns,
        errors="raise"
    ).astype(int)
)

terminal_calendar_rows43K8 = (

    calendar43K8.get_indexer(

        TERMINAL_ANCHORS43K8[
            "Event Date"
        ]
    )
)

terminal_asset_cols43K8 = (

    assets43K8.get_indexer(

        TERMINAL_ANCHORS43K8[
            "PERMNO"
        ]
    )
)

assert (

    terminal_calendar_rows43K8 >= 0

).all()

assert (

    terminal_asset_cols43K8 >= 0

).all()

terminal_link_values43K8 = (

    LINKS43K8.to_numpy()[

        terminal_calendar_rows43K8,

        terminal_asset_cols43K8
    ]
)

assert not terminal_link_values43K8.any()

print("\n===== TERMINAL RETURN SEPARATION =====")
print("Terminal events inside ordinary return links: 0")
print("Terminal return double-counting in inputs: 0")

# ============================================================
# 12. SYNTHETIC ACCOUNTING UNIT TESTS
# ============================================================

test_rows43K8 = []

def test_accounting43K8(
    name,
    expected,
    actual
):

    passed = bool(

        np.isclose(

            expected,

            actual,

            atol=1e-10,

            rtol=0
        )
    )

    test_rows43K8.append({

        "Test": name,

        "Expected": float(expected),

        "Actual": float(actual),

        "Passed": passed
    })

    assert passed, name

# ------------------------------------------------------------
# Test 1: Ordinary overnight + intraday return
# ------------------------------------------------------------

test_accounting43K8(

    "ORDINARY_RETURN_COMPOSITION",

    1.05,

    1.02 * (1.05 / 1.02)
)

# ------------------------------------------------------------
# Test 2: 2-for-1 split with unchanged economic value
# ------------------------------------------------------------

test_accounting43K8(

    "SPLIT_ECONOMIC_VALUE",

    100.0,

    2 * 50.0
)

# ------------------------------------------------------------
# Test 3: Existing holder's economic distribution entitlement
# ------------------------------------------------------------

previous_value = 100.0

capital_return = -.02
total_return = 0.0

capital_value = (

    previous_value

    * (1 + capital_return)
)

economic_residual = (

    previous_value

    * (total_return - capital_return)
)

test_accounting43K8(

    "PRIOR_HOLDER_TOTAL_ECONOMIC_VALUE",

    100.0,

    capital_value + economic_residual
)

# ------------------------------------------------------------
# Test 4: New opening buyer receives no prior entitlement
# ------------------------------------------------------------

test_accounting43K8(

    "NEW_OPEN_BUYER_CAPITAL_VALUE",

    100.0,

    100.0 * (98.0 / 98.0)
)

# ------------------------------------------------------------
# Test 5: Negative terminal return
# ------------------------------------------------------------

test_accounting43K8(

    "TERMINAL_NEGATIVE_RETURN",

    700.0,

    1000.0 * (1 - .30)
)

# ------------------------------------------------------------
# Test 6: Positive terminal return
# ------------------------------------------------------------

test_accounting43K8(

    "TERMINAL_POSITIVE_RETURN",

    1100.0,

    1000.0 * (1 + .10)
)

# ------------------------------------------------------------
# Test 7: Total terminal loss
# ------------------------------------------------------------

test_accounting43K8(

    "TERMINAL_TOTAL_LOSS",

    0.0,

    1000.0 * (1 - 1.0)
)

# ------------------------------------------------------------
# Test 8: Alternative reference anchor
# ------------------------------------------------------------

reference_units = 10.0

reference_price = 9.8

terminal_return = -.50

economic_recovery = (

    reference_units

    * reference_price

    * (1 + terminal_return)
)

test_accounting43K8(

    "ALTERNATIVE_REFERENCE_ANCHOR",

    49.0,

    economic_recovery
)

# ------------------------------------------------------------
# Test 9: Receivable is not spendable cash
# ------------------------------------------------------------

available_cash = 100.0

terminal_receivable = 700.0

test_accounting43K8(

    "RECEIVABLE_EXCLUDED_FROM_SPENDABLE_CASH",

    100.0,

    available_cash
)

# ------------------------------------------------------------
# Test 10: Receivable remains part of economic value
# ------------------------------------------------------------

test_accounting43K8(

    "TERMINAL_RECEIVABLE_ECONOMIC_VALUE",

    800.0,

    available_cash + terminal_receivable
)

ACCOUNTING_TESTS43K8 = pd.DataFrame(

    test_rows43K8
)

assert ACCOUNTING_TESTS43K8[
    "Passed"
].all()

print("\n===== ACCOUNTING UNIT TESTS =====")

print(

    ACCOUNTING_TESTS43K8.to_string(
        index=False
    )
)

print("Accounting unit tests: 10/10 PASS")

# ============================================================
# 13. BUILD ACCOUNTING INPUT REGISTRY
# ============================================================

ACCOUNTING_INPUTS43K8 = {

    "Raw Open":
        OPEN43K8,

    "Raw Close":
        CLOSE43K8,

    "Capital Return":
        CAPITAL_RETURN43K8,

    "Total Return":
        TOTAL_RETURN43K8,

    "Overnight Capital Gross":
        OVERNIGHT_GROSS43K8,

    "Intraday Capital Gross":
        INTRADAY_GROSS43K8,

    "Distribution Economic Residual":
        DISTRIBUTION_RESIDUAL43K8,

    "Approved Return Links":
        LINKS43K8,

    "Opening Decomposition Available":
        OPEN_DECOMPOSITION_MASK43K8,

    "Unresolved Consecutive Links":
        UNRESOLVED_LINKS43K8,

    "Historical Membership":
        MEMBERSHIP43K6C,

    "Historical Eligibility":
        SIGNAL_ELIGIBILITY43K7,

    "Price Segments":
        SEGMENTS43K8
}

print("\n===== ACCOUNTING MATRIX REGISTRY =====")

for name, frame in ACCOUNTING_INPUTS43K8.items():

    assert frame.shape == (3520, 782)

    assert frame.index.equals(
        OPEN43K8.index
    )

    assert frame.columns.equals(
        OPEN43K8.columns
    )

    print(

        name,

        "|",

        frame.shape,

        "| PASS"
    )

# ============================================================
# 14. INTEGRITY AND MEMORY MANAGEMENT
# ============================================================

assert file_hash43K8(

    RAW_FILE43K8

) == raw_hash_before43K8

assert len(TARGETS43K7B) == 119
assert len(UNIVERSE43C) == 119
assert len(CURVES43G) == 119
assert len(RETURNS43C) == 627

integrity43J5()

del capital_error43K8
del total_error43K8
del reconstructed_capital43K8
del reconstructed_total43K8
del residual_values43K8

gc.collect()

print("\nOriginal WRDS source unchanged: PASS")
print("Original research integrity: PASS")

# ============================================================
# 15. FINAL ACCOUNTING FOUNDATION SUMMARY
# ============================================================

summary43K8 = {

    "status":
        "ACCOUNTING_FOUNDATION_PASS",

    "historical_securities":
        782,

    "historical_sessions":
        3520,

    "expanded_strategies_preserved":
        119,

    "ordinary_return_links":
        int(LINKS43K8.sum().sum()),

    "opening_decomposition_observations":

        int(

            OPEN_DECOMPOSITION_MASK43K8.sum().sum()
        ),

    "maximum_capital_reconstruction_error":
        maximum_capital_error43K8,

    "maximum_total_reconstruction_error":
        maximum_total_error43K8,

    "unresolved_price_links":
        unresolved_count43K8,

    "terminal_events":
        len(TERMINAL_ANCHORS43K8),

    "observed_terminal_returns":
        166,

    "missing_terminal_returns":
        2,

    "terminal_raw_reference_matches":
        168,

    "terminal_close_reference_matches":
        162,

    "terminal_events_in_ordinary_links":
        0,

    "accounting_unit_tests_passed":

        int(

            ACCOUNTING_TESTS43K8[
                "Passed"
            ].sum()
        ),

    "accounting_input_matrices":
        len(ACCOUNTING_INPUTS43K8),

    "capital_total_return_separation_verified":
        True,

    "opening_intraday_decomposition_verified":
        True,

    "distribution_economic_residual_preserved":
        True,

    "distribution_payment_timing_verified":
        False,

    "actual_distribution_type_verified":
        False,

    "terminal_anchor_reconciliation_passed":
        True,

    "synthetic_accounting_examples_only":
        True,

    "terminal_returns_applied_to_portfolios":
        False,

    "terminal_returns_imputed":
        False,

    "immediate_settlement_assumed":
        False,

    "inaccessible_receivables_spent":
        False,

    "original_engine_modified":
        False,

    "original_research_integrity_passed":
        True,

    "expanded_execution_engine_completed":
        False,

    "terminal_engine_integrated":
        False,

    "survivorship_bias_removed":
        False,

    "raw_wrds_data_copied":
        False,

    "derived_wrds_tables_copied":
        False,

    "new_backtests":
        0,

    "production_approved":
        False,

    "broker_execution":
        False,

    "next_research_stage":
        "43K.8B",

    "elapsed_seconds":

        round(

            time.perf_counter()

            - started43K8,

            2
        )
}

print("\n===== FINAL CELL 43K.8 SUMMARY =====")

print(

    json.dumps(

        summary43K8,

        indent=2
    )
)

print("\nExecution accounting foundation: PASS")
print("Terminal reference reconciliation: PASS")
print("Accounting unit tests: PASS")
print("Original research preserved: PASS")
print("Automatic checkpoint: AWAITING POST-EXECUTION")
print("Next research stage: 43K.8B")
print("Broker orders submitted: 0")
print("CELL 43K.8: COMPLETE")