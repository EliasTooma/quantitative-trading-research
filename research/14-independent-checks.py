"""Run from the repository root. Test synthetic allocations and rebuild the paired transitions table."""
import numpy as np
from runpy import run_path
expand=run_path('research/14-allocation.py')['expand_weights']
rng=np.random.default_rng(1414)
worst=0
for i in range(2000):
    n=rng.integers(1,7)
    cap=float(rng.choice([.12,.15]))
    g=rng.integers(0,6,size=n)
    w=rng.uniform(.0001,cap,size=n)
    if i%3==0: w[0]=0
    for k in np.unique(g):
        mask=g==k
        if w[mask].sum()>.3: w[mask]*=.3/w[mask].sum()
    desired=rng.choice([.50,.60,.70,.80,.90,.95,1.])
    ceiling=sum(min(.3,cap*sum((g==k)&(w>0))) for k in np.unique(g))
    expected=max(w.sum(),min(ceiling,desired))
    result=expand(w.copy(),g,desired,cap,.30)
    assert np.array_equal(w>0,result>0)
    assert (result>=w-1e-10).all() and result.max()<=cap+1e-8
    assert all(result[g==k].sum()<=.30+1e-8 for k in np.unique(g))
    worst=max(worst,abs(result.sum()-expected))
assert worst<1e-7
print('2,000 synthetic cases passed. Maximum absolute exposure error',worst)

import pandas as pd
from pathlib import Path
w=np.array([.10,.08,.06,.07,.07,.07])
groups=np.array(list('AAABCD'))
u,v=[expand(w.copy(),groups,z,.12,.30) for z in (.80,.90)]
np.testing.assert_allclose([u.sum(),v.sum()],[.66,.66])
assert not np.allclose(u,v)
print('Synthetic weight vectors',u,v)
r=pd.read_csv('research/14-results.csv',float_precision='round_trip')
assert r.groupby('Strategy').Orders.nunique().eq(1).all()
base=r[r.Policy=='ORIGINAL'].set_index('Strategy')
m=r[r.Policy!='ORIGINAL'].copy()
m['Extra costs']=m.Costs-base.loc[m.Strategy,'Costs'].to_numpy()
assert (m['Extra costs']>0).all()
assert (m.groupby('Strategy')['Sharpe Change'].apply(lambda x:(x>0).all() or (x<0).all())).all()
assert abs(m[m.Policy=='MIN_80']['Extra costs'].median()-141.97793338)<1e-7
rows=[]
for a,b in [('ORIGINAL','MIN_80'),('MIN_70','MIN_80'),('MIN_80','MIN_90')]:
    delta=r[r.Policy==b].set_index('Strategy').select_dtypes('number')-r[r.Policy==a].set_index('Strategy').select_dtypes('number')
    for k,x in delta.iterrows():
        rows.append([k,a,b,*x[['Annual Return %','Sharpe','Maximum Drawdown %','Costs','Orders','Mean Exposure %']]])
pd.DataFrame(rows,columns=['Strategy','From','To','Annual return change pp','Sharpe change','Drawdown change pp','Cost change USD','Order count change','Mean exposure change pp']).to_csv(Path(__file__).with_name('14-policy-transitions.csv'),index=False)
