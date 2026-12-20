# ============================================================
# CELL 43K.8K.3
# STOCK V4 - STATISTICAL SIGNIFICANCE AND ROBUSTNESS
# RESEARCH ONLY - BROKER EXECUTION DISABLED
# ============================================================

import numpy as np
import pandas as pd
import hashlib
import json
import time
import itertools

from pathlib import Path
from datetime import datetime, timezone

import statsmodels.api as sm

from statsmodels.stats.multitest import multipletests


def analyze(paths_input, comparisons_input):
    """Replay the historical estimators on ten paired daily series and their Study 19 summary."""
    paths = paths_input.copy(deep=True)
    comparisons = comparisons_input.copy(deep=True)
    assert len(paths)==27660 and len(comparisons)==10
    dates = pd.DatetimeIndex(sorted(pd.to_datetime(paths.Date).unique()))
    paths["Date"] = pd.to_datetime(paths["Date"])

    assert len(dates) == 2766
    assert dates.is_unique
    assert dates.is_monotonic_increasing

    group_columns = [
        "Strategy",
        "Position Limit",
        "Policy",
        "Benchmark"
    ]

    assert not paths.duplicated(
        group_columns + ["Date"]
    ).any()

    bootstrap_samples = 10000

    block_lengths = [5, 21, 63]

    hac_lags = [5, 21, 63]

    rolling_windows = {
        "1Y": 252,
        "3Y": 756,
        "5Y": 1260
    }

    seed = 431203

    years = sorted(
        int(x) for x in dates.year.unique()
    )

    assert years == list(range(2015, 2026))

    print("\n===== STATISTICAL SPECIFICATION =====")

    print("Historical years:", years)
    print("Historical sessions:", len(dates))
    print("Portfolio comparisons:", len(comparisons))
    print("Bootstrap samples per test:", bootstrap_samples)
    print("Bootstrap block lengths:", block_lengths)
    print("Newey-West lags:", hac_lags)
    print("Primary inference lag:", 21)
    print("Rolling windows:", rolling_windows)
    print("Random seed:", seed)
    print("Significance threshold: 5%")
    print("Multiple comparison correction: HOLM")
    print("Historical strategy selection: IN SAMPLE")

    # ========================================================
    # 2. PERFORMANCE FUNCTIONS
    # ========================================================

    def annual_return(r):

        r = np.asarray(r, dtype=float)

        assert len(r) > 0
        assert np.isfinite(r).all()
        assert (r > -1).all()

        return float(
            np.expm1(
                np.log1p(r).mean() * 252
            ) * 100
        )

    def annual_difference(strategy_r, benchmark_r):

        return (
            annual_return(strategy_r)
            - annual_return(benchmark_r)
        )

    def drawdown(r):

        wealth = np.r_[
            1.0,
            np.cumprod(1 + r)
        ]

        return float(
            (
                wealth / np.maximum.accumulate(wealth)
                - 1
            ).min() * 100
        )

    # ========================================================
    # 3. NEWEY-WEST ACTIVE RETURN TEST
    # ========================================================

    def hac_test(active_returns, lag):

        active_returns = np.asarray(
            active_returns,
            dtype=float
        )

        x = np.ones(
            (len(active_returns), 1)
        )

        model = sm.OLS(
            active_returns,
            x
        ).fit(
            cov_type="HAC",
            cov_kwds={
                "maxlags": lag,
                "use_correction": True
            }
        )

        confidence = np.asarray(
            model.conf_int(alpha=.05)
        )[0]

        return {
            "HAC Lag": int(lag),
            "Annualized Arithmetic Active Return PP":
                float(model.params[0] * 252 * 100),
            "HAC Standard Error PP":
                float(model.bse[0] * 252 * 100),
            "HAC T Statistic":
                float(model.tvalues[0]),
            "HAC P Value":
                float(model.pvalues[0]),
            "HAC Lower 95 PP":
                float(confidence[0] * 252 * 100),
            "HAC Upper 95 PP":
                float(confidence[1] * 252 * 100)
        }

    # ========================================================
    # 4. PAIRED CIRCULAR MOVING-BLOCK BOOTSTRAP
    # ========================================================

    def paired_bootstrap(
        strategy_r,
        benchmark_r,
        block_length,
        random_seed
    ):

        rng = np.random.default_rng(random_seed)

        strategy_log = np.log1p(strategy_r)
        benchmark_log = np.log1p(benchmark_r)

        n = len(strategy_r)

        full_blocks = n // block_length
        remainder = n % block_length

        def circular_sums(values, length):

            if length == 0:
                return np.zeros(n)

            extended = np.concatenate([
                values,
                values[:length - 1]
            ])

            cumulative = np.r_[
                0.0,
                np.cumsum(extended)
            ]

            return (
                cumulative[length:]
                - cumulative[:-length]
            )

        strategy_blocks = circular_sums(
            strategy_log,
            block_length
        )

        benchmark_blocks = circular_sums(
            benchmark_log,
            block_length
        )

        strategy_remainder = circular_sums(
            strategy_log,
            remainder
        )

        benchmark_remainder = circular_sums(
            benchmark_log,
            remainder
        )

        assert len(strategy_blocks) == n
        assert len(benchmark_blocks) == n

        simulated = np.empty(
            bootstrap_samples,
            dtype=float
        )

        batch_size = 250

        for start in range(
            0,
            bootstrap_samples,
            batch_size
        ):

            stop = min(
                start + batch_size,
                bootstrap_samples
            )

            size = stop - start

            indexes = rng.integers(
                0,
                n,
                size=(size, full_blocks)
            )

            s = strategy_blocks[indexes].sum(axis=1)

            b = benchmark_blocks[indexes].sum(axis=1)

            if remainder:

                extra = rng.integers(
                    0,
                    n,
                    size=size
                )

                s += strategy_remainder[extra]
                b += benchmark_remainder[extra]

            simulated[start:stop] = (
                np.expm1(s * 252 / n)
                - np.expm1(b * 252 / n)
            ) * 100

        assert np.isfinite(simulated).all()

        lower, median, upper = np.percentile(
            simulated,
            [2.5, 50, 97.5]
        )

        return {
            "Block Length": int(block_length),
            "Bootstrap Samples": bootstrap_samples,
            "Bootstrap Median PP": float(median),
            "Bootstrap Lower 95 PP": float(lower),
            "Bootstrap Upper 95 PP": float(upper),
            "Positive Bootstrap Share %": float(
                np.mean(simulated > 0) * 100
            ),
            "Bootstrap Interval Above Zero":
                bool(lower > 0)
        }

    # ========================================================
    # 5. ROLLING PERFORMANCE
    # ========================================================

    def rolling_cagr(r, window):

        log_r = np.log1p(
            np.asarray(r, dtype=float)
        )

        cumulative = np.r_[
            0.0,
            np.cumsum(log_r)
        ]

        values = (
            cumulative[window:]
            - cumulative[:-window]
        )

        return np.expm1(
            values * 252 / window
        ) * 100

    # ========================================================
    # 6. RUN ALL TESTS
    # ========================================================

    statistical_rows = []
    bootstrap_rows = []
    rolling_rows = []
    leave_one_rows = []
    leave_two_rows = []
    subperiod_rows = []
    summary_rows = []

    grouped = list(
        paths.groupby(
            group_columns,
            sort=True
        )
    )

    assert len(grouped) == 10

    print("\n===== RUNNING ROBUSTNESS TESTS =====")

    for number, (key, frame) in enumerate(
        grouped,
        1
    ):

        strategy, limit, policy, benchmark = key

        frame = frame.sort_values("Date").copy()

        assert pd.DatetimeIndex(
            frame["Date"]
        ).equals(dates)

        s = frame[
            "Strategy Return"
        ].to_numpy(dtype=float)

        b = frame[
            "Matched Return"
        ].to_numpy(dtype=float)

        assert len(s) == len(b) == 2766

        assert np.isfinite(s).all()
        assert np.isfinite(b).all()

        assert (s > -1).all()
        assert (b > -1).all()

        active = s - b

        identifier = {
            "Strategy": strategy,
            "Position Limit": int(limit),
            "Policy": policy,
            "Benchmark": benchmark
        }

        reference = comparisons.loc[
            (comparisons["Strategy"] == strategy)
            & (comparisons["Position Limit"] == limit)
            & (comparisons["Policy"] == policy)
            & (comparisons["Benchmark"] == benchmark)
        ]

        assert len(reference) == 1

        reference = reference.iloc[0]

        observed = annual_difference(s, b)

        np.testing.assert_allclose(
            observed,
            reference["Residual Advantage PP"],
            atol=1e-7,
            rtol=0
        )

        print(
            f"\n[{number}/10]",
            strategy,
            "|", limit,
            "|", policy,
            "|", benchmark
        )

        print(
            "Observed CAGR advantage PP:",
            round(observed, 5)
        )

        # ----------------------------------------------------
        # A. HAC tests
        # ----------------------------------------------------

        primary_hac = None

        for lag in hac_lags:

            test = hac_test(active, lag)

            statistical_rows.append({
                **identifier,
                **test
            })

            if lag == 21:
                primary_hac = test

        assert primary_hac is not None

        print(
            "HAC t-stat:",
            round(primary_hac["HAC T Statistic"], 4),
            "| p-value:",
            round(primary_hac["HAC P Value"], 6)
        )

        # ----------------------------------------------------
        # B. Bootstrap intervals
        # ----------------------------------------------------

        primary_bootstrap = None

        for block in block_lengths:

            test = paired_bootstrap(
                s,
                b,
                block,
                seed + block
            )

            bootstrap_rows.append({
                **identifier,
                **test
            })

            if block == 21:
                primary_bootstrap = test

        assert primary_bootstrap is not None

        print(
            "Bootstrap 95% CAGR interval:",
            round(
                primary_bootstrap[
                    "Bootstrap Lower 95 PP"
                ],
                4
            ),
            "to",
            round(
                primary_bootstrap[
                    "Bootstrap Upper 95 PP"
                ],
                4
            )
        )

        # ----------------------------------------------------
        # C. Leave one calendar year out
        # ----------------------------------------------------

        leave_one = []

        for excluded in years:

            mask = dates.year != excluded

            result = annual_difference(
                s[mask],
                b[mask]
            )

            leave_one.append(result)

            leave_one_rows.append({
                **identifier,
                "Excluded Year": excluded,
                "Remaining Sessions": int(mask.sum()),
                "Strategy CAGR %": annual_return(s[mask]),
                "Matched CAGR %": annual_return(b[mask]),
                "Residual Advantage PP": result,
                "Change vs Full Sample PP":
                    result - observed,
                "Still Positive": bool(result > 0)
            })

        # ----------------------------------------------------
        # D. Leave two calendar years out
        # ----------------------------------------------------

        leave_two = []

        for year_a, year_b in itertools.combinations(
            years,
            2
        ):

            mask = (
                (dates.year != year_a)
                & (dates.year != year_b)
            )

            result = annual_difference(
                s[mask],
                b[mask]
            )

            leave_two.append(result)

            leave_two_rows.append({
                **identifier,
                "Excluded Year A": year_a,
                "Excluded Year B": year_b,
                "Remaining Sessions": int(mask.sum()),
                "Strategy CAGR %": annual_return(s[mask]),
                "Matched CAGR %": annual_return(b[mask]),
                "Residual Advantage PP": result,
                "Change vs Full Sample PP":
                    result - observed,
                "Still Positive": bool(result > 0)
            })

        print(
            "Positive leave-one-year tests:",
            int(np.sum(np.asarray(leave_one) > 0)),
            "/ 11"
        )

        print(
            "Positive leave-two-year tests:",
            int(np.sum(np.asarray(leave_two) > 0)),
            "/ 55"
        )

        # ----------------------------------------------------
        # E. Rolling historical windows
        # ----------------------------------------------------

        rolling_summary = {}

        for window_name, window in rolling_windows.items():

            strategy_rolling = rolling_cagr(
                s,
                window
            )

            benchmark_rolling = rolling_cagr(
                b,
                window
            )

            diff = (
                strategy_rolling
                - benchmark_rolling
            )

            assert len(diff) == len(dates) - window + 1

            win_rate = float(
                np.mean(diff > 0) * 100
            )

            rolling_summary[
                f"Rolling {window_name} Win %"
            ] = win_rate

            rolling_rows.append({
                **identifier,
                "Window": window_name,
                "Sessions": window,
                "Overlapping Windows": len(diff),
                "Winning Windows %": win_rate,
                "Mean Residual PP": float(diff.mean()),
                "Median Residual PP": float(
                    np.median(diff)
                ),
                "Worst Residual PP": float(diff.min()),
                "Best Residual PP": float(diff.max()),
                "Worst Window End": str(
                    dates[
                        window - 1 + int(np.argmin(diff))
                    ].date()
                ),
                "Best Window End": str(
                    dates[
                        window - 1 + int(np.argmax(diff))
                    ].date()
                )
            })

        print(
            "Rolling 3Y win rate:",
            round(
                rolling_summary["Rolling 3Y Win %"],
                2
            ),
            "%"
        )

        print(
            "Rolling 5Y win rate:",
            round(
                rolling_summary["Rolling 5Y Win %"],
                2
            ),
            "%"
        )

        # ----------------------------------------------------
        # F. Historical subperiods
        # ----------------------------------------------------

        periods = {
            "2015_2019": (2015, 2019),
            "2020_2022": (2020, 2022),
            "2023_2025": (2023, 2025),
            "2015_2020": (2015, 2020),
            "2021_2025": (2021, 2025)
        }

        for name, (first, last) in periods.items():

            mask = (
                (dates.year >= first)
                & (dates.year <= last)
            )

            subperiod_rows.append({
                **identifier,
                "Period": name,
                "Sessions": int(mask.sum()),
                "Strategy CAGR %": annual_return(s[mask]),
                "Matched CAGR %": annual_return(b[mask]),
                "Residual Advantage PP":
                    annual_difference(
                        s[mask],
                        b[mask]
                    ),
                "Strategy Drawdown %":
                    drawdown(s[mask]),
                "Matched Drawdown %":
                    drawdown(b[mask])
            })

        summary_rows.append({
            **identifier,
            "Full Sample Advantage PP": observed,
            "HAC T Statistic":
                primary_hac["HAC T Statistic"],
            "HAC P Value":
                primary_hac["HAC P Value"],
            "Bootstrap Lower 95 PP":
                primary_bootstrap["Bootstrap Lower 95 PP"],
            "Bootstrap Upper 95 PP":
                primary_bootstrap["Bootstrap Upper 95 PP"],
            "Positive Bootstrap Share %":
                primary_bootstrap[
                    "Positive Bootstrap Share %"
                ],
            "Positive Leave One":
                int(np.sum(np.asarray(leave_one) > 0)),
            "Positive Leave Two":
                int(np.sum(np.asarray(leave_two) > 0)),
            "Worst Leave One PP":
                float(np.min(leave_one)),
            "Worst Leave Two PP":
                float(np.min(leave_two)),
            **rolling_summary
        })

    # ========================================================
    # 7. MULTIPLE COMPARISON CORRECTION
    # ========================================================

    statistical = pd.DataFrame(statistical_rows)

    bootstrap = pd.DataFrame(bootstrap_rows)

    rolling = pd.DataFrame(rolling_rows)

    leave_one = pd.DataFrame(leave_one_rows)

    leave_two = pd.DataFrame(leave_two_rows)

    subperiod = pd.DataFrame(subperiod_rows)

    results = pd.DataFrame(summary_rows)

    assert len(statistical) == 30
    assert len(bootstrap) == 30
    assert len(rolling) == 30
    assert len(leave_one) == 110
    assert len(leave_two) == 550
    assert len(subperiod) == 50
    assert len(results) == 10

    assert results["HAC P Value"].notna().all()

    rejected, adjusted, _, _ = multipletests(
        results["HAC P Value"].to_numpy(),
        alpha=.05,
        method="holm"
    )

    results["Holm Adjusted P"] = adjusted

    results["Holm Significant"] = rejected

    results["Positive Significant Active Return"] = (
        results["Holm Significant"]
        & (results["HAC T Statistic"] > 0)
    )

    results["Positive Bootstrap Interval"] = (
        results["Bootstrap Lower 95 PP"] > 0
    )

    # ========================================================

    return dict(statistical_summary=results,hac_tests=statistical,bootstrap_tests=bootstrap,
                rolling_tests=rolling,leave_one_year_out=leave_one,
                leave_two_years_out=leave_two,subperiod_tests=subperiod)

if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description="Recalculate Study 20 using private Study 19 daily comparisons.")
    parser.add_argument("paths",type=Path,help="Parquet with Date, Strategy, Position Limit, Policy, Benchmark, Strategy Return and Matched Return")
    parser.add_argument("output",type=Path,help="New output directory")
    args=parser.parse_args()
    report=analyze(pd.read_parquet(args.paths),pd.read_csv(Path(__file__).with_name("19-results.csv")))
    args.output.mkdir(parents=True,exist_ok=False)
    for label,table in report.items():
        table.to_csv(args.output/(label+".csv"),index=False)
