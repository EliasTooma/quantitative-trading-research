"""Reproduce aggregate diagnostic charts; does not rerun backtests."""
from pathlib import Path
import argparse
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("diversification_charts"))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(Path(__file__).with_name("10-diversification-results.csv"))
    policies = ["ORIGINAL", "REWEIGHT_ONLY", "MAX_6", "MAX_8", "MAX_10", "MAX_12", "MAX_15", "MAX_20"]
    strategies = ["SINGLE_MEAN_REVERSION", "SINGLE_RISK_SECTOR"]
    assert len(df) == 16 and not df.duplicated(["strategy", "policy"]).any()
    assert set(zip(df.strategy, df.policy)) == {(s,p) for s in strategies for p in policies}
    metrics = [(42,"sharpe"),(43,"max_drawdown_pct"),(45,"annual_return_pct"),(46,"mean_exposure_pct"),(47,"final_equity"),(48,"volatility_pct"),(49,"mean_positions"),(50,"costs"),(51,"orders")]
    for number, metric in metrics:
        assert df[metric].notna().all()
        ax = df.pivot(index="policy", columns="strategy", values=metric).reindex(index=policies, columns=strategies).plot.bar(figsize=(10,5), title=metric)
        ax.set_ylabel(metric)
        ax.figure.tight_layout()
        ax.figure.savefig(args.output / f"{number}-{metric}.svg")
        plt.close(ax.figure)
    ax = pd.DataFrame({"completed":[14,16],"blocked":[2,0]}, index=["Initial","Reconciled"]).plot.bar(stacked=True, title="Accounting reconciliation")
    ax.figure.tight_layout()
    ax.figure.savefig(args.output / "44-reconciliation.svg")
    plt.close(ax.figure)

if __name__ == "__main__":
    main()
