"""Check saved summaries and plot full-precision medians for Cell 43K.8I.3 output."""
from pathlib import Path
import argparse
import csv
import json
import statistics

ROOT = Path(__file__).resolve().parent

def read(name):
    with (ROOT / name).open(newline="") as f:
        return list(csv.DictReader(f))

def verify():
    rows = read("15-results.csv")
    agg = read("15-aggregate.csv")
    policies = read("15-policies.csv")
    regimes = read("15-regimes.csv")
    summary = json.loads((ROOT / "15-validation.json").read_text())
    strategies = {r["Strategy"] for r in rows}
    names = {r["Policy"] for r in policies}
    assert len(strategies) == 9 and len(names) == 10
    assert len(rows) == 90
    assert {(r["Strategy"], r["Policy"]) for r in rows} == {(s,p) for s in strategies for p in names}
    assert sum(r["Execution Status"] == "SIMULATED" for r in rows) == 67
    assert sum(r["Execution Status"] == "IDENTICAL_TARGET_REUSE" for r in rows) == 23
    assert sum(int(r["Scheduled Rebalances"]) for r in regimes) == 132
    assert summary["completed_configurations"] == 90
    assert len(agg) == 10 and {r["Policy"] for r in agg} == names
    for a in agg:
        group = [r for r in rows if r["Policy"] == a["Policy"]]
        for col, metric, tol in [("Annual Return %","Median Return",.0006),("Sharpe","Median Sharpe",.0006),("Maximum Drawdown %","Median Drawdown",.0051),("Mean Exposure %","Median Exposure",.0051)]:
            assert abs(statistics.median(float(r[col]) for r in group)-float(a[metric])) <= tol, (a["Policy"],col)
    for name,n in [("15-detailed.csv",20),("15-top-return.csv",15),("15-top-sharpe.csv",15),("15-best-sharpe.csv",9)]:
        assert len(read(name)) == n
    print("Rounded aggregate reconciliation: PASS")
    counts = read("15-position-count-audit.csv")
    assert len(counts) == 357 and len(regimes) == 3
    assert sum(int(r["Sessions per Strategy"]) for r in regimes) == 2766
    universe = {r["Strategy"] for r in counts}
    assert len(universe) == 119
    for r in regimes:
        group = [c for c in counts if c["Regime"] == r["Regime"]]
        assert len(group) == int(r["Strategies"]) == 119
        assert {c["Strategy"] for c in group} == universe
        assert {c["Observations"] for c in group} == {r["Sessions per Strategy"]}
        assert max(int(c["Maximum Positions"]) for c in group) == int(r["Maximum Positions"])
        mean = statistics.mean(float(c["Mean Positions"]) for c in group)
        assert round(mean, 4) == float(r["Mean Positions"])

    full = read("15-full-results.csv")
    medians = read("15-full-aggregate.csv")
    assert len(full) == 90 and len(medians) == 10
    assert [m["Policy"] for m in medians] == [a["Policy"] for a in agg]
    metrics = {"Median Return": "Annual Return %", "Median Sharpe": "Sharpe",
               "Median Drawdown": "Maximum Drawdown %", "Median Exposure": "Mean Exposure %"}
    for a, m in zip(agg, medians):
        group = [r for r in full if r["Policy"] == m["Policy"]]
        assert len(group) == 9 and {r["Strategy"] for r in group} == strategies
        for label, field in metrics.items():
            value = statistics.median(float(r[field]) for r in group)
            assert value == float(m[label.replace(" ", "_")])
            assert round(value, 4) == float(a[label])
    print("Regime counts and full-precision chart medians: PASS")
    return medians

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, default=None)
    args = p.parse_args()
    agg = verify()
    if args.output:
        import matplotlib.pyplot as plt
        args.output.mkdir(parents=True, exist_ok=True)
        for metric in ["Median Return","Median Sharpe","Median Drawdown","Median Exposure"]:
            fig, ax = plt.subplots(figsize=(9,5))
            ax.barh([r["Policy"] for r in agg], [float(r[metric.replace(" ", "_")]) for r in agg])
            ax.invert_yaxis()
            ax.set_title(metric + " by policy")
            fig.tight_layout()
            fig.savefig(args.output / (metric.lower().replace(" ","-") + ".svg"))
            plt.close(fig)

if __name__ == "__main__":
    main()
