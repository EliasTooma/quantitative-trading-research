"""Rebuild sensitivity and capacity tables from the published Stock V4 results."""
from pathlib import Path
import numpy as np
import pandas as pd

root = Path(__file__).resolve().parent
def read(name):
    return pd.read_csv(root / ('14-' + name + '.csv'), float_precision='round_trip')

def save(table, name):
    table.to_csv(root / ('14-' + name + '.csv'), index=False)

a = read('results')
targets = read('target-audit').set_index('Strategy', verify_integrity=True)
audit = read('execution-audit')
scheduled = audit[audit.Frequency == 21].set_index('Strategy')['Rebalances']
base = a[a.Policy == 'ORIGINAL'].set_index('Strategy', verify_integrity=True)
assert len(base) == 7 and len(a) == 56
assert scheduled.loc[base.index].eq(132).all()
a['Scheduled decisions'] = a.Strategy.map(scheduled)
hits = a['Target Attainment %'] * a['Scheduled decisions'] / 100
np.testing.assert_allclose(hits.dropna(), hits.dropna().round(), atol=1e-8, rtol=0)
a['Reached'] = hits.round().astype('Int64')
a['Max historical positions'] = a.Strategy.map(targets['Maximum Positions'])
a['Stock-only upper bound pct'] = a['Max historical positions'] * a['Stock Cap %']
cap = a[a.Policy == 'MIN_80']
assert cap.Reached.sum() == 440
assert (cap['Stock-only upper bound pct'] < 80).eq(cap.Reached == 0).all()
save(cap[['Strategy','Max historical positions','Stock Cap %','Stock-only upper bound pct',
          'Scheduled decisions','Reached','Target Attainment %','Mean Scheduled Target %',
          'Mean Exposure %','Return Change PP','Sharpe Change','Drawdown Change PP']], 'capacity-80')

rows = []
for policy, group in a.groupby('Policy', sort=False):
    if policy == 'ORIGINAL':
        continue
    assert len(group) == 7 and set(group.Strategy) == set(base.index)
    reached = group.Reached.sum()
    total = group['Scheduled decisions'].sum()
    rows.append([policy, reached, total, 100*reached/total, group['Target Attainment %'].median(),
                 (group['Return Change PP'] > 1e-8).sum(), (group['Sharpe Change'] > 1e-8).sum(),
                 (group['Drawdown Change PP'] < -1e-8).sum()])
save(pd.DataFrame(rows, columns=['Policy','Reached','Scheduled decisions','Pooled attainment pct',
     'Median attainment pct','Higher return','Higher Sharpe','Deeper drawdown']), 'paired-outcomes')

stats = a.groupby('Policy', sort=False).agg(
    mean_return_pct=('Annual Return %','mean'), median_return_pct=('Annual Return %','median'),
    mean_drawdown_pct=('Maximum Drawdown %','mean'), median_drawdown_pct=('Maximum Drawdown %','median'),
    mean_sharpe=('Sharpe','mean'), median_sharpe=('Sharpe','median'))
save(stats.reset_index(), 'policy-statistics')
returns = a.pivot(index='Strategy',columns='Policy',values='Annual Return %')
for key in ['MIN_95','MIN_100']:
    np.testing.assert_allclose(returns[key],returns.MIN_90,atol=1e-7,rtol=0)
returns = returns[['ORIGINAL','MIN_50','MIN_60','MIN_70','MIN_80','MIN_90']]
rows = []
for omit in [None, *returns.index]:
    sample = returns if omit is None else returns.drop(omit)
    med = sample.median()
    rows.append([omit or 'NONE', len(sample), *med, med.idxmax(), 100*(med.MIN_80-med.MIN_90)])
out = pd.DataFrame(rows, columns=['Omitted strategy','Strategies',*returns.columns,
                                  'Highest median policy','80 minus 90 bps'])
assert out.iloc[1:]['Highest median policy'].value_counts().to_dict() == {'MIN_90':4,'MIN_80':3}
save(out, 'leave-one-out')
fields = ['Strategy','Annual Return %','Sharpe','Maximum Drawdown %','Final Equity']
assert len(a[fields].round(7).drop_duplicates()) == 40
print('Validated attainment, capacity, paired counts, policy statistics and leave-one-out medians.')
