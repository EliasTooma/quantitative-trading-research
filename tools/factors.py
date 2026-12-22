"""Independent OLS with a Bartlett HAC covariance for the intercept."""
import argparse
from math import erfc, sqrt
from statistics import NormalDist

import numpy as np
import pandas as pd

MODELS = {"CAPM": ["MKT-RF"], "FF3": ["MKT-RF", "SMB", "HML"],
          "FF5": ["MKT-RF", "SMB", "HML", "RMW", "CMA"]}
MODELS["FF5_MOM"] = MODELS["FF5"] + ["MOM"]


def estimate(y, x, lag):
    y = np.asarray(y, dtype=float)
    design = np.column_stack((np.ones(len(y)), x))
    n, k = design.shape
    if not np.isfinite(design).all() or not np.isfinite(y).all() or not 0 <= lag < n or n <= k:
        raise ValueError("Invalid data or lag")
    beta, _, rank, _ = np.linalg.lstsq(design, y, rcond=None)
    if rank != k or np.var(y) == 0:
        raise ValueError("Degenerate model")
    resid = y - design @ beta
    # Project the score onto the intercept before summing autocovariances.
    influence = resid * (design @ np.linalg.inv(design.T @ design)[:, 0])
    variance = influence @ influence
    for j in range(1, lag + 1):
        variance += 2 * (1 - j / (lag + 1)) * (influence[j:] @ influence[:-j])
    se = sqrt(variance * n / (n - k))
    if not se > 0:
        raise ValueError("Zero standard error")
    t = beta[0] / se
    width = NormalDist().inv_cdf(.975) * se
    annual = 25200
    return {"Annual Alpha %": beta[0] * annual, "Alpha T Statistic": t,
            "Alpha P Value": erfc(abs(t) / sqrt(2)),
            "Alpha Lower 95 %": (beta[0] - width) * annual,
            "Alpha Upper 95 %": (beta[0] + width) * annual,
            "R Squared": 1 - resid @ resid / (n * np.var(y)),
            "Annual Excess Return %": y.mean() * annual,
            "Factor Contribution PP": x.mean().to_numpy() @ beta[1:] * annual,
            **dict(zip(("Beta " + col for col in x), beta[1:]))}


def run(paths, three, six):
    rows = []
    for (strategy, limit, rule), group in paths.groupby(["Strategy", "Position_Limit", "Policy"]):
        asset = f"{strategy.removeprefix('SINGLE_')}_{limit}_{rule}"
        daily = group.set_index("Date", verify_integrity=True).sort_index()["Daily Return"]
        if len(daily) != 2766 or daily.isna().any():
            raise ValueError("Expected complete 2015–2025 returns")
        for model, fields in MODELS.items():
            factors = (three if model == "FF3" else six).set_index("Date", verify_integrity=True).sort_index()
            if not daily.index.equals(factors.index) or factors[fields + ["RF"]].isna().any().any():
                raise ValueError("Factor calendar or missing value")
            # First portfolio return starts at the open. Factors are close to close.
            y = (daily - factors.RF).iloc[1:]
            for lag in (5, 21, 63):
                rows.append({"Asset": asset, "Model": model, "Observations": len(y),
                             "HAC Lag": lag, **estimate(y, factors[fields].iloc[1:], lag)})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("paths", "three", "six", "output"):
        parser.add_argument(field)
    args = parser.parse_args()
    run(*map(pd.read_parquet, (args.paths, args.three, args.six))).to_csv(args.output, index=False)
