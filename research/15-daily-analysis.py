"""Analyze the private Study 15 reconstruction without rerunning the trading engine.

Run python research/15-daily-analysis.py ARCHIVE.zip from the repository root.
Requires pandas, NumPy, PyArrow and Matplotlib. Only aggregate outputs are written.
"""
import argparse
import hashlib
import io
import json
import zipfile
from itertools import combinations
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter
import numpy as np
import pandas as pd

ARCHIVE_HASH = "43d06ed8dae20edf8ef24ec85c7dbfd7dbe61baf730d5e7a69e847d8e1ed1d5a"
BASE = Path(__file__).resolve().parent
START = 5000.0
NAMES = ["MEAN_REVERSION", "PULLBACK", "RECOVERY", "RISK_SECTOR",
         "SECTOR_BALANCED", "SECTOR_GROWTH", "SECTOR_LOW_VOL", "SECTOR_SCORE", "STRICT_TREND"]


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != ARCHIVE_HASH:
        raise ValueError("Expected the verified December 16 reconstruction")
    with zipfile.ZipFile(path) as z:
        manifest = json.loads(z.read("sha256_manifest.json"))
        if len(manifest) != 72 or any(hashlib.sha256(z.read(k)).hexdigest() != h
                                      for k, h in manifest.items()):
            raise ValueError("Archive manifest mismatch")
        idx = pd.read_csv(io.BytesIO(z.read("index.csv")))
        calendar = pd.read_csv(io.BytesIO(z.read("calendar.csv")), parse_dates=["Date"])
        dates = pd.DatetimeIndex(calendar.Date)
        assert len(dates) == 2766 and dates.is_unique and dates.is_monotonic_increasing
        paths = {}
        for f in idx.file.unique():
            t = pd.read_parquet(io.BytesIO(z.read(f)))
            assert t.index.equals(dates) and (t.Equity > 0).all()
            paths[f] = t.Equity.to_numpy()
        assert len(paths) == 67 and len(idx) == 90
    return dates, idx, paths


def episode(dates, equity):
    values = np.r_[START, equity]
    dd = 100 * (values / np.maximum.accumulate(values) - 1)
    trough = int(dd.argmin())
    peak = int(np.flatnonzero(values[:trough + 1] == values[:trough + 1].max())[-1])
    hits = np.flatnonzero(values[trough + 1:] >= values[peak])
    recovery = trough + 1 + int(hits[0]) if hits.size else None
    def date(i):
        return dates[i - 1].date().isoformat() if i else "Initial capital"
    return dd[1:], {
        "Peak": date(peak), "Trough": date(trough), "Maximum Drawdown %": dd[trough],
        "Recovery": date(recovery) if recovery else "Open at end",
        "Peak to trough sessions": trough - peak,
        "Trough to recovery sessions": recovery - trough if recovery else "",
        "Peak to recovery sessions": recovery - peak if recovery else "",
        "Final Equity": equity[-1],
    }


def main(archive):
    dates, idx, paths = load(archive)
    pairs = [(x, y) for x, y in combinations(paths, 2)
             if np.max(np.abs(paths[x] - paths[y])) < 0.01]
    assert len(pairs) == 9 and len({f for pair in pairs for f in pair}) == 18
    print(len(paths) - len(pairs), "equity groups at the one-cent threshold")
    reference = pd.read_csv(BASE / "15-full-results.csv", float_precision="round_trip")
    ref = reference.set_index(["Strategy", "Policy"], verify_integrity=True)
    rows, series = [], {}
    for row in idx.itertuples():
        key = row.strategy, row.policy
        expected = ref.loc[key]
        assert expected["Effective Policy"] == row.effective_policy
        assert expected["Simulation Type"] == row.status
        equity = paths[row.file]
        dd, result = episode(dates, equity)
        for field in ("Maximum Drawdown %", "Final Equity"):
            np.testing.assert_allclose(result[field], expected[field], rtol=0, atol=1e-8)
        rows.append({"Strategy": row.strategy, "Policy": row.policy,
                     "Effective Policy": row.effective_policy, **result})
        series[key] = equity, dd
    assert set(series) == set(ref.index)
    table = pd.DataFrame(rows)
    table.to_csv(BASE / "15-drawdown-episodes.csv", index=False, float_format="%.12g")
    chart(dates, series, False)
    chart(dates, series, True)


def chart(dates, series, drawdown):
    ink, muted, original, bull = "#142e40", "#465f70", "#12649c", "#b64413"
    fig, axes = plt.subplots(3, 3, figsize=(14, 10), dpi=150)
    fig.subplots_adjust(left=.063, right=.98, top=.827, bottom=.105, wspace=.23, hspace=.52)
    title = "Daily drawdown from the prior peak" if drawdown else "Daily value of a $5,000 portfolio"
    fig.text(.038, .952, "STUDY 15    /    RECONSTRUCTED DAILY RESULTS    /    2015–2025",
             fontsize=11, weight="bold", color=muted)
    fig.text(.038, .896, title, fontsize=24, color=ink, weight="bold")
    handles = [Line2D([], [], color=color, lw=2.8, label=name)
               for color, name in [(original, "Original"), (bull, "BULL_90")]]
    fig.legend(handles=handles, ncol=2, loc="upper right", bbox_to_anchor=(.985,.935),
               frameon=False, fontsize=13)
    for ax, name in zip(axes.flat, NAMES):
        key = "SINGLE_" + name
        x, y = [series[key, pol][int(drawdown)] for pol in ("ORIGINAL", "BULL_90")]
        same = np.array_equal(x, y)
        ax.set_title(name.replace("_", " ").lower().capitalize().replace("low vol", "low volatility"),
                     loc="left", color=ink, weight="bold", fontsize=13, pad=10)
        if same:
            ax.text(1, 1.06, "Same path", color=muted, ha="right", transform=ax.transAxes, fontsize=10)
        ax.set_xlim(dates[0], dates[-1])
        ax.set_ylim((-50, 1) if drawdown else (2000, 17000))
        ax.set_yticks([0,-20,-40] if drawdown else [5000,10000,15000])
        ax.yaxis.set_major_formatter(FuncFormatter(
            lambda v, _: f"{v:.0f}%" if drawdown else f"${v/1000:.0f}k"))
        ax.set_xticks(pd.to_datetime(["2015-01-02", "2018-01-02", "2021-01-04", "2024-01-02", "2025-12-31"]))
        ax.set_xticklabels(["2015", "2018", "2021", "2024", "’25"])
        ax.tick_params(labelsize=10, length=0, pad=5, colors=muted)
        ax.spines[:].set_visible(False)
        ax.grid(axis="y", color="#d3dfe5", lw=.8)
        for arr, color in [(x, original)] + ([] if same else [(y, bull)]):
            ax.plot(dates, arr, color=color, linewidth=1.05, alpha=.95)
            i = int(arr.argmin()) if drawdown else -1
            ax.scatter(dates[i], arr[i], color=color, s=28, edgecolors="white",
                       linewidths=.6, clip_on=False, zorder=4)
    foot = ("Dots mark the deepest decline for each series. The first peak starts at $5,000."
            if drawdown else "Dots mark the ending balance. Each portfolio begins with $5,000 before the first session.")
    fig.text(.038, .037, foot + "  Same path = original targets reused.", color=muted, fontsize=11)
    target = BASE.parent / "Charts"
    target.mkdir(exist_ok=True)
    fig.savefig(target / ("72-study-15-drawdown.png" if drawdown else "71-study-15-equity.png"))
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    main(parser.parse_args().archive)
