"""Recalculate portfolio summaries using public simulation results. No network or broker."""
from pathlib import Path
import numpy as np
import pandas as pd

root = Path(__file__).resolve().parent
def read(name):
    return pd.read_csv(root / (name + '.csv'), float_precision='round_trip')

def compare(actual, expected):
    np.testing.assert_allclose(actual, expected, rtol=0, atol=0.000051)

def require(condition, message):
    if not condition:
        raise ValueError(message)

keys = ['Strategy', 'Frequency']
a = read('12-portfolios').set_index(keys, verify_integrity=True).sort_index()
b = read('13-portfolios').set_index(['Scenario'] + keys, verify_integrity=True).sort_index()
require(len(a) == 595 and len(b) == 5355, 'Unexpected portfolio count')
require(set(a.index.get_level_values('Frequency')) == {1,3,5,10,21}, 'Schedules')
require(a.groupby(level='Strategy').size().eq(5).all(), 'Incomplete strategy')
for t in [a,b]:
    require(t.Sessions.eq(2766).all(), 'Session count')
    annual = 100*((t['Final Equity']/5000)**(252/t.Sessions)-1)
    np.testing.assert_allclose(annual,t['Annual Return %'],rtol=0,atol=1e-9)
    np.testing.assert_allclose(t.Fees+t.Slippage,t['Total Costs' if t is b else 'Total Transaction Costs'],rtol=0,atol=1e-7)

freq = read('12-frequency').set_index('Frequency')
pairs = read('12-paired').set_index('sessions')
cols = ['Annual Return %','Sharpe (Zero RF)','Maximum Drawdown %','Total Transaction Costs']
for n, r in freq.iterrows():
    group = a.xs(n,level='Frequency')
    compare(group[cols[:3]+['Orders',cols[-1],'Mean Exposure %','Annualized Turnover %','Mean Receivables %','Final Equity']].median(), r.iloc[1:10])
    delta = group[cols] - a.xs(10,level='Frequency')[cols]
    x,y,z,w = delta.median()
    compare([len(group),x,(delta.iloc[:,0]>1e-12).sum(),y,(delta.iloc[:,1]>1e-12).sum(),z,w],pairs.loc[n])

base = b.loc['BASELINE']
metrics = ['Annual Return %','Sharpe','Maximum Drawdown %','Total Costs','Final Equity']
require(base.index.equals(a.index), 'Baseline key mismatch')
np.testing.assert_allclose(base[metrics],a[cols+['Final Equity']],rtol=0,atol=1e-7)
summary = read('13-summary').set_index('Scenario')
grid = read('13-grid').set_index(['Scenario','Frequency'])
require(len(summary)==9 and len(grid)==45, 'Incomplete summaries')
for scenario, row in summary.iterrows():
    t = b.loc[scenario]
    require(t.index.equals(a.index), 'Unmatched strategy or schedule')
    change = t[metrics]-base[metrics]
    ret, sharpe = change['Annual Return %'], change.Sharpe
    compare([(ret>1e-9).sum(),(ret< -1e-9).sum(),(sharpe>1e-9).sum(),ret.median(),sharpe.median(),change['Maximum Drawdown %'].median()],
            row[['Improved_Return','Reduced_Return','Improved_Sharpe','Median_Return_Change_PP','Median_Sharpe_Change','Median_Drawdown_Change_PP']])
    diff = t.xs(1,level='Frequency')['Annual Return %']-t.xs(21,level='Frequency')['Annual Return %']
    compare([(diff>1e-9).sum(),(diff< -1e-9).sum(),(diff.abs()<=1e-9).sum(),diff.median()],row[['Daily_wins','Wins_21','Ties','Daily_minus_21_pp']])
    for n, group in t.groupby(level='Frequency'):
        med = group[metrics[:4]+['Mean Exposure %','Mean Cash %','Mean Receivables %','Final Equity']].median()
        paired = change.loc[group.index,['Annual Return %','Final Equity']].median()
        compare([len(group),*med,*paired],grid.loc[(scenario,n)])
print('Verified 595 portfolios, 5,355 scenario results, five paired schedules and 45 scenario groups.')
