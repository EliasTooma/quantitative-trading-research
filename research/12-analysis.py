"""Rebuild the figure and check aggregate results. Requires Python 3 and matplotlib."""
from pathlib import Path
import csv
import matplotlib.pyplot as plt
root = Path(__file__).resolve().parent
def read(name):
    with (root / f'12-{name}.csv').open() as stream:
        return list(csv.DictReader(stream))
grid, pairs, periods = map(read, ['frequency','paired','periods'])
labels = ['1','3','5','10','21']
assert [r['Frequency'] for r in grid] == [r['sessions'] for r in pairs] == labels
assert all(int(r['Strategies']) == 119 for r in grid + periods)
assert sum(int(r['Strategies']) for r in grid) == 595
assert sum(int(r[b+'_Annual_Return_Winners']) for b in ['SPY','QQQ'] for r in grid) == 0
assert [pairs[-1][k] for k in ('higher_cagr','higher_sharpe','cagr_delta_pp')] == ['99','100','0.7587']
assert len(periods)==25
for i, r in enumerate(grid):
    full = next(row for row in periods if row['Period']=='FULL_2015_2025' and row['Frequency']==labels[i])
    assert all(full[k]==r[k] for k in full if k!='Period')
    implied=100*((float(r['Median_Final_Equity'])/5000)**(252/2766)-1)
    assert abs(implied-float(r['Median_Annual_Return']))<0.000051
later=[r for r in periods if r['Period']=='LATER_2018_2025']
assert [r['Median_Annual_Return'] for r in later]==['-0.1036','1.5547','1.2471','2.5339','2.4974']
assert len(set(r['strategy'] for r in read('halt-replays') if r['sessions']=='1'))==23
top=read('top-sharpe')
assert len(top)==15 and all(r['sessions']=='21' for r in top)
assert top[0]['strategy']=='SINGLE_MEAN_REVERSION'
assert [float(r['sharpe']) for r in top]==sorted([float(r['sharpe']) for r in top],reverse=True)
fig,axes = plt.subplots(1,2,figsize=(10,4.6))
fig.subplots_adjust(left=.055,right=.97,bottom=.20,top=.74,wspace=.18)
fig.text(.05,.89,'Rebalancing frequency and portfolio returns',fontsize=17,weight='bold',color='#15324a')
fig.text(.05,.81,'Median annualized return (%)   /   119 matched strategies   /   2015–2025',color='#466174')
def values(rows):
    assert [r['Frequency'] for r in rows]==labels
    return [float(r['Median_Annual_Return']) for r in rows]
y=values(grid)
assert max(y)==y[-1]==3.2413
a,b=axes
a.bar(labels,y,color=['#9eb5c8']*3+['#254c78','#067d70'],width=.67)
for i,v in enumerate(y): a.text(i,v+.09,f'{v:.4f}%',ha='center',fontsize=10)
a.set(ylim=(0,4),xlabel='Sessions between rebalances',yticks=[])
for n,color in zip(['10','21'],['#254c78','#067d70']):
    vals=[float(r['Median_Annual_Return']) for r in periods if r['Frequency']==n and r['Period'] in ('2015_2019','2020_2022','2023_2025')]
    assert vals==([.6282,3.3910,5.0991] if n=='10' else [2.5262,.2069,7.0057])
    b.bar([i+(-.18 if n=='10' else .18) for i in range(3)],vals,width=.35,label=n+' sessions',color=color)
    for i,v in enumerate(vals): b.text(i+(-.18 if n=='10' else .18),v+.16,f'{v:.4f}',ha="center",fontsize=8)
b.set(xticks=[0,1,2],xticklabels=['2015–19','2020–22','2023–25'],yticks=[],ylim=(0,8.3))
b.legend(frameon=False,loc='upper left',fontsize=9)
for ax in axes:
    for side in ['top','left','right']: ax.spines[side].set_visible(False)
    ax.spines['bottom'].set_color('#b2c1cb')
    ax.tick_params(length=0,pad=7)
fig.text(.05,.035,'Stock V4   /   43K.8G   /   Historical simulations with continuous portfolios across subperiods',fontsize=9,color='#466174')
out=root.parent/'Charts'
out.mkdir(exist_ok=True)
plt.rcParams['svg.hashsalt']='stock-v4-12'
fig.savefig(out/'61-frequency.svg',metadata={'Date':None})
