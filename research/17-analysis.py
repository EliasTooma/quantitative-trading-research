"""Run with assertions enabled from a checkout. Inputs are published summaries."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
root = Path(__file__).resolve().parent
df = pd.read_csv(root/'17-results.csv')
timing = pd.read_csv(root/'17-rate-timing.csv')
assert len(timing)==2765 and timing.obs.nunique()==1610
assert (timing.prior_available<timing.start).all() and (timing.prior_obs<=timing.obs).all()
assert [(timing.delay>0).sum(),(timing.delay==0).sum(),(timing.rate_change_bp!=0).sum()]==[23,569,410]
key = ['Strategy','Position Limit','Policy']
assert len(df)==956 and df.Reused.sum()==36 and not df.duplicated(key+['Cash Policy']).any()
np.testing.assert_allclose(100*((df['Final Equity']/5000)**(252/2766)-1),df['Annual Return %'],atol=1e-8,rtol=0)
u = df[~df.Reused]
assert u.groupby('Cash Policy').size().eq(92).all()
ret = u.pivot(index=key,columns='Cash Policy',values='Annual Return %')
assert ret.shape==(92,10) and ret.notna().all().all()
lift = ret.sub(ret.CASH_ZERO,axis=0)
shift = (ret.PRIOR_VINTAGE_FULL-ret.TREASURY_100)*100
assert (lift.PRIOR_VINTAGE_FULL>0).all() and shift.abs().max()<.02
assert (u['Beat SPY']==(u['Annual Return %']>13.416631044370453)).all() and not u['Beat QQQ'].any()
print(pd.DataFrame({'median change pp':lift.median(),'best CAGR':ret.max(),'SPY wins':(ret>13.416631044370453).sum()}))
print('Paired changes from earlier vintage in basis points',shift.describe())
cols=['TREASURY_50','TREASURY_75','TREASURY_NET50','TREASURY_NET25','TREASURY_100','PRIOR_VINTAGE_FULL','CASH_FIXED_2','CASH_FIXED_4','CASH_FIXED_5']
labels=['Half yield','75% of yield','Yield less 50 bp','Yield less 25 bp','Full yield','Earlier vintage','Fixed 2%','Fixed 4%','Fixed 5%']
fig,ax=plt.subplots(figsize=(11,6))
fig.subplots_adjust(left=.2,right=.92,top=.80,bottom=.16)
ink='#17344b'
for i,c in enumerate(cols):
    q=lift[c].quantile([0,.25,.5,.75,1]).to_numpy()
    color='#0d766d' if i<6 else '#aa4a27'
    ax.plot(q[[0,4]],[i,i],color=color,lw=1)
    ax.plot(q[[1,3]],[i,i],color=color,lw=9,solid_capstyle='round')
    ax.scatter(q[2],i,s=44,c='white',edgecolors=ink,zorder=3)
    ax.text(1.01,i,f'{q[2]:.3f}',transform=ax.get_yaxis_transform(),va='center',color=ink)
ax.set_yticks(range(9),labels)
ax.invert_yaxis()
ax.set_xlabel('Annualized return change versus zero interest (percentage points)',labelpad=10)
ax.spines[:].set_visible(False)
ax.tick_params(length=0,pad=8,colors=ink)
ax.grid(axis='x',alpha=.22)
fig.text(.045,.916,'Cash interest raised returns across the grid',size=20,weight='bold',color=ink)
fig.text(.045,.854,'92 portfolios per rule, 2015–2025   |   Line = range     Thick bar = middle 50%     Dot and label = median',size=11,color=ink)
fig.savefig(root.parent/'Charts/75-study-17-cash.png',dpi=145)
