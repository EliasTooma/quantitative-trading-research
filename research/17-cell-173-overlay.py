# ============================================================
# STOCK V4 - HISTORICAL CASH INTEREST SENSITIVITY
# CELL 43K.8J.1
# ============================================================

import pandas as pd
import numpy as np
import hashlib
import json
import time

from pathlib import Path
from datetime import datetime, timezone


def run_cash_sensitivity43K8J1():

    started = time.perf_counter()

    print("STOCK V4 - HISTORICAL CASH INTEREST SENSITIVITY")
    print("Broker execution: DISABLED")

    # ========================================================
    # 1. PREFLIGHT
    # ========================================================

    integrity43J5()

    assert summary43K8J0["status"] == (
        "CASH_RATE_DISCOVERY_COMPLETE"
    )

    assert len(COMBINED_CURVES43K8G) == 595
    assert len(FULL_METRICS43K8G) == 595
    assert len(COMBINED_ALLOCATION_RESULTS43K8I5) == 96

    capital = 5000.0

    dates = pd.DatetimeIndex(
        ENGINE_INPUTS43K8B["dates"]
    )

    assert len(dates) == 2766
    assert dates.is_unique
    assert dates.is_monotonic_increasing

    print("Research prerequisites: PASS")
    print("Original research integrity: PASS")

    # ========================================================
    # 2. CASH RATE SOURCE VERIFICATION
    # ========================================================

    rate_path = Path(
        "./research_inputs/"
        "Complete_Research/stock_v4/results/"
        "extended_research/expanded_universe/"
        "cash_management/daily_cash_rates.parquet"
    )

    expected_hash = (
        "259145867b8b954a5f394f0a2e02c9b5"
        "33c279332057bf76dec82a6330d8af51"
    )

    assert rate_path.is_file()

    actual_hash = hashlib.sha256(
        rate_path.read_bytes()
    ).hexdigest()

    assert actual_hash == expected_hash

    raw = pd.read_parquet(rate_path)

    assert len(raw) == 4383

    print("\n===== CASH RATE SOURCE =====")

    print("Filename:", rate_path.name)
    print("Rows:", len(raw))
    print("SHA256: PASS")
    print("Index type:", type(raw.index).__name__)
    print("Columns:", raw.columns.tolist())

    if isinstance(raw.index, pd.RangeIndex):

        raise ValueError(
            "Saved rate file has no usable date index."
        )

    rates = raw.copy()

    rates.index = pd.DatetimeIndex(
        pd.to_datetime(
            rates.index,
            errors="raise"
        )
    )

    if rates.index.tz is not None:

        rates.index = rates.index.tz_localize(None)

    rates.index = rates.index.normalize()

    rates = rates.sort_index()

    assert rates.index.is_unique
    assert not rates.index.hasnans

    print("First available date:", rates.index.min())
    print("Last available date:", rates.index.max())

    # ========================================================
    # 3. POLICY UNIT VALIDATION
    # ========================================================

    required_columns = [

        "CASH_ZERO",

        "CASH_FIXED_2",

        "CASH_FIXED_4",

        "CASH_FIXED_5",

        "TREASURY_50",

        "TREASURY_75",

        "TREASURY_100",

        "TREASURY_NET25"
    ]

    assert set(required_columns).issubset(
        rates.columns
    )

    rates = rates[required_columns].apply(
        pd.to_numeric,
        errors="raise"
    )

    print("\n===== RAW RATE STATISTICS =====")

    print(
        rates.describe()
        .T
        .round(8)
        .to_string()
    )

    print("\nMissing observations:")

    print(
        rates.isna().sum().to_string()
    )

    for column, expected in {

        "CASH_ZERO": 0.00,

        "CASH_FIXED_2": 0.02,

        "CASH_FIXED_4": 0.04,

        "CASH_FIXED_5": 0.05

    }.items():

        valid = rates[column].dropna()

        assert len(valid) > 0

        np.testing.assert_allclose(

            valid.to_numpy(dtype=float),

            expected,

            atol=1e-12,

            rtol=0
        )

    print("\nFixed rate decimal encoding: PASS")

    treasury = rates["TREASURY_100"]

    for column, multiplier in [

        ("TREASURY_50", 0.50),

        ("TREASURY_75", 0.75)
    ]:

        valid = (
            treasury.notna()
            & rates[column].notna()
        )

        assert valid.any()

        np.testing.assert_allclose(

            rates.loc[valid, column].to_numpy(),

            (
                treasury.loc[valid] * multiplier
            ).to_numpy(),

            atol=1e-10,

            rtol=1e-10
        )

    print("Treasury percentage policies: PASS")

    expected_net25 = (
        treasury - 0.0025
    ).clip(lower=0)

    valid_net25 = (
        expected_net25.notna()
        & rates["TREASURY_NET25"].notna()
    )

    assert valid_net25.any()

    net25_error = float(

        (
            rates.loc[valid_net25, "TREASURY_NET25"]
            - expected_net25.loc[valid_net25]
        ).abs().max()
    )

    print(
        "NET25 maximum formula difference:",
        net25_error
    )

    if net25_error > 1e-9:

        raise ValueError(
            "NET25 formula differs from expected policy. "
            "No historical cash results produced."
        )

    print("Treasury minus 25 bps: PASS")

    rates["TREASURY_NET50"] = (
        treasury - 0.005
    ).clip(lower=0)

    print("Additional Treasury NET50 policy: CREATED")

    assert treasury.dropna().between(
        -0.05, 0.30
    ).all()

    print("\n===== ANNUAL TREASURY RATE SUMMARY =====")

    annual_rates = (
        rates["TREASURY_100"]
        .groupby(rates.index.year)
        .agg(["count", "min", "mean", "median", "max"])
    )

    for col in ["min", "mean", "median", "max"]:

        annual_rates[col] *= 100

    print(
        annual_rates.round(5).to_string()
    )

    # ========================================================
    # 4. CONSERVATIVE RATE TIMING
    # ========================================================

    # Interest from one closing balance to the next.
    # Use a rate dated strictly before the prior session.
    # No interest before the first portfolio close.
    # No backward filling from future observations.

    observation_dates = dates[:-1]

    rate_positions = rates.index.searchsorted(
        observation_dates,
        side="left"
    ) - 1

    if np.any(rate_positions < 0):

        raise ValueError(
            "Insufficient historical rate observations."
        )

    source_dates = rates.index[
        rate_positions
    ]

    assert (
        source_dates < observation_dates
    ).all()

    aligned_rates = rates.iloc[
        rate_positions
    ].copy()

    aligned_rates.index = dates[1:]

    if aligned_rates.isna().any().any():

        raise ValueError(
            "Missing historical rates in accrual window."
        )

    assert np.isfinite(
        aligned_rates.to_numpy(dtype=float)
    ).all()

    stale_days = (
        observation_dates - source_dates
    ).days.to_numpy()

    if stale_days.max() > 10:

        raise ValueError(
            "Unexpected stale cash rate observation. "
            "Review source dates."
        )

    day_gaps = (
        dates[1:] - dates[:-1]
    ).days.to_numpy(dtype=float)

    assert np.all(day_gaps >= 1)
    assert np.all(day_gaps <= 7)

    print("\n===== CASH ACCRUAL TIMING =====")

    print("Execution sessions:", len(dates))
    print("Accrual intervals:", len(day_gaps))
    print("Calendar days:", int(day_gaps.sum()))

    print(
        "Maximum rate observation lag:",
        int(stale_days.max()),
        "calendar days"
    )

    print(
        "Maximum accrual interval:",
        int(day_gaps.max()),
        "calendar days"
    )

    print("Strict prior rate observation: PASS")
    print("Future rate backfill: DISABLED")
    print("Calendar day convention: ACT/365")
    print("Original publication vintage: UNVERIFIED")

    print(
        "\nHistorical rate sample:"
    )

    print(
        aligned_rates[
            [
                "TREASURY_100",
                "TREASURY_75",
                "TREASURY_NET25",
                "TREASURY_NET50"
            ]
        ].head(5).to_string()
    )

    # ========================================================
    # 5. DAILY CASH INTEREST FACTORS
    # ========================================================

    policies = aligned_rates.columns.tolist()

    factors = {}

    for policy in policies:

        rate = aligned_rates[
            policy
        ].to_numpy(dtype=float)

        factor = np.zeros(
            len(dates),
            dtype=float
        )

        factor[1:] = (
            rate * day_gaps / 365.0
        )

        assert np.isfinite(factor).all()
        assert np.all(factor > -1)

        factors[policy] = factor

    assert len(factors) == 9

    print("\nCash policies constructed:", len(factors))

    # ========================================================
    # 6. PURE CASH ACCOUNT CONTROLS
    # ========================================================

    print("\n===== PURE CASH ACCOUNT CONTROLS =====")

    cash_controls = []

    for policy, factor in factors.items():

        balance = capital

        for daily_factor in factor[1:]:

            balance += balance * daily_factor

        independently_compounded = (
            capital * np.prod(1 + factor)
        )

        np.testing.assert_allclose(

            balance,

            independently_compounded,

            atol=1e-7,

            rtol=1e-10
        )

        annual = (
            (balance / capital)
            ** (252 / len(dates))
            - 1
        ) * 100

        cash_controls.append({

            "Policy": policy,

            "Initial Cash": capital,

            "Final Cash": float(balance),

            "Interest Earned": float(
                balance - capital
            ),

            "Annualized Return %": float(annual)
        })

    pure_cash = pd.DataFrame(cash_controls)

    print(
        pure_cash.round(6).to_string(index=False)
    )

    assert np.allclose(
        factors["CASH_ZERO"],
        0.0
    )

    zero_balance = pure_cash.loc[
        pure_cash["Policy"] == "CASH_ZERO",
        "Final Cash"
    ].iloc[0]

    assert zero_balance == capital

    print("Pure cash controls: PASS")

    # ========================================================
    # 7. HISTORICAL PORTFOLIO MATRICES
    # ========================================================

    print("\n===== HISTORICAL PORTFOLIO INPUTS =====")

    keys = sorted(COMBINED_CURVES43K8G)

    assert len(keys) == 595
    assert len(set(keys)) == 595

    equity_matrix = np.empty(
        (len(dates), len(keys)),
        dtype=np.float64
    )

    cash_matrix = np.empty_like(
        equity_matrix
    )

    for j, key in enumerate(keys):

        curve = COMBINED_CURVES43K8G[key]

        assert curve.index.equals(dates)

        equity = curve["Equity"].to_numpy(
            dtype=float
        )

        cash_balance = curve["Cash"].to_numpy(
            dtype=float
        )

        invested = curve["Invested"].to_numpy(
            dtype=float
        )

        receivables = curve[
            "Total Receivables"
        ].to_numpy(dtype=float)

        assert np.isfinite(equity).all()
        assert np.isfinite(cash_balance).all()

        assert np.all(equity > 0)
        assert cash_balance.min() >= -1e-6

        np.testing.assert_allclose(

            equity,

            invested + cash_balance + receivables,

            atol=1e-6,

            rtol=1e-10
        )

        equity_matrix[:, j] = equity

        cash_matrix[:, j] = np.maximum(
            cash_balance,
            0.0
        )

    equity_fingerprint = hashlib.sha256(
        equity_matrix.tobytes()
    ).hexdigest()

    cash_fingerprint = hashlib.sha256(
        cash_matrix.tobytes()
    ).hexdigest()

    print("Equity matrix:", equity_matrix.shape)
    print("Cash matrix:", cash_matrix.shape)

    print("Portfolio accounting reconciliation: PASS")
    print("Receivables excluded from interest: YES")
    print("Stock positions preserved: YES")

    # ========================================================
    # 8. BENCHMARK REFERENCES
    # ========================================================

    original_metrics = (
        FULL_METRICS43K8G
        .set_index(["Strategy", "Frequency"])
    )

    assert original_metrics.index.is_unique

    original_metrics = original_metrics.reindex(
        pd.MultiIndex.from_tuples(
            keys,
            names=["Strategy", "Frequency"]
        )
    )

    assert not original_metrics[
        "Final Equity"
    ].isna().any()

    spy_values = (
        original_metrics["Annual Return %"]
        - original_metrics[
            "Annual Return vs SPY pp"
        ]
    )

    qqq_values = (
        original_metrics["Annual Return %"]
        - original_metrics[
            "Annual Return vs QQQ pp"
        ]
    )

    assert spy_values.max() - spy_values.min() < 1e-6

    assert qqq_values.max() - qqq_values.min() < 1e-6

    spy = float(spy_values.median())
    qqq = float(qqq_values.median())

    print("\n===== ORIGINAL BENCHMARKS =====")

    print("SPY annual return %:", round(spy, 6))
    print("QQQ annual return %:", round(qqq, 6))

    # ========================================================
    # 9. CASH INTEREST OVERLAY
    # ========================================================

    print("\n===== BEGIN CASH SENSITIVITY EVALUATIONS =====")

    rows = []

    baseline_annual = original_metrics[
        "Annual Return %"
    ].to_numpy(dtype=float)

    baseline_equity = original_metrics[
        "Final Equity"
    ].to_numpy(dtype=float)

    baseline_sharpe = original_metrics[
        "Sharpe (Zero RF)"
    ].to_numpy(dtype=float)

    for number, policy in enumerate(policies, 1):

        factor = factors[policy]

        reserve = np.zeros_like(
            equity_matrix
        )

        # Interest is earned only on prior closing cash
        # and previously accumulated interest.
        # No receivables or invested equity earns interest.

        for i in range(1, len(dates)):

            reserve[i] = (

                reserve[i - 1]

                + (

                    cash_matrix[i - 1]

                    + reserve[i - 1]

                ) * factor[i]
            )

        assert np.isfinite(reserve).all()

        adjusted = equity_matrix + reserve

        assert np.isfinite(adjusted).all()
        assert np.all(adjusted > 0)

        returns = np.empty_like(adjusted)

        returns[0] = (
            adjusted[0] / capital - 1
        )

        returns[1:] = (
            adjusted[1:]
            / adjusted[:-1]
            - 1
        )

        annual = (
            (adjusted[-1] / capital)
            ** (252 / len(dates))
            - 1
        ) * 100

        vol = returns.std(
            axis=0,
            ddof=1
        )

        sharpe = np.divide(

            returns.mean(axis=0) * np.sqrt(252),

            vol,

            out=np.full(len(keys), np.nan),

            where=vol > 0
        )

        # Sharpe using historical Treasury accrual
        # as a provisional excess-return reference.

        excess = (
            returns
            - factors["TREASURY_100"][:, None]
        )

        excess_vol = excess.std(
            axis=0,
            ddof=1
        )

        excess_sharpe = np.divide(

            excess.mean(axis=0) * np.sqrt(252),

            excess_vol,

            out=np.full(len(keys), np.nan),

            where=excess_vol > 0
        )

        peaks = np.maximum.accumulate(

            np.maximum(
                adjusted,
                capital
            ),

            axis=0
        )

        maximum_drawdown = (
            (adjusted / peaks - 1)
            .min(axis=0) * 100
        )

        if policy == "CASH_ZERO":

            np.testing.assert_allclose(

                adjusted,

                equity_matrix,

                rtol=0,

                atol=0
            )

            np.testing.assert_allclose(

                annual,

                baseline_annual,

                rtol=1e-9,

                atol=1e-7
            )

            np.testing.assert_allclose(

                adjusted[-1],

                baseline_equity,

                rtol=1e-9,

                atol=1e-7
            )

            np.testing.assert_allclose(

                sharpe,

                baseline_sharpe,

                rtol=1e-8,

                atol=1e-7
            )

            print("595 zero-interest controls: PASS")

        for j, (strategy, frequency) in enumerate(keys):

            rows.append({

                "Strategy": strategy,

                "Frequency": int(frequency),

                "Cash Policy": policy,

                "Annual Return %": float(
                    annual[j]
                ),

                "Original Annual Return %": float(
                    baseline_annual[j]
                ),

                "Annual Improvement PP": float(
                    annual[j] - baseline_annual[j]
                ),

                "Sharpe Zero RF": float(
                    sharpe[j]
                ),

                "Sharpe Treasury RF": float(
                    excess_sharpe[j]
                ),

                "Maximum Drawdown %": float(
                    maximum_drawdown[j]
                ),

                "Annual Volatility %": float(
                    vol[j] * np.sqrt(252)
                ),

                "Original Final Equity": float(
                    baseline_equity[j]
                ),

                "Final Equity": float(
                    adjusted[-1, j]
                ),

                "Interest Earned": float(
                    reserve[-1, j]
                ),

                "Original Mean Cash %": float(
                    np.mean(
                        cash_matrix[:, j]
                        / equity_matrix[:, j]
                    ) * 100
                ),

                "Beat SPY": bool(
                    annual[j] > spy
                ),

                "Beat QQQ": bool(
                    annual[j] > qqq
                )
            })

        print(
            f"[{number}/{len(policies)}]",
            policy,
            "| Portfolios:", len(keys),
            "| Median improvement PP:",
            round(
                float(
                    np.median(
                        annual - baseline_annual
                    )
                ),
                5
            ),
            "| Complete",
            flush=True
        )

        del reserve
        del adjusted
        del returns
        del excess
        del peaks

    # ========================================================
    # 10. RESULTS VALIDATION
    # ========================================================

    results = pd.DataFrame(rows)

    assert len(results) == 5355

    assert not results.duplicated(
        [
            "Strategy",
            "Frequency",
            "Cash Policy"
        ]
    ).any()

    assert (
        results.groupby(
            "Cash Policy"
        ).size() == 595
    ).all()

    assert (
        results.groupby(
            ["Strategy", "Frequency"]
        ).size() == 9
    ).all()

    assert hashlib.sha256(
        equity_matrix.tobytes()
    ).hexdigest() == equity_fingerprint

    assert hashlib.sha256(
        cash_matrix.tobytes()
    ).hexdigest() == cash_fingerprint

    # ========================================================
    # 11. CASH POLICY COMPARISONS
    # ========================================================

    aggregate = (

        results.groupby("Cash Policy")

        .agg(

            Portfolios=("Strategy", "size"),

            Median_Return=(
                "Annual Return %",
                "median"
            ),

            Highest_Return=(
                "Annual Return %",
                "max"
            ),

            Median_Improvement_PP=(
                "Annual Improvement PP",
                "median"
            ),

            Median_Interest=(
                "Interest Earned",
                "median"
            ),

            Highest_Interest=(
                "Interest Earned",
                "max"
            ),

            Median_Sharpe=(
                "Sharpe Zero RF",
                "median"
            ),

            Median_Excess_Sharpe=(
                "Sharpe Treasury RF",
                "median"
            ),

            Median_Drawdown=(
                "Maximum Drawdown %",
                "median"
            ),

            Beat_SPY=("Beat SPY", "sum"),

            Beat_QQQ=("Beat QQQ", "sum")
        )

        .reset_index()
    )

    print("\n===== COMPLETE CASH POLICY COMPARISON =====")

    print(
        aggregate.round(5).to_string(index=False)
    )

    print("\n===== MEDIAN RETURN BY FREQUENCY =====")

    print(
        results.pivot_table(

            index="Cash Policy",

            columns="Frequency",

            values="Annual Return %",

            aggfunc="median"

        ).round(5).to_string()
    )

    print("\n===== MEDIAN CASH CONTRIBUTION PP =====")

    print(
        results.pivot_table(

            index="Cash Policy",

            columns="Frequency",

            values="Annual Improvement PP",

            aggfunc="median"

        ).round(5).to_string()
    )

    print("\n===== MEDIAN INTEREST EARNED =====")

    print(
        results.pivot_table(

            index="Cash Policy",

            columns="Frequency",

            values="Interest Earned",

            aggfunc="median"

        ).round(2).to_string()
    )

    historical = results[
        results["Cash Policy"] == "TREASURY_100"
    ].copy()

    print("\n===== TOP 15 HISTORICAL TREASURY RESULTS =====")

    print(
        historical.nlargest(
            15,
            "Annual Return %"
        ).round(4).to_string(index=False)
    )

    print("\n===== TOP 15 TREASURY-ADJUSTED SHARPE =====")

    print(
        historical.nlargest(
            15,
            "Sharpe Treasury RF"
        ).round(4).to_string(index=False)
    )

    # ========================================================
    # 12. PERSISTENT RESULT STORAGE
    # ========================================================

    integrity43J5()

    assert hashlib.sha256(
        rate_path.read_bytes()
    ).hexdigest() == expected_hash

    stamp = datetime.now(
        timezone.utc
    ).strftime("%Y%m%d_%H%M%S_%f")

    output = Path(
        "./research_inputs/"
        "Complete_Research/stock_v4/research_experiments/"
        "43K8J1_cash_sensitivity_v1"
    ) / stamp

    output.mkdir(
        parents=True,
        exist_ok=False
    )

    manifest = {}

    print("\n===== PERSISTENT RESULT VALIDATION =====")

    for filename, frame in [

        ("cash_sensitivity_results.parquet", results),

        ("cash_policy_aggregate.parquet", aggregate),

        ("pure_cash_controls.parquet", pure_cash)
    ]:

        target = output / filename

        clean = frame.reset_index(drop=True)

        clean.to_parquet(
            target,
            index=False
        )

        restored = pd.read_parquet(target)

        pd.testing.assert_frame_equal(

            clean,

            restored,

            check_exact=True
        )

        manifest[filename] = hashlib.sha256(
            target.read_bytes()
        ).hexdigest()

        print(
            filename,
            "| Rows:", len(clean),
            "| EXACT READBACK PASS"
        )

    # ========================================================
    # 13. FINAL RESEARCH SUMMARY
    # ========================================================

    summary = {

        "status": "CASH_OVERLAY_SENSITIVITY_COMPLETE",

        "historical_portfolios": 595,

        "cash_policies": 9,

        "total_cash_evaluations": 5355,

        "zero_interest_controls_passed": 595,

        "pure_cash_controls_passed": 9,

        "cash_rate_source_verified": True,

        "fixed_rate_decimal_encoding_verified": True,

        "treasury_policy_relationships_verified": True,

        "treasury_source_methodology_verified": False,

        "historical_publication_vintage_verified": False,

        "strict_prior_rate_alignment": True,

        "day_count_convention": "ACT_365",

        "interest_on_receivables": False,

        "interest_compounded": True,

        "interest_available_for_stock_trading": False,

        "original_stock_trades_preserved": True,

        "portfolio_execution_rerun": False,

        "highest_treasury_annual_return_pct": float(
            historical["Annual Return %"].max()
        ),

        "median_treasury_improvement_pp": float(
            historical["Annual Improvement PP"].median()
        ),

        "highest_treasury_interest_earned": float(
            historical["Interest Earned"].max()
        ),

        "treasury_spy_winners": int(
            historical["Beat SPY"].sum()
        ),

        "treasury_qqq_winners": int(
            historical["Beat QQQ"].sum()
        ),

        "original_research_integrity_passed": True,

        "raw_wrds_data_copied": False,

        "security_level_tables_saved": False,

        "portfolio_results_saved": True,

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

    receipt = output / "experiment_receipt.json"

    receipt.write_text(
        json.dumps(summary, indent=2)
    )

    manifest[receipt.name] = hashlib.sha256(
        receipt.read_bytes()
    ).hexdigest()

    manifest_file = output / "sha256_manifest.json"

    manifest_file.write_text(
        json.dumps(manifest, indent=2)
    )

    for filename, digest in manifest.items():

        assert hashlib.sha256(
            (output / filename).read_bytes()
        ).hexdigest() == digest

    print("\n===== FINAL CASH SENSITIVITY SUMMARY =====")

    print(json.dumps(summary, indent=2))

    print("\nOriginal research integrity: PASS")
    print("Portfolio results saved and verified: PASS")
    print("Broker orders submitted: 0")
    print("CELL 43K.8J.1: COMPLETE")

    return (
        results,
        aggregate,
        pure_cash,
        factors,
        aligned_rates,
        summary
    )


(
    CASH_RESULTS43K8J1,
    CASH_AGGREGATE43K8J1,
    PURE_CASH43K8J1,
    CASH_FACTORS43K8J1,
    ALIGNED_RATES43K8J1,
    summary43K8J1
) = run_cash_sensitivity43K8J1()