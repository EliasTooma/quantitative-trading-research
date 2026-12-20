"""Reconcile exposure comparisons and plot calendar-year gaps."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parent
keys=['Strategy','Position Limit','Policy','Benchmark']
def read(name):
    return pd.read_csv(root/f'19-{name}.csv').set_index(keys)
r=read('results')
a=read('annual')
s=read('consistency')
v=read('prior-vintage').loc[r.index]
assert r.index.is_unique and len(r)==len(v)==len(s)==10 and len(a)==110
def eq(x,y):
    np.testing.assert_allclose(x,y,rtol=0,atol=1e-8)
eq(r['Exposure Timing Difference PP']+r['Residual Advantage PP'],r['Total Static Advantage PP'])
eq(r['Strategy CAGR %']-r['Dynamic Benchmark CAGR %'],r['Residual Advantage PP'])
eq(a['Strategy Return %']-a['Matched Return %'],a['Excess Return PP'])
assert ((a['Excess Return PP']>0)==a.Winner).all()
for name,col in [('Beat Dynamic Return','Residual Advantage PP'),('Beat Dynamic Sharpe','Sharpe Difference'),('Smaller Drawdown','Drawdown Improvement PP')]:
    assert (r[name]==(r[col]>0)).all() and ((v[col]>0)==r[name]).all()
assert (r['Triple Winner']==r[['Beat Dynamic Return','Beat Dynamic Sharpe','Smaller Drawdown']].all(axis=1)).all()
a=a.sort_index()
for k,g in a.groupby(level=keys):
    x=g['Excess Return PP']
    eq(s.loc[k].values,[11,g.Winner.sum(),x.mean(),x.min(),x.max()])
    for field,out in [('Strategy','Strategy'),('Matched','Dynamic')]:
        eq(5000*np.prod(1+g[field+' Return %']/100),r.loc[k,out+' Final Equity'])
mat=a.reset_index().pivot(index=keys,columns='Year',values='Excess Return PP')
fig,axs=plt.subplots(2,1,figsize=(13,6.9))
fig.subplots_adjust(top=.78,bottom=.09,hspace=.42,left=.205,right=.975)
ink='#17344b'
for ax,sym in zip(axs,['SPY','QQQ']):
    m=mat.xs(sym,level='Benchmark')
    labels=[('Mean reversion' if 'MEAN' in x else 'Risk sector')+f'  {n} / {y[4:]}%' for x,n,y in m.index]
    ax.imshow(m,cmap='BrBG',vmin=-30,vmax=30,aspect='auto')
    for (i,j),x in np.ndenumerate(m.values):
        ax.text(j,i,f'{x:+.1f}',ha='center',va='center',color='white' if abs(x)>16 else '#102536',fontsize=10)
    ax.set_xticks(range(11),m.columns)
    ax.set_yticks(range(5),labels)
    ax.set_title('Daily exposure match   /   '+sym,loc='left',weight='bold',color=ink)
    ax.tick_params(length=0,pad=6)
    ax.spines[:].set_visible(False)
fig.text(.036,.91,'Yearly leads and shortfalls changed sign',size=21,weight='bold',color=ink)
fig.text(.036,.853,'Strategy minus matched fund in percentage points. Teal indicates a lead. Labels show the holdings limit and requested exposure floor.',color=ink,fontsize=11)
fig.savefig(root.parent/'Charts/77-study-19-annual.png',dpi=145)
print(s)
