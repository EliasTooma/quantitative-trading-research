"""Verify reported primary tests and draw their paired bootstrap intervals."""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
root=Path(__file__).resolve().parent
keys=['Strategy','Position Limit','Policy','Benchmark']
def read(name):
    return pd.read_csv(root/f'20-{name}.csv').set_index(keys).sort_index()
def eq(x,y):
    np.testing.assert_allclose(x,y,atol=1e-8,rtol=0)
s=read('statistical_summary')
h=read('hac_tests')
b=read('bootstrap_tests')
assert len(s)==10 and s.index.is_unique and len(h)==len(b)==30
assert (h['HAC P Value']>.05).all()
assert (b['Bootstrap Lower 95 PP']<0).all() and (b['Bootstrap Upper 95 PP']>0).all()
eq(h[h['HAC Lag']==21]['HAC P Value'],s['HAC P Value'])
for side in ['Lower','Upper']:
    col=f'Bootstrap {side} 95 PP'
    eq(b[b['Block Length']==21][col],s[col])
for t in [s,read('prior-vintage')]:
    pv=t['HAC P Value'].to_numpy()
    order=np.argsort(pv)
    eq(t['Holm Adjusted P'].to_numpy()[order],np.minimum(1,np.maximum.accumulate(pv[order]*np.arange(10,0,-1))))
    assert not t['Holm Significant'].any() and (t['Bootstrap Lower 95 PP']<0).all() and (t['Bootstrap Upper 95 PP']>0).all()
for name,count,col in [('leave_one_year_out',11,'Positive Leave One'),('leave_two_years_out',55,'Positive Leave Two')]:
    a=read(name)
    assert len(a)==10*count
    eq((a['Residual Advantage PP']>0).groupby(level=keys).sum(),s[col])
roll=read('rolling_tests')
for w in ['1Y','3Y','5Y']:
    eq(roll[roll.Window==w]['Winning Windows %'],s[f'Rolling {w} Win %'])
assert len(read('subperiod_tests'))==50
fig,axs=plt.subplots(1,2,figsize=(12.6,5.4),sharex=True,sharey=True)
fig.subplots_adjust(top=.72,bottom=.20,left=.223,right=.97,wspace=.09)
ink='#183349'
for ax,sym,col in zip(axs,['SPY','QQQ'],['#117969','#a64d26']):
    t=s.xs(sym,level='Benchmark')
    y=np.arange(5)[::-1]
    ax.axvline(0,color='#738593',ls='--',lw=1.2)
    ax.hlines(y,t['Bootstrap Lower 95 PP'],t['Bootstrap Upper 95 PP'],color=col,lw=3)
    ax.scatter(t['Full Sample Advantage PP'],y,c=col,s=84,zorder=3,edgecolors='white')
    ax.set_yticks(y,[('Mean reversion' if 'MEAN' in k else 'Risk sector')+f'   {n} / {p[4:]}%' for k,n,p in t.index])
    ax.set_xticks([-15,-10,-5,0,5,10])
    ax.set_ylim(-.55,4.55)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0,pad=7,colors=ink)
    ax.set_title(f'Compared with matched {sym}',loc='left',weight='bold',color=ink)
fig.text(.043,.898,'All ten estimated ranges include zero',color=ink,size=21,weight='bold')
fig.text(.043,.826,'Dots show observed annualized return differences. Lines show 95% paired bootstrap intervals with 21-session blocks.',color=ink,size=11)
fig.text(.043,.055,'Rows show the holdings limit and exposure floor. Values are percentage points per year, 2015–2025.',size=10.5,color=ink)
fig.savefig(root.parent/'Charts/78-study-20-intervals.png',dpi=145)
print('Primary and sensitivity tables reconciled')
