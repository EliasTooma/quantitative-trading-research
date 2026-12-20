"""Check all public comparisons and regenerate the paired-return chart."""
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parent
a=pd.read_csv(root/'18-results.csv')
assert len(a)==1104 and not a.duplicated(['Strategy','Policy','Position Limit','Benchmark','Cash Policy']).any()
def eq(a,b):
    np.testing.assert_allclose(a,b,atol=1e-8,rtol=0)
eq(a[['Equity Weight %','Cash Weight %','Receivable Weight %']].sum(axis=1),100)
for label in ['Strategy','Matched']:
    eq(((a[label+' Final Equity']/5000)**(252/2766)-1)*100,a[label+' CAGR %'])
for metric,gap,win in [('CAGR %','Excess CAGR PP','Beat Matched Return'),('Sharpe RF','Sharpe Difference','Beat Matched Sharpe'),('Drawdown %','Drawdown Improvement PP','Smaller Drawdown')]:
    eq(a['Strategy '+metric]-a['Matched '+metric],a[gap])
    assert ((a[gap]>0)==a[win]).all()
assert (a[['Beat Matched Return','Beat Matched Sharpe','Smaller Drawdown']].all(axis=1)==a['Triple Winner']).all()
agg=pd.read_csv(root/'18-summary.csv').set_index(['Benchmark','Cash Policy'])
for key,g in a.groupby(['Benchmark','Cash Policy']):
    excess=g['Excess CAGR PP']
    eq(agg.loc[key].values,[len(g),g['Strategy CAGR %'].mean(),g['Matched CAGR %'].mean(),excess.mean(),excess.median(),excess.max(),g['Beat Matched Return'].sum(),g['Beat Matched Sharpe'].sum(),g['Smaller Drawdown'].sum(),g['Triple Winner'].sum()])
strict=pd.read_csv(root/'18-prior-vintage.csv')
assert len(strict)==184
fig,axes=plt.subplots(1,2,figsize=(12,5.5),sharey=True)
fig.subplots_adjust(left=.095,right=.97,top=.74,bottom=.18,wspace=.10)
ink='#17344b'
for ax,sym in zip(axes,['SPY','QQQ']):
    g=a[(a.Benchmark==sym)&(a['Cash Policy']=='TREASURY_100')]
    h=strict[strict.Benchmark==sym]
    wins=int(g['Beat Matched Return'].sum())
    assert len(g)==len(h)==92 and (h['Excess CAGR PP']>0).sum()==wins and (h['Sharpe Difference']<=0).all()
    ax.axhline(0,lw=1,color=ink)
    for name,color,label in [('SINGLE_MEAN_REVERSION','#097568','Mean reversion'),('SINGLE_RISK_SECTOR','#b35325','Risk sector')]:
        sub=g[g.Strategy==name]
        ax.scatter(sub['Equity Weight %'],sub['Excess CAGR PP'],s=32,c=color,label=label,alpha=.75)
    ax.set_title(f'{sym}   /   {wins} of 92 ahead',loc='left',color=ink,weight='bold')
    ax.set_xlabel('Average stock exposure (%)',labelpad=8)
    ax.grid(axis='y',alpha=.18)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0,pad=6)
axes[0].set_ylabel('Annualized return gap (percentage points)')
fig.text(.045,.90,'Matching average exposure changes the SPY comparison',fontsize=19,color=ink,weight='bold')
fig.text(.045,.83,'Full Treasury yield, 2015–2025   |   Above zero means the strategy earned more.',color=ink)
fig.legend(*axes[0].get_legend_handles_labels(),loc='upper right',bbox_to_anchor=(.98,.865),ncol=2,frameon=False)
fig.savefig(root.parent/'Charts/76-study-18-exposure.png',dpi=140)
print(agg)
