# ============================================================
# STOCK V4 - COMBINED CAPITAL AND DIVERSIFICATION
# CELL 43K.8I.5
# ============================================================

import pandas as pd
import numpy as np
import hashlib
import json
import time
import gc

from pathlib import Path
from datetime import datetime, timezone


def run_combined_allocation43K8I5():

    started = time.perf_counter()

    print("STOCK V4 - CAPITAL AND DIVERSIFICATION GRID")
    print("Broker execution: DISABLED")

    # ========================================================
    # 1. PREFLIGHT
    # ========================================================

    integrity43J5()

    assert summary43K8I4B["status"] == (
        "DIVERSIFICATION_HALT_RECONCILIATION_PASS"
    )

    assert len(DIVERSIFICATION_RESULTS43K8I4B) == 16

    assert len(DIVERSIFICATION_BLOCKERS43K8I4B) == 0

    assert len(TARGETS43K7B) == 119
    assert len(COMBINED_CURVES43K8G) == 595
    assert len(R43K8H1) == 5355

    assert callable(simulate43K8B)
    assert callable(simulate43K8F)

    assert np.isclose(FEE38, 0.0001)
    assert np.isclose(SLIPPAGE38, 0.0005)

    print("Research prerequisites: PASS")
    print("Original research integrity: PASS")
    print("Verified halt accounting: AVAILABLE")

    # ========================================================
    # 2. RESEARCH SPECIFICATION
    # ========================================================

    strategies = {

        "SINGLE_MEAN_REVERSION":
            "MEAN_REVERSION",

        "SINGLE_RISK_SECTOR":
            "RISK_SECTOR_HYBRID"
    }

    limits = [6, 8, 10, 12, 15, 20]

    policies = {

        "ORIGINAL_EXPOSURE": None,

        "MIN_60": 0.60,

        "MIN_70": 0.70,

        "MIN_80": 0.80,

        "MIN_90": 0.90,

        "MIN_95": 0.95,

        "MIN_100": 1.00,

        "DYNAMIC": "DYNAMIC"
    }

    capital = 5000.0

    frequency = 21

    stock_cap = 0.15

    sector_cap = 0.30

    expected_halt = (
        "2015-06-09 | Unresolved held position | [76614]"
    )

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

    scheduled = (
        np.arange(len(dates)) % frequency == 0
    )

    indices = np.flatnonzero(scheduled)

    assert len(indices) == 132

    print("\n===== EXPERIMENT SPECIFICATION =====")

    print("Strategies:", len(strategies))
    print("Position limits:", limits)
    print("Allocation policies:", len(policies))
    print("Planned configurations:", 96)

    print("Frequency:", frequency)
    print("Initial capital:", capital)
    print("Stock cap:", stock_cap)
    print("Industry cap:", sector_cap)

    print("Fees:", FEE38)
    print("Slippage:", SLIPPAGE38)

    print("Distribution settlement: 21 sessions")
    print("Terminal settlement: 21 sessions")
    print("Settlement timing: HYPOTHETICAL")

    print("Missing terminal returns: STRICT")
    print("Leverage: DISABLED")

    # ========================================================
    # 3. HISTORICAL INPUT ALIGNMENT
    # ========================================================

    def align(frame, name):

        assert isinstance(frame, pd.DataFrame)
        assert frame.index.is_unique
        assert frame.columns.is_unique

        assert len(
            signal_dates.difference(frame.index)
        ) == 0, name

        assert len(
            assets.difference(frame.columns)
        ) == 0, name

        result = frame.reindex(
            index=signal_dates,
            columns=assets
        )

        assert result.shape == (2766, 782)

        print(name, "| Alignment PASS")

        return result

    print("\n===== HISTORICAL INPUTS =====")

    eligible_frame = align(
        SIGNAL_ELIGIBILITY43K7,
        "Eligibility"
    )

    assert not eligible_frame.isna().any().any()

    eligible = eligible_frame.to_numpy(dtype=bool)

    industry = align(
        INDUSTRY43K6C,
        "Industry"
    ).to_numpy()

    market = MARKET_REGIME43K7.reindex(
        signal_dates
    )

    assert market["Ready"].notna().all()
    assert market["Ready"].all()
    assert market["Regime"].notna().all()

    regimes = market["Regime"].astype(str).to_numpy()

    assert set(regimes) == {
        "BULL",
        "RECOVERY",
        "DEFENSIVE"
    }

    scores = {}

    for strategy, method in strategies.items():

        scores[strategy] = align(

            SIGNALS43K7[method],

            method

        ).to_numpy(
            dtype=float,
            na_value=np.nan
        )

    print("\nScheduled regime distribution:")

    print(
        pd.Series(regimes[scheduled])
        .value_counts()
        .to_string()
    )

    # ========================================================
    # 4. BENCHMARKS
    # ========================================================

    spy = float(
        (
            FULL_METRICS43K8G["Annual Return %"]
            - FULL_METRICS43K8G[
                "Annual Return vs SPY pp"
            ]
        ).median()
    )

    qqq = float(
        (
            FULL_METRICS43K8G["Annual Return %"]
            - FULL_METRICS43K8G[
                "Annual Return vs QQQ pp"
            ]
        ).median()
    )

    print("\n===== BENCHMARKS =====")

    print("SPY annual return %:", round(spy, 6))
    print("QQQ annual return %:", round(qqq, 6))

    # ========================================================
    # 5. INDUSTRY VALIDATION
    # ========================================================

    def valid_industry(value):

        if pd.isna(value):
            return False

        return str(value).strip().upper() not in {
            "",
            "NAN",
            "NOAVAIL",
            "UNKNOWN",
            "<NA>"
        }

    # ========================================================
    # 6. HISTORICAL STOCK SELECTION
    # ========================================================

    def select_positions(
        original_row,
        signal_row,
        eligible_row,
        industry_row,
        limit
    ):

        original_selected = np.flatnonzero(
            original_row > 1e-10
        )

        if not len(original_selected):

            return np.array([], dtype=int)

        assert len(original_selected) <= limit

        selected = list(original_selected)

        original_set = set(selected)

        for j in selected:

            assert valid_industry(
                industry_row[j]
            )

        valid = (
            np.isfinite(signal_row)
            & eligible_row
        )

        candidates = np.flatnonzero(valid)

        ranked = candidates[
            np.argsort(
                -signal_row[candidates],
                kind="stable"
            )
        ]

        for j in ranked:

            if len(selected) >= limit:
                break

            if j in original_set:
                continue

            if not valid_industry(
                industry_row[j]
            ):
                continue

            selected.append(int(j))

        selected = np.asarray(
            selected,
            dtype=int
        )

        assert len(selected) <= limit

        assert len(np.unique(selected)) == len(selected)

        assert original_set.issubset(
            set(selected)
        )

        added = np.setdiff1d(
            selected,
            original_selected
        )

        if len(added):

            assert eligible_row[added].all()

            assert np.isfinite(
                signal_row[added]
            ).all()

        return selected

    # ========================================================
    # 7. CONSTRAINED EQUAL-WEIGHT ALLOCATION
    # ========================================================

    def allocate(
        selected,
        industry_row,
        desired
    ):

        output = np.zeros(
            len(assets),
            dtype=float
        )

        if not len(selected) or desired <= 1e-12:

            return output, 0.0

        labels = np.asarray([
            str(industry_row[j]).strip()
            for j in selected
        ])

        groups = [
            np.flatnonzero(labels == label)
            for label in np.unique(labels)
        ]

        capacity = min(
            1.0,
            float(sum(
                min(
                    sector_cap,
                    len(group) * stock_cap
                )
                for group in groups
            ))
        )

        feasible = min(
            float(desired),
            capacity
        )

        weights = np.zeros(
            len(selected),
            dtype=float
        )

        for _ in range(100):

            remaining = feasible - weights.sum()

            if remaining <= 1e-10:
                break

            room = np.maximum(
                stock_cap - weights,
                0.0
            )

            for group in groups:

                sector_room = (
                    sector_cap
                    - float(weights[group].sum())
                )

                if sector_room <= 1e-10:

                    room[group] = 0.0

            active = room > 1e-10

            if not active.any():
                break

            increments = np.zeros_like(weights)

            increments[active] = (
                remaining / active.sum()
            )

            increments = np.minimum(
                increments,
                room
            )

            for group in groups:

                sector_room = max(
                    sector_cap
                    - float(weights[group].sum()),
                    0.0
                )

                proposed = float(
                    increments[group].sum()
                )

                if proposed > sector_room:

                    increments[group] *= (
                        sector_room / proposed
                    )

            if increments.sum() < 1e-12:
                break

            weights += increments

        output[selected] = weights

        np.testing.assert_allclose(
            output.sum(),
            feasible,
            atol=1e-7,
            rtol=0
        )

        assert output.min() >= -1e-9

        assert (
            output.max()
            <= stock_cap + 1e-7
        )

        assert output.sum() <= 1.000001

        for group in groups:

            assert (
                weights[group].sum()
                <= sector_cap + 1e-7
            )

        return output, capacity

    # ========================================================
    # 8. ALLOCATION UNIT TESTS
    # ========================================================

    print("\n===== ALLOCATION UNIT TESTS =====")

    cases = [

        (
            ["A", "B", "C", "D"],
            1.00,
            0.60
        ),

        (
            ["A", "B", "C", "D", "E", "F"],
            1.00,
            0.90
        ),

        (
            ["A", "B", "C", "D", "E", "F", "G", "H"],
            1.00,
            1.00
        ),

        (
            ["A", "A", "A", "A"],
            1.00,
            0.30
        ),

        (
            ["A", "A", "B", "B", "C", "C", "D", "D"],
            0.80,
            0.80
        ),

        (
            [],
            1.00,
            0.00
        )
    ]

    for number, (labels, desired, expected) in enumerate(
        cases, 1
    ):

        selected = np.arange(
            len(labels),
            dtype=int
        )

        outcome, capacity = allocate(
            selected,
            np.asarray(labels),
            desired
        )

        np.testing.assert_allclose(
            outcome.sum(),
            expected,
            atol=1e-8,
            rtol=0
        )

        print(
            "Test", number,
            "| Expected:", expected,
            "| Actual:", round(outcome.sum(), 6),
            "| PASS"
        )

    # ========================================================
    # 9. EXPOSURE POLICY
    # ========================================================

    def exposure_request(
        original_exposure,
        regime,
        policy
    ):

        if original_exposure <= 1e-10:
            return 0.0

        if policy is None:
            return float(original_exposure)

        if policy == "DYNAMIC":

            if regime == "BULL":

                return max(
                    original_exposure,
                    0.90
                )

            if regime == "RECOVERY":

                return max(
                    original_exposure,
                    0.70
                )

            return float(original_exposure)

        return max(
            float(original_exposure),
            float(policy)
        )

    # ========================================================
    # 10. HALT-AWARE HISTORICAL EXECUTION
    # ========================================================

    def execute_candidate(candidate):

        kwargs = {

            "frequency": frequency,

            "initial_cash": capital,

            "fee_rate": FEE38,

            "slip_rate": SLIPPAGE38,

            "missing_terminal_policy": "STRICT",

            "distribution_settlement_lag": 21,

            "terminal_settlement_lag": 21,

            "schedule_offset": 0
        }

        try:

            curve = simulate43K8B(

                ENGINE_INPUTS43K8B,

                candidate,

                **kwargs
            )

            return curve, "ORIGINAL_STRICT"

        except UnresolvedAccounting43K8B as exc:

            if str(exc).strip() != expected_halt:

                raise

            curve = simulate43K8F(

                ENGINE_INPUTS43K8B,

                candidate,

                **kwargs,

                halt_policy=HALT_POLICY43K8F
            )

            return curve, "VERIFIED_REGN_HALT"

    # ========================================================
    # 11. PERFORMANCE METRICS
    # ========================================================

    def metrics(curve):

        assert curve.index.equals(dates)

        np.testing.assert_array_equal(

            curve["Scheduled Rebalance"]
            .to_numpy(dtype=bool),

            scheduled
        )

        equity = curve["Equity"].to_numpy(dtype=float)

        returns = curve[
            "Daily Return"
        ].to_numpy(dtype=float)

        invested = curve[
            "Invested"
        ].to_numpy(dtype=float)

        cash = curve["Cash"].to_numpy(dtype=float)

        receivables = curve[
            "Total Receivables"
        ].to_numpy(dtype=float)

        assert np.isfinite(equity).all()
        assert np.isfinite(returns).all()

        assert (equity > 0).all()
        assert cash.min() >= -1e-6

        np.testing.assert_allclose(

            equity,

            cash + invested + receivables,

            atol=1e-6,

            rtol=1e-10
        )

        np.testing.assert_allclose(

            returns,

            equity / np.r_[capital, equity[:-1]] - 1,

            atol=1e-9,

            rtol=1e-9
        )

        assert (
            curve["Missing Terminal Scenarios Used"]
            .abs().sum() == 0
        )

        assert (
            curve["Accounting Error"]
            .abs().max() <= 1e-5
        )

        annual = (
            (equity[-1] / capital)
            ** (252 / len(equity))
            - 1
        ) * 100

        volatility = float(
            returns.std(ddof=1)
        )

        sharpe = (
            returns.mean() / volatility
            * np.sqrt(252)
            if volatility > 0
            else np.nan
        )

        peaks = np.maximum.accumulate(
            np.r_[capital, equity]
        )[1:]

        drawdown = float(
            np.min(equity / peaks - 1) * 100
        )

        return {

            "Annual Return %": float(annual),

            "Sharpe": float(sharpe),

            "Maximum Drawdown %": drawdown,

            "Volatility %": float(
                volatility * np.sqrt(252) * 100
            ),

            "Final Equity": float(equity[-1]),

            "Total Return %": float(
                (equity[-1] / capital - 1) * 100
            ),

            "Mean Exposure %": float(
                np.mean(invested / equity) * 100
            ),

            "Mean Cash %": float(
                np.mean(cash / equity) * 100
            ),

            "Mean Receivables %": float(
                np.mean(receivables / equity) * 100
            ),

            "Mean Positions": float(
                curve["Positions"].mean()
            ),

            "Orders": int(
                curve["Orders"].sum()
            ),

            "Costs": float(
                curve["Fees"].sum()
                + curve["Slippage"].sum()
            ),

            "Beat SPY": bool(annual > spy),

            "Beat QQQ": bool(annual > qqq),

            "Annual Return vs SPY PP":
                float(annual - spy),

            "Annual Return vs QQQ PP":
                float(annual - qqq)
        }

    # ========================================================
    # 12. PERSISTENT OUTPUT DIRECTORY
    # ========================================================

    stamp = datetime.now(
        timezone.utc
    ).strftime("%Y%m%d_%H%M%S_%f")

    root = Path("43K8I5_combined_allocation_v1") / stamp

    root.mkdir(
        parents=True,
        exist_ok=False
    )

    manifest = {}

    def save_frame(filename, frame):

        path = root / filename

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

        manifest[filename] = hashlib.sha256(
            path.read_bytes()
        ).hexdigest()

    # ========================================================
    # 13. COMBINED BACKTEST GRID
    # ========================================================

    print("\n===== BEGIN COMBINED BACKTEST GRID =====")

    rows = []
    blockers = []

    controls = 0
    simulations = 0
    reuses = 0
    halt_runs = 0

    total_count = (
        len(strategies)
        * len(limits)
        * len(policies)
    )

    counter = 0

    for strategy in strategies:

        print("\nSTRATEGY:", strategy)

        original_frame = TARGETS43K7B[strategy]

        assert original_frame.index.equals(
            signal_dates
        )

        assert original_frame.columns.equals(
            assets
        )

        original = original_frame.to_numpy(
            dtype=float,
            copy=True
        )

        original_hash = hashlib.sha256(
            original.tobytes()
        ).hexdigest()

        cache = {}

        strategy_start = len(rows)

        for limit in limits:

            print(
                "\nMaximum holdings:",
                limit,
                flush=True
            )

            reference = (
                DIVERSIFICATION_RESULTS43K8I4B[
                    (
                        DIVERSIFICATION_RESULTS43K8I4B[
                            "Strategy"
                        ] == strategy
                    )
                    &
                    (
                        DIVERSIFICATION_RESULTS43K8I4B[
                            "Policy"
                        ] == f"MAX_{limit}"
                    )
                ]
            )

            assert len(reference) == 1

            reference = reference.iloc[0]

            selections = {}

            for i in indices:

                selections[i] = select_positions(

                    original[i],

                    scores[strategy][i],

                    eligible[i],

                    industry[i],

                    limit
                )

            for policy_name, policy in policies.items():

                counter += 1

                candidate = original.copy()

                requested_list = []
                actual_list = []
                capacity_list = []
                target_positions = []

                for i in indices:

                    original_exposure = float(
                        original[i].sum()
                    )

                    desired = exposure_request(

                        original_exposure,

                        regimes[i],

                        policy
                    )

                    selected = selections[i]

                    weights, capacity = allocate(

                        selected,

                        industry[i],

                        desired
                    )

                    candidate[i] = weights

                    actual = float(weights.sum())

                    assert (
                        actual
                        >= original_exposure - 1e-7
                    )

                    if original_exposure <= 1e-10:

                        assert actual <= 1e-10

                    if (
                        policy_name == "DYNAMIC"
                        and regimes[i] == "DEFENSIVE"
                    ):

                        np.testing.assert_allclose(
                            actual,
                            original_exposure,
                            atol=1e-7,
                            rtol=0
                        )

                    requested_list.append(desired)

                    actual_list.append(actual)

                    capacity_list.append(capacity)

                    target_positions.append(
                        int(
                            np.count_nonzero(
                                weights > 1e-10
                            )
                        )
                    )

                assert np.isfinite(candidate).all()

                assert candidate.min() >= -1e-9

                assert (
                    candidate.max()
                    <= stock_cap + 1e-7
                )

                assert (
                    candidate.sum(axis=1).max()
                    <= 1.000001
                )

                assert max(target_positions) <= limit

                np.testing.assert_array_equal(
                    candidate[~scheduled],
                    original[~scheduled]
                )

                digest = hashlib.sha256(

                    np.ascontiguousarray(
                        candidate[scheduled]
                    ).tobytes()

                ).hexdigest()

                if digest in cache:

                    values = cache[digest][0].copy()

                    accounting = cache[digest][1]

                    effective_policy = cache[digest][2]

                    reuse = True

                    reuses += 1

                else:

                    try:

                        curve, accounting = (
                            execute_candidate(
                                candidate
                            )
                        )

                    except UnresolvedAccounting43K8B as exc:

                        if policy_name == "ORIGINAL_EXPOSURE":
                            raise

                        blockers.append({

                            "Strategy": strategy,

                            "Limit": limit,

                            "Policy": policy_name,

                            "Reason": str(exc)
                        })

                        print(
                            f"[{counter}/{total_count}]",
                            policy_name,
                            "| ACCOUNTING REVIEW REQUIRED",
                            "|", str(exc),
                            flush=True
                        )

                        del candidate

                        continue

                    values = metrics(curve)

                    effective_policy = (
                        f"{limit}_{policy_name}"
                    )

                    reuse = False

                    simulations += 1

                    if accounting == "VERIFIED_REGN_HALT":

                        halt_runs += 1

                    cache[digest] = (
                        values.copy(),
                        accounting,
                        effective_policy
                    )

                    del curve

                if policy_name == "ORIGINAL_EXPOSURE":

                    for field in [

                        "Annual Return %",

                        "Sharpe",

                        "Maximum Drawdown %",

                        "Final Equity",

                        "Costs"
                    ]:

                        np.testing.assert_allclose(

                            values[field],

                            reference[field],

                            atol=1e-7,

                            rtol=1e-10,

                            err_msg=(
                                f"{strategy} | "
                                f"{limit} | {field}"
                            )
                        )

                    controls += 1

                requested = np.asarray(
                    requested_list
                )

                actual = np.asarray(
                    actual_list
                )

                capacity = np.asarray(
                    capacity_list
                )

                active = requested > 1e-10

                attainment = (

                    float(
                        np.mean(
                            actual[active]
                            >= requested[active] - 1e-7
                        ) * 100
                    )

                    if active.any()

                    else np.nan
                )

                row = {

                    "Strategy": strategy,

                    "Position Limit": limit,

                    "Policy": policy_name,

                    "Accounting": accounting,

                    "Reused": reuse,

                    "Effective Policy": effective_policy,

                    "Mean Requested Exposure %":
                        float(requested.mean() * 100),

                    "Mean Target Exposure %":
                        float(actual.mean() * 100),

                    "Mean Available Capacity %":
                        float(capacity.mean() * 100),

                    "Target Attainment %":
                        attainment,

                    "Mean Target Positions":
                        float(np.mean(target_positions)),

                    "Return Change PP": float(
                        values["Annual Return %"]
                        - reference["Annual Return %"]
                    ),

                    "Sharpe Change": float(
                        values["Sharpe"]
                        - reference["Sharpe"]
                    ),

                    "Drawdown Change PP": float(
                        values["Maximum Drawdown %"]
                        - reference["Maximum Drawdown %"]
                    ),

                    **values
                }

                rows.append(row)

                print(
                    f"[{counter}/{total_count}]",
                    f"{policy_name:18s}",
                    "| Return:",
                    round(values["Annual Return %"], 3),
                    "| Sharpe:",
                    round(values["Sharpe"], 3),
                    "| DD:",
                    round(values["Maximum Drawdown %"], 2),
                    "| Exposure:",
                    round(values["Mean Exposure %"], 2),
                    "|",
                    "REUSED" if reuse else accounting,
                    flush=True
                )

                del candidate

        assert hashlib.sha256(

            original_frame
            .to_numpy(dtype=float)
            .tobytes()

        ).hexdigest() == original_hash

        strategy_results = pd.DataFrame(
            rows[strategy_start:]
        )

        save_frame(
            f"{strategy}_results.parquet",
            strategy_results
        )

        print(
            "\nStrategy result file verified:",
            strategy,
            flush=True
        )

        del original

        gc.collect()

    # ========================================================
    # 14. RESULT RECONCILIATION
    # ========================================================

    results = pd.DataFrame(rows)

    blocked = pd.DataFrame(
        blockers,
        columns=[
            "Strategy",
            "Limit",
            "Policy",
            "Reason"
        ]
    )

    assert controls == 12

    assert len(results) + len(blocked) == 96

    assert simulations + reuses == len(results)

    assert not results.duplicated(
        ["Strategy", "Position Limit", "Policy"]
    ).any()

    unique_results = results[
        ~results["Reused"]
    ].copy()

    print("\n===== CONTROL RECONCILIATION =====")

    print("Original exposure controls:", controls)
    print("Actual completed simulations:", simulations)
    print("Identical results reused:", reuses)
    print("Halt-aware completed runs:", halt_runs)
    print("Blocked configurations:", len(blocked))

    # ========================================================
    # 15. COMPARISON TABLES
    # ========================================================

    for strategy in strategies:

        group = results[
            results["Strategy"] == strategy
        ]

        print("\n" + "=" * 70)
        print(strategy)
        print("=" * 70)

        for metric in [

            "Annual Return %",

            "Sharpe",

            "Maximum Drawdown %",

            "Mean Exposure %",

            "Target Attainment %"
        ]:

            print("\n===== " + metric + " =====")

            table = group.pivot(

                index="Policy",

                columns="Position Limit",

                values=metric

            ).reindex(
                list(policies.keys())
            )

            print(table.round(4).to_string())

    columns = [
        "Strategy",
        "Position Limit",
        "Policy",
        "Annual Return %",
        "Sharpe",
        "Maximum Drawdown %",
        "Volatility %",
        "Final Equity",
        "Mean Exposure %",
        "Mean Positions",
        "Costs",
        "Beat SPY",
        "Beat QQQ"
    ]

    print("\n===== TOP 15 UNIQUE ANNUAL RETURNS =====")

    print(
        unique_results.nlargest(
            15,
            "Annual Return %"
        )[columns].round(4).to_string(index=False)
    )

    print("\n===== TOP 15 UNIQUE SHARPE RATIOS =====")

    print(
        unique_results.nlargest(
            15,
            "Sharpe"
        )[columns].round(4).to_string(index=False)
    )

    print("\n===== BENCHMARK COMPARISON =====")

    print("SPY:", round(spy, 4))
    print("QQQ:", round(qqq, 4))

    print(
        "Unique results beating SPY:",
        int(unique_results["Beat SPY"].sum())
    )

    print(
        "Unique results beating QQQ:",
        int(unique_results["Beat QQQ"].sum())
    )

    print("\n===== ACCOUNTING BLOCKERS =====")

    print(blocked.to_string(index=False))

    # ========================================================
    # 16. SAVE VERIFIED RESULTS
    # ========================================================

    integrity43J5()

    save_frame(
        "combined_results.parquet",
        results
    )

    save_frame(
        "unique_results.parquet",
        unique_results
    )

    specification = {

        "strategies": strategies,

        "position_limits": limits,

        "policies": policies,

        "frequency": frequency,

        "initial_capital": capital,

        "stock_cap": stock_cap,

        "industry_cap": sector_cap,

        "fee_rate": float(FEE38),

        "slippage_rate": float(SLIPPAGE38),

        "distribution_settlement_sessions": 21,

        "terminal_settlement_sessions": 21,

        "missing_terminal_policy": "STRICT",

        "settlement_assumptions_hypothetical": True,

        "cash_interest": 0,

        "broker_execution": False
    }

    summary = {

        "status": (
            "COMBINED_ALLOCATION_GRID_COMPLETE"
            if len(blocked) == 0
            else "COMBINED_ALLOCATION_REVIEW_REQUIRED"
        ),

        "strategies": 2,

        "position_limits": 6,

        "allocation_policies": 8,

        "planned_configurations": 96,

        "completed_configurations": len(results),

        "actual_completed_simulations": simulations,

        "identical_target_results_reused": reuses,

        "halt_aware_runs": halt_runs,

        "blocked_configurations": len(blocked),

        "baseline_controls_passed": controls,

        "highest_annual_return_pct": float(
            unique_results["Annual Return %"].max()
        ),

        "highest_sharpe": float(
            unique_results["Sharpe"].max()
        ),

        "highest_final_equity": float(
            unique_results["Final Equity"].max()
        ),

        "unique_spy_winners": int(
            unique_results["Beat SPY"].sum()
        ),

        "unique_qqq_winners": int(
            unique_results["Beat QQQ"].sum()
        ),

        "individual_stock_cap_preserved": True,

        "industry_cap_preserved": True,

        "zero_exposure_signals_preserved": True,

        "original_targets_modified": False,

        "original_engine_modified": False,

        "original_research_integrity_passed": True,

        "volatility_targeting_overridden": True,

        "settlement_timing_hypothetical": True,

        "out_of_sample_validation": False,

        "raw_wrds_data_saved": False,

        "security_level_tables_saved": False,

        "individual_equity_curves_saved": False,

        "automatic_checkpoint_advanced": False,

        "broker_execution": False,

        "production_approved": False,

        "output_directory": str(root),

        "elapsed_seconds": round(
            time.perf_counter() - started,
            2
        )
    }

    for filename, content in [

        ("experiment_specification.json", specification),

        ("experiment_receipt.json", summary)
    ]:

        path = root / filename

        path.write_text(
            json.dumps(content, indent=2)
        )

        manifest[filename] = hashlib.sha256(
            path.read_bytes()
        ).hexdigest()

    manifest_file = root / "sha256_manifest.json"

    manifest_file.write_text(
        json.dumps(manifest, indent=2)
    )

    for filename, digest in manifest.items():

        assert hashlib.sha256(
            (root / filename).read_bytes()
        ).hexdigest() == digest

    print("\n===== FINAL COMBINED ALLOCATION SUMMARY =====")

    print(json.dumps(summary, indent=2))

    print("\nOriginal research integrity: PASS")
    print("Portfolio metrics saved and verified: PASS")
    print("Broker orders submitted: 0")
    print("CELL 43K.8I.5: COMPLETE")

    return results, unique_results, blocked, summary


(
    COMBINED_ALLOCATION_RESULTS43K8I5,
    COMBINED_ALLOCATION_UNIQUE43K8I5,
    COMBINED_ALLOCATION_BLOCKERS43K8I5,
    summary43K8I5
) = run_combined_allocation43K8I5()