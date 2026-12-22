"""Cross-study invariants from published portfolio summaries."""
import hashlib
import json
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from tools.explorer import build

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "research"
K = ["Strategy", "Position Limit", "Policy"]
B = K + ["Benchmark"]


def table(name):
    return pd.read_csv(R / f"{name}.csv")


def same(left, right):
    if not left.index.equals(right.index):
        raise AssertionError("Mismatched portfolio keys")
    np.testing.assert_allclose(left, right, atol=1e-8, rtol=0, equal_nan=False)


class ResearchTests(unittest.TestCase):
    def test_manifest(self):
        hashes = json.loads((R / "15-publication-manifest.json").read_text())
        self.assertEqual(len(hashes), 8)
        for name, expected in hashes.items():
            self.assertEqual(hashlib.sha256((R / name).read_bytes()).hexdigest(), expected, name)

    def test_zero_cash_control(self):
        a = table("16-results").set_index(K, verify_integrity=True).sort_index()
        b = table("17-results").query(" `Cash Policy` == 'CASH_ZERO' ").set_index(K, verify_integrity=True).sort_index()
        self.assertEqual((len(a), int(a.Reused.sum())), (96, 4))
        for field in ["Final Equity", "Annual Return %", "Maximum Drawdown %"]:
            same(a[field], b[field])

    def test_vintage_timing(self):
        t = table("17-rate-timing")
        self.assertEqual(len(t), 2765)
        self.assertTrue(t.start.is_unique and t.start.is_monotonic_increasing)
        self.assertEqual(t.end.tolist()[:-1], t.start.tolist()[1:])
        self.assertTrue((t.prior_available < t.start).all())
        self.assertTrue(((pd.to_datetime(t.start) - pd.to_datetime(t.prior_obs)).dt.days >= 3).all())
        self.assertEqual(int((t.rate_change_bp != 0).sum()), 410)

    def test_exposure_matching(self):
        a = table("17-results").query("~Reused").set_index(K + ["Cash Policy"], verify_integrity=True)
        b = table("18-results")
        self.assertEqual(len(b), 1104)
        for fund in ["SPY", "QQQ"]:
            sub = b[b.Benchmark == fund].set_index(K + ["Cash Policy"], verify_integrity=True)
            self.assertEqual(len(sub), 552)
            same(sub["Strategy CAGR %"], a.loc[sub.index, "Annual Return %"])
        full = b[b["Cash Policy"] == "TREASURY_100"].set_index(B, verify_integrity=True)
        daily = table("19-results").set_index(B, verify_integrity=True)
        same(daily["Static Benchmark CAGR %"], full.loc[daily.index, "Matched CAGR %"])
        same(daily["Strategy CAGR %"], full.loc[daily.index, "Strategy CAGR %"])

    def test_headline(self):
        daily = table("19-results").set_index(B, verify_integrity=True)
        stats = table("20-statistical_summary").set_index(B, verify_integrity=True)
        self.assertEqual(len(stats), 10)
        same(daily["Residual Advantage PP"].sort_index(), stats["Full Sample Advantage PP"].sort_index())
        spy, qqq = (daily.xs(f, level="Benchmark") for f in ("SPY", "QQQ"))
        self.assertEqual(set(spy.index), set(qqq.index))
        self.assertTrue((spy["Residual Advantage PP"] > 0).all())
        self.assertTrue((spy["Drawdown Improvement PP"] < 0).all())
        self.assertTrue((qqq["Residual Advantage PP"] < 0).all())
        self.assertTrue((daily["Sharpe Difference"] < 0).all())
        self.assertTrue((stats["Holm Adjusted P"] > .05).all())
        self.assertTrue(((stats["Bootstrap Lower 95 PP"] < 0) & (stats["Bootstrap Upper 95 PP"] > 0)).all())
        example = stats.loc[("SINGLE_MEAN_REVERSION", 6, "MIN_90", "SPY")]
        for field, number in zip(["Full Sample Advantage PP", "Bootstrap Lower 95 PP", "Bootstrap Upper 95 PP"], [2.40, -4.68, 10.20]):
            self.assertAlmostEqual(example[field], number, places=2)

    def test_viewer(self):
        self.assertLessEqual(table("19-annual")["Excess Return PP"].abs().max(), 45)
        self.assertEqual((ROOT / "explorer.html").read_text(encoding="utf8"), build())
