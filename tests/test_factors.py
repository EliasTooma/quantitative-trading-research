import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from tools.factors import MODELS, estimate


class FactorTests(unittest.TestCase):
    def test_full_covariance_reference(self):
        rng = np.random.default_rng(47)
        x = pd.DataFrame(rng.normal(size=(120, 3)), columns=list("ABC"))
        y = .002 + x.A * .15 + rng.normal(size=120) * .01
        design = np.column_stack((np.ones(len(y)), x))
        inv = np.linalg.inv(design.T @ design)
        beta = inv @ design.T @ y
        scores = design * (y.to_numpy() - design @ beta)[:, None]
        for lag in (5, 21, 63):
            distances = np.abs(np.subtract.outer(np.arange(len(y)), np.arange(len(y))))
            kernel = np.maximum(0, 1 - distances / (lag + 1))
            cov = inv @ scores.T @ kernel @ scores @ inv * 120 / 116
            out = estimate(y, x, lag)
            self.assertAlmostEqual(out["Alpha T Statistic"], beta[0] / np.sqrt(cov[0, 0]))
            self.assertAlmostEqual(out["Beta A"], beta[1])

    def test_invalid_inputs(self):
        for values in ([1, 1, 1, 1], [1, 2, np.nan, 4]):
            with self.assertRaises(ValueError):
                estimate(np.arange(4), pd.DataFrame({"x": values}), 1)

    def test_results(self):
        frame = pd.read_csv(Path(__file__).resolve().parents[1] / "research/factor-estimates.csv")
        self.assertEqual(frame.Asset.nunique(), 5)
        self.assertEqual(set(frame.Model), set(MODELS))
        self.assertTrue((frame.Observations == 2765).all())
        self.assertTrue((frame["Alpha P Value"].between(.05, 1)).all())
        np.testing.assert_allclose(frame["Annual Excess Return %"],
                                   frame["Annual Alpha %"] + frame["Factor Contribution PP"], atol=1e-10)
        for (_, model), group in frame.groupby(["Asset", "Model"]):
            self.assertEqual(sorted(group["HAC Lag"]), [5, 21, 63])
            for col in ["Annual Alpha %", *["Beta " + f for f in MODELS[model]]]:
                self.assertEqual(group[col].nunique(), 1)
        primary = frame[(frame.Model == "FF5_MOM") & (frame["HAC Lag"] == 21)]
        self.assertEqual(len(primary), 5)
        self.assertTrue((primary["Alpha Lower 95 %"] < 0).all())
        self.assertAlmostEqual(primary["Annual Alpha %"].max(), 4.572099315642944)
