"""Verify the published tables and plot the full grid. Run with assertions enabled."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
spec = json.loads((root / "16-specification.json").read_text())
df = pd.read_csv(root / "16-results.csv", float_precision="round_trip")
dates = pd.read_csv(root / "16-drawdowns.csv", parse_dates=["Peak", "Trough", "Recovery"])
keys = ["Strategy", "Position Limit", "Policy"]
expected = pd.MultiIndex.from_product([spec[k] for k in ("strategies", "position_limits", "policies")])
assert len(df) == len(dates) == 96 and df.Reused.sum() == 4
assert df.set_index(keys).index.sort_values().equals(expected.sort_values())
df = df.merge(dates, on=keys + ["Reused"], validate="one_to_one")
assert len(df) == 96 and (df.Peak < df.Trough).all() and (df.Trough < df.Recovery).all()
assert df["Peak to recovery sessions"].max() == 1193
np.testing.assert_allclose(((df["Final Equity"]/5000)**(252/2766)-1)*100, df["Annual Return %"], atol=1e-8, rtol=0)
assert not df[["Beat SPY","Beat QQQ"]].any().any()
metrics = ["Annual Return %", "Sharpe", "Maximum Drawdown %"]
base = df[df.Policy == "ORIGINAL_EXPOSURE"].set_index(keys[:2])
alt = df[df.Policy != "ORIGINAL_EXPOSURE"].set_index(keys[:2])
delta = alt[metrics] - base[metrics].reindex(alt.index)
for col, name, up, down in zip(metrics, ["Return Change PP","Sharpe Change","Drawdown Change PP"], [78,38,0], [0,40,78]):
    np.testing.assert_allclose(delta[col], alt[name], atol=1e-8, rtol=0)
    assert (delta[col] > 1e-8).sum() == up and (delta[col] < -1e-8).sum() == down
dynamic = delta[alt.Policy == "DYNAMIC"]
assert (dynamic[metrics[0]] > 0).all() and (dynamic[metrics[2]] < 0).all()
assert (dynamic.Sharpe > 1e-8).sum() == 1
print("96 configurations verified. Changes relative to the same strategy and limit:")
print(delta.groupby(alt.Policy).median().round(4))

fig, axes = plt.subplots(2,3,figsize=(14,7.6))
fig.subplots_adjust(top=.79,bottom=.12,left=.115,right=.985,wspace=.13,hspace=.35)
ink = "#17344b"
fig.text(.025,.926,"How position limits and exposure requests interact",fontsize=22,weight="bold",color=ink)
fig.text(.025,.865,"2015–2025    /    Columns show maximum holdings. Darker cells indicate better outcomes within each metric.",fontsize=12,color=ink)
for i,(strategy,label) in enumerate(zip(spec["strategies"],["Mean reversion","Risk sector"])):
    for j,(metric,title) in enumerate(zip(metrics,["Annual return (%)","Sharpe ratio","Maximum drawdown (%)"])):
        ax = axes[i,j]
        grid = df[df.Strategy == strategy].pivot(index="Policy",columns="Position Limit",values=metric).loc[list(spec["policies"])]
        lo, hi = df[metric].min(), df[metric].max()
        ax.imshow(grid,cmap="Blues",vmin=lo,vmax=hi,aspect="auto")
        for (y,x),v in np.ndenumerate(grid.to_numpy()):
            ax.text(x,y,format(v,".3f" if j==1 else ".2f"),ha="center",va="center",color="white" if v>lo+.57*(hi-lo) else ink)
        ax.set_xticks(range(6),grid.columns)
        ax.set_yticks(range(8),["Original","60%","70%","80%","90%","95%","100%","Dynamic"] if j==0 else [""]*8)
        ax.tick_params(length=0,pad=5,colors=ink)
        ax.spines[:].set_visible(False)
        ax.set_title((label+"   /   " if j==0 else "")+title,loc="left",color=ink,weight="bold",pad=8)
fig.text(.025,.029,"At six holdings, the 15% stock cap limits exposure to 90%. The 95% and 100% requests reuse the 90% result for each strategy.",color=ink,fontsize=11)
fig.savefig(root.parent / "Charts/73-study-16-grid.png",dpi=130)
