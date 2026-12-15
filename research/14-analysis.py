"""Verify saved capital deployment results and regenerate figure 63 from the repository."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
def read(name):
    return pd.read_csv(root / (name + '.csv'), float_precision='round_trip')

def match(x, y):
    np.testing.assert_allclose(x, y, atol=1e-7, rtol=1e-10, equal_nan=True)

a = read('14-results')
agg = read('14-aggregate').set_index('Policy')
target = read('14-target-audit').set_index('Strategy', verify_integrity=True)
keys = ['Strategy', 'Frequency']
execution = read('14-execution-audit').set_index(keys, verify_integrity=True).sort_index()
prior = read('12-portfolios').set_index(keys, verify_integrity=True).sort_index()
history = read('13-portfolios')
control = history[(history.Scenario=='COMBINED_21') & (history.Frequency==21)].set_index('Strategy')
assert len(target)==119 and len(execution)==595 and execution.index.equals(prior.index)
assert set(target.index)==set(execution.index.get_level_values('Strategy'))
match(execution['Actual All Session Exposure %'], prior['Mean Exposure %'])
match(execution['Target Minus Actual PP'], execution['Mean Scheduled Target %']-execution['Actual Scheduled Close Exposure %'])
match(execution['Target Minus Deployable PP'], execution['Mean Scheduled Target %']-execution['Scheduled Deployable Exposure %'])
np.testing.assert_allclose(target['Mean Target Exposure %'].mean(),44.154474,atol=0.000001,rtol=0)
assert len(a)==56 and a.Frequency.eq(21).all() and a['Industry Cap %'].eq(30).all()
assert not a.duplicated(['Policy','Strategy']).any()
base=a[a.Policy=='ORIGINAL'].set_index('Strategy')
assert len(base)==7 and len(agg)==8 and set(agg.index)==set(a.Policy)
fields=['Annual Return %','Sharpe','Maximum Drawdown %','Final Equity']
match(base[fields],control.loc[base.index,fields])
match(100*((a['Final Equity']/5000)**(252/2766)-1),a['Annual Return %'])
match(a[['Mean Exposure %','Mean Cash %','Mean Receivables %']].sum(axis=1),100)
match(a[fields[:3]].to_numpy()-base.loc[a.Strategy,fields[:3]].to_numpy(),
      a[['Return Change PP','Sharpe Change','Drawdown Change PP']])
medians=['Mean Scheduled Target %','Mean Exposure %','Mean Cash %',*fields[:3],
         'Costs','Final Equity','Return Change PP','Sharpe Change','Target Attainment %']
for policy, group in a.groupby('Policy'):
    assert set(group.Strategy)==set(base.index)
    match([len(group),*group[medians].median()],agg.loc[policy])
for policy in ['MIN_95','MIN_100']:
    high=a[a.Policy==policy].set_index('Strategy').sort_index()
    assert high['Target Attainment %'].eq(0).all()
    match(high[fields],a[a.Policy=='MIN_90'].set_index('Strategy').sort_index()[fields])
wins=a.loc[a.groupby('Strategy').Sharpe.idxmax()]
assert wins.Policy.eq('ORIGINAL').sum()==5
case=a[a.Policy=='MIN_80'].sort_values('Return Change PP')
assert case['Return Change PP'].gt(0).all() and case['Drawdown Change PP'].lt(0).all()
assert case['Sharpe Change'].gt(0).sum()==2
print('Passed 595 exposure checks, seven baseline comparisons, 56 annualized returns and eight policy summaries.')

plt.rcParams.update({'svg.hashsalt':'study14','font.size':10,'text.color':'#18334b'})
fig,(left,right)=plt.subplots(1,2,figsize=(11,5.6))
fig.subplots_adjust(left=.18,right=.96,top=.73,bottom=.18,wspace=.20)
fig.text(.035,.90,'What changed at the 80% target?',fontsize=19,weight='bold')
fig.text(.035,.82,'Change from each strategy’s original policy, in percentage points   /   2015–2025 simulations',fontsize=11)
names=case.Strategy.str.replace('SINGLE_','',regex=False).str.replace('_',' ').str.title()
for ax,values,title,color in [(left,case['Return Change PP'],'Annualized return gain','#067b74'),
                              (right,-case['Drawdown Change PP'],'Additional drawdown depth','#b04b20')]:
    bars=ax.barh(range(7),values,color=color,height=.58)
    ax.bar_label(bars,fmt='%.2f',padding=5,fontsize=9)
    ax.set_title(title,loc='left',weight='bold',fontsize=12)
    ax.set(yticks=range(7),yticklabels=names if ax is left else [],xticks=[],xlim=(0,values.max()*1.24))
    ax.tick_params(length=0,pad=8)
    ax.spines[:].set_visible(False)
fig.text(.035,.065,'Each panel uses its own scale. Longer orange bars indicate a deeper peak-to-trough decline.',fontsize=10)
out=root.parent/'Charts'
out.mkdir(exist_ok=True)
fig.savefig(out/'63-capital-deployment.svg',metadata={'Date':None})
