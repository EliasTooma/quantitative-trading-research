"""Reproduce the nine aggregate execution-stress figures."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "research/11-execution-stress-results.csv")
assert len(df) == 16 and df.Scenario.is_unique
params = pd.read_csv(ROOT / "research/11-stress-parameters.csv")
assert set(params.Scenario) == set(df.Scenario)
specs = [
(52,"Mean_Annual_Return","Annual return (%)",None),
(53,"Mean_Sharpe","Sharpe",None),
(54,"Mean_Drawdown","Drawdown (%)",None),
(55,"Mean_Trading_Costs","Trading costs",None),
(56,"Qualified_Strategies","Qualified strategies",None),
(57,"Mean_Annual_Return","Delay sensitivity (%)","DELAY"),
(58,"Mean_Annual_Return","Frequency sensitivity (%)","FREQUENCY"),
(59,"Mean_Return_Change","Return change (percentage points)",None),
(60,"Mean_Risk_Free_Sharpe","Risk-free-adjusted Sharpe",None)]
def main():
    out = ROOT / "Charts"
    out.mkdir(exist_ok=True)
    for number, metric, title, category in specs:
        data = df if category is None else df[df.Category.isin([category,"BASELINE"])]
        fig, ax = plt.subplots(figsize=(10, max(3,len(data)*.35)))
        ax.barh(data.Scenario,data[metric])
        ax.invert_yaxis()
        ax.set_xlabel(title)
        ax.set_title(title + " — recent diagnostic")
        fig.tight_layout()
        fig.savefig(out / f"{number}-stock-v4-execution-stress.svg")
        plt.close(fig)
if __name__ == "__main__":
    main()
