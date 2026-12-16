"""Read-only audit. Run from the repository root with pandas and NumPy installed."""
from pathlib import Path
import pandas as pd
import numpy as np
import re
from xml.etree import ElementTree as ET
p=Path('research')
def read(s):
    return pd.read_csv(p/(s+'.csv'),float_precision='round_trip')
def eq(x,y,eps=.0000501):
    np.testing.assert_allclose(x,y,atol=eps,rtol=0)
def require(ok, msg):
    if not ok: raise ValueError(msg)
a=read('14-results')
e=read('14-execution-audit')
h=read('14-target-audit')
f=read('14-frequency-exposure').set_index('Frequency')
eq(f,e.groupby('Frequency')[f.columns].mean().loc[f.index])
at=read('14-attainment').set_index('Strategy')
eq(at,a.pivot(index='Strategy',columns='Policy',values='Target Attainment %').loc[at.index,at.columns])
yy=read('14-annual-exposure')
dd=read('14-exposure-distribution')
require(yy.Sessions.sum()==2766 and len(h)==119 and dd.Observations.sum()==329154,'Counts')
eq(np.average(yy['Mean Exposure %'],weights=yy.Sessions),h['Mean Target Exposure %'].mean())
eq(yy['Mean Exposure %']+yy['Mean Cash %'],100)
for y,z in [('Above 90% Exposure %','Above 90% Exposure'),('Below 50% Exposure %','Below 50% Exposure'),('Zero Exposure %','Zero Exposure Sessions')]:
    hits=yy[y]*yy.Sessions*119/100
    eq(hits,np.rint(hits),.016)
    eq(np.rint(hits).sum(),h[z].sum(),0)
eq(dd.Observations/329154*100,dd.Percentage)
for num,values,digits in [(64,yy['Mean Exposure %'],2),(65,dd.Percentage,2),(66,at.values.flatten(),1)]:
    svg=ET.parse(next(Path('Charts').glob(str(num)+'-*.svg')))
    cells=[node.text for node in svg.iter() if node.tag.endswith('}text') and node.text]
    amounts=[float(x[:-1]) for x in cells if re.fullmatch(r'[0-9]+\.[0-9]+%',x)]
    eq(amounts,values,0.5*10**(-digits)+1e-8)
b=read('15-full-results')
old=a[a.Policy=='ORIGINAL'].set_index('Strategy')
new=b[b.Policy=='ORIGINAL'].set_index('Strategy').loc[old.index]
fields=old.columns.intersection(new.columns).drop('Policy')
require(len(fields)==15 and len(new)==7,'Baseline count')
eq(old[fields],new[fields],1e-8)
reports=next(p.glob('14-stock*.md')).read_text()
for link in re.findall(r'\]\(([^)]+)\)',reports):
    require((p/link).exists(),link)
for policy,group in a.groupby('Policy',sort=False):
    if policy=='ORIGINAL': continue
    hits=group['Target Attainment %']*132/100
    eq(hits,np.rint(hits),1e-8)
    print(policy, 'hits',int(hits.round().sum()),'median return',round(group['Annual Return %'].median(),4),'mean return',round(group['Annual Return %'].mean(),4))
print('Passed supplemental and cross-study checks.')

returns=a.pivot(index='Strategy',columns='Policy',values='Annual Return %')
for policy in ['MIN_95','MIN_100']:
    eq(returns.MIN_90,returns[policy],1e-7)
reduced=returns.drop(columns=['MIN_95','MIN_100'])
counts={}
for name in reduced.index:
    medians=reduced.drop(name).median()
    winner=medians.idxmax()
    counts[winner]=counts.get(winner,0)+1
    print('Omit',name,'highest median',winner,'80 minus 90 (pp)',round(medians.MIN_80-medians.MIN_90,7))
require(counts=={'MIN_80':3,'MIN_90':4},'Sensitivity differs')
print('80% median advantage (basis points)',(returns.MIN_80.median()-returns.MIN_90.median())*100)
print('90% mean advantage (percentage points)',returns.MIN_90.mean()-returns.MIN_80.mean())
