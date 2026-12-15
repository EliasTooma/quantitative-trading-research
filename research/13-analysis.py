"""Check saved aggregates against study 12 and rebuild figure 62. Run with Python 3."""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

root = Path(__file__).resolve().parent
def read(name):
    return pd.read_csv(root / ('13-' + name + '.csv'))

g = read('grid')
s = read('summary').set_index('Scenario')
p = read('policies').set_index('Scenario')
effects = read('effects').set_index('Frequency')
leaders = read('leaders')
f = [1, 3, 5, 10, 21]
assert len(s) == len(p) == 9 and s.index.is_unique and set(s.index) == set(p.index)
assert set(g.Scenario) == set(p.index) and len(g) == 45
assert all(sorted(group.Frequency) == f for _, group in g.groupby('Scenario'))
assert g.Strategies.eq(119).all() and g.Strategies.sum() == 5355
assert (s[['Configurations', 'Matched_portfolios']] == 595).all().all()
assert (s.Daily_wins + s.Wins_21 + s.Ties == 119).all()
assert (s.Improved_Return + s.Reduced_Return <= 595).all()
assert (s[['Beat_SPY','Beat_QQQ']] == 0).all().all()
np.testing.assert_allclose(s.Mean_Cash + s.Mean_Exposure + s.Mean_Receivables, 100, atol=.00016, rtol=0)
base = g[g.Scenario=='BASELINE'].set_index('Frequency').sort_index()
prior = pd.read_csv(root/'12-frequency.csv').set_index('Frequency').sort_index()
fields = base.columns.intersection(prior.columns)
assert len(fields) == 8
pd.testing.assert_frame_equal(base[fields], prior[fields], check_dtype=False)
assert g[g.Scenario.isin(p.index[p.cost_multiplier==0])].Median_Costs.eq(0).all()
implied = 100*((g.Median_Final_Equity/5000)**(252/2766)-1)
np.testing.assert_allclose(implied, g.Median_Annual_Return, atol=.000051, rtol=0)
delta = g.pivot(index='Frequency',columns='Scenario',values='Median_Return_Change_PP')
for col, scenario in [('Cost_removal_pp','ZERO_COST'),('Settlement_pp','COMBINED_21'),('Combined_pp','ZERO_COST_COMBINED_21')]:
    pd.testing.assert_series_equal(effects[col], delta[scenario],check_names=False)
for rank, field, peak in [('return','Annual_pct','Highest_Return'),('sharpe','Sharpe','Highest_Sharpe')]:
    v = leaders[leaders.Ranking==rank][field]
    assert len(v)==15 and v.is_monotonic_decreasing and v.max()==s[peak].max()
# Check the additional saved-output tables and policy conversion.
import runpy
loader = runpy.run_path(str(root / '13-simulation.py'))['load_policies']
policies = loader(root / '13-policies.csv')
assert set(policies) == set(p.index)
for name, policy in policies.items():
    expected_cost = 0 if name.startswith('ZERO_COST') else 0.5 if name == 'HALF_COST' else 1
    delay = int(name.split('_')[-1]) if name[-1].isdigit() else None
    assert policy == dict(cost=expected_cost,
                          distribution=None if name == 'TERMINAL_21' else delay,
                          terminal=None if name == 'DISTRIBUTION_21' else delay)
full = read('full-cost-leaders')
assert len(full) == 15 and full.Sharpe.is_monotonic_decreasing
assert full.Frequency.eq(21).all() and full.Strategy.nunique() == 6
assert set(full.Scenario) == {'COMBINED_10','COMBINED_21','COMBINED_42'}
robust = read('robustness')
assert robust.Strategy.nunique() == len(robust) == 20
assert robust.Frequencies.eq(5).all() and robust.Median_Sharpe.is_monotonic_decreasing
corr = read('correlations').set_index('Metric')
assert corr.shape == (7,7) and corr.index.equals(corr.columns)
np.testing.assert_allclose(corr, corr.T)
np.testing.assert_allclose(np.diag(corr), 1)
burden = read('cost-burden').set_index('Frequency').sort_index()
assert burden.index.equals(base.index)
np.testing.assert_allclose(burden.median_pct, base.Median_Costs / 5000 * 100, atol=.000052, rtol=0)
print('Passed aggregate checks including', len(fields)*len(base), 'baseline fields')
plt.rcParams.update({'svg.hashsalt':'stock-v4-13','font.size':10,'text.color':'#19364b'})
fig, (ax,bx) = plt.subplots(1,2,figsize=(11.5,5.2))
fig.subplots_adjust(left=.075,right=.975,bottom=.23,top=.72,wspace=.37)
fig.text(.04,.90,'How much did trading costs change the result?',fontsize=18,weight='bold')
fig.text(.04,.82,'Stock V4    /    2015–2025    /    119 strategies at each rebalancing interval',color='#43647a')
ax.set_title('Median annualized return gain (pp)',loc='left',fontsize=11,weight='bold')
x=np.arange(5)
for offset,col,label,color in [(-.19,'Cost_removal_pp','No trading costs','#1d577e'),(.19,'Settlement_pp','21-session settlement','#078477')]:
    val = effects[col]
    bars=ax.bar(x+offset,val,.37,color=color,label=label)
    ax.bar_label(bars,fmt='%.2f',padding=3,fontsize=8)
ax.set(xticks=x,xticklabels=f,ylim=(0,3.2),xlabel='Sessions between rebalances')
ax.legend(frameon=False,fontsize=9,loc='upper right')
bx.set_title('Strategies with the higher annualized return',loc='left',fontsize=11,weight='bold')
sel=s.loc[['BASELINE','HALF_COST','ZERO_COST']]
for i,(n,r) in enumerate(sel.iterrows()):
    for start,width,color in [(0,r.Daily_wins,'#ae551c'),(r.Daily_wins,r.Wins_21,'#1d577e')]:
        bx.barh(i,width,left=start,color=color,height=.58)
        if width: bx.text(start+width/2,i,str(int(width)),ha='center',va='center',color='white',weight='bold',fontsize=9)
bx.set(yticks=[0,1,2],yticklabels=['Full costs','Half costs','Zero costs'],xticks=[],xlim=(0,119),ylim=(2.6,-.6))
bx.text(.02,-.13,'Daily',color='#ae551c',transform=bx.transAxes,weight='bold')
bx.text(.24,-.13,'Every 21 sessions',color='#1d577e',transform=bx.transAxes,weight='bold')
for a in (ax,bx):
    a.spines[:].set_visible(False)
    a.tick_params(length=0,pad=5)
fig.text(.04,.045,'Left   Each change is measured against baseline.     Right   Receivables remain unavailable for reinvestment.     pp = percentage points',fontsize=9)
out=root.parent/'Charts'
out.mkdir(exist_ok=True)
fig.savefig(out/'62-accounting-sensitivity.svg', metadata={'Date':None})
