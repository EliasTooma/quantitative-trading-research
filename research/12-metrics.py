"""Extracts of 43K.8G with an optional local comparison for original tables.
Run with no arguments for a synthetic formula check, or supply the original
full_grid_metrics.csv and benchmark_aggregate_metrics.csv in that order.
Requires numpy and pandas. No market data or broker connection needed.
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

def performance43K8G(equity,initial,annualization=252):
    x=np.asarray(equity,dtype=float)
    assert len(x)>1 and np.isfinite(x).all() and (x>0).all() and initial>0
    levels=np.r_[initial,x]
    ret=levels[1:]/levels[:-1]-1
    sd=float(np.std(ret,ddof=1))
    drawdown=levels/np.maximum.accumulate(levels)-1
    return {'Sessions':len(x),'Start Equity':float(initial),'Final Equity':float(x[-1]),
            'Total Return %':100*(x[-1]/initial-1),
            'Annual Return %':100*((x[-1]/initial)**(annualization/len(x))-1),
            'Annual Volatility %':100*sd*np.sqrt(annualization),
            'Sharpe (Zero RF)':float(np.mean(ret)/sd*np.sqrt(annualization)) if sd>0 else np.nan,
            'Maximum Drawdown %':100*float(drawdown.min()),
            'Positive Sessions %':100*float(np.mean(ret>0))}

def portfolio_metrics43K8G(curve,start,end,initial):
    sub=curve.loc[start:end]
    ix=curve.index.get_loc(sub.index[0]); capital=initial if ix==0 else float(curve.Equity.iloc[ix-1])
    met=performance43K8G(sub.Equity,capital)
    met.update({'Orders':int(sub['Orders'].sum()),'Fees':float(sub['Fees'].sum()),'Slippage':float(sub['Slippage'].sum()),
                'Total Transaction Costs':float((sub['Fees']+sub['Slippage']).sum()),
                'Annualized Turnover %':100*float(sub['Turnover'].sum())*252/len(sub),
                'Mean Exposure %':100*float(sub['Exposure'].mean()),
                'Mean Receivables %':100*float((sub['Total Receivables']/sub['Equity']).mean()),
                'Final Receivables':float(sub['Total Receivables'].iloc[-1]),
                'Mean Cash %':100*float((sub['Cash']/sub['Equity']).mean()),
                'Mean Positions':float(sub['Positions'].mean()),
                'Stale Valuation Sessions':int(sub['Stale Halt Positions'].gt(0).sum()) if 'Stale Halt Positions' in sub else 0})
    return met


if __name__ == '__main__':
    if len(sys.argv)==1:
        check=performance43K8G([110.,99.],100.)
        assert np.isclose(check['Maximum Drawdown %'],-10)
        assert np.isclose(check['Total Return %'],-1)
        print('Synthetic metric check passed. No portfolio files loaded.')
        sys.exit()
    if len(sys.argv)!=3:
        sys.exit(__doc__)
    FULL_METRICS43K8G=pd.read_csv(sys.argv[1])
    BENCHMARK_METRICS43K8G=pd.read_csv(sys.argv[2])
    FREQUENCIES43K8G=[1,3,5,10,21]
    benchmark_ids43K8G={1:'SPY',2:'QQQ'}
    assert len(FULL_METRICS43K8G)==595
    assert not FULL_METRICS43K8G.duplicated(['Strategy','Frequency']).any()
    assert FULL_METRICS43K8G.Strategy.nunique()==119
    benchmark_full43K8G=BENCHMARK_METRICS43K8G.loc[BENCHMARK_METRICS43K8G.Period.eq('FULL_2015_2025')].set_index('Benchmark')
    for ticker in benchmark_ids43K8G.values():
        FULL_METRICS43K8G[f'Annual Return vs {ticker} pp']=FULL_METRICS43K8G['Annual Return %']-float(benchmark_full43K8G.at[ticker,'Annual Return %'])
        FULL_METRICS43K8G[f'Sharpe vs {ticker}']=FULL_METRICS43K8G['Sharpe (Zero RF)']-float(benchmark_full43K8G.at[ticker,'Sharpe (Zero RF)'])
    FREQUENCY_SUMMARY43K8G=FULL_METRICS43K8G.groupby('Frequency',sort=True).agg(
        Strategies=('Strategy','size'),Median_Annual_Return=('Annual Return %','median'),Median_Sharpe=('Sharpe (Zero RF)','median'),
        Median_Drawdown=('Maximum Drawdown %','median'),Median_Orders=('Orders','median'),Median_Costs=('Total Transaction Costs','median'),
        Median_Exposure=('Mean Exposure %','median'),Median_Annualized_Turnover=('Annualized Turnover %','median'),
        Median_Receivables=('Mean Receivables %','median'),Median_Final_Equity=('Final Equity','median'),
        SPY_Annual_Return_Winners=('Annual Return vs SPY pp',lambda s:int(s.gt(0).sum())),
        QQQ_Annual_Return_Winners=('Annual Return vs QQQ pp',lambda s:int(s.gt(0).sum()))).reset_index()
    assert FREQUENCY_SUMMARY43K8G.Strategies.eq(119).all()
    print('\n===== COMPLETE MATCHED FREQUENCY COMPARISON =====')
    print(FREQUENCY_SUMMARY43K8G.round(4).to_string(index=False))
    base43K8G=FULL_METRICS43K8G.loc[FULL_METRICS43K8G.Frequency.eq(10)].set_index('Strategy')
    paired_rows43K8G=[]
    for freq in FREQUENCIES43K8G:
        comp=FULL_METRICS43K8G.loc[FULL_METRICS43K8G.Frequency.eq(freq)].set_index('Strategy').reindex(base43K8G.index)
        assert len(comp)==119 and comp['Annual Return %'].notna().all()
        diff=comp['Annual Return %']-base43K8G['Annual Return %']
        sd=comp['Sharpe (Zero RF)']-base43K8G['Sharpe (Zero RF)']
        md=comp['Maximum Drawdown %']-base43K8G['Maximum Drawdown %']
        cd=comp['Total Transaction Costs']-base43K8G['Total Transaction Costs']
        paired_rows43K8G.append({'Frequency':freq,'Matched Strategies':119,
           'Median CAGR Difference vs 10 pp':float(diff.median()),'Strategies Higher CAGR':int(diff.gt(1e-12).sum()),
           'Median Sharpe Difference vs 10':float(sd.median()),'Strategies Higher Sharpe':int(sd.gt(1e-12).sum()),
           'Median Drawdown Improvement pp':float(md.median()),'Median Additional Costs vs 10':float(cd.median())})
    PAIRED_FREQUENCY43K8G=pd.DataFrame(paired_rows43K8G)
    print('\n===== PAIRED DIFFERENCES VS ORIGINAL 10-SESSION SCHEDULE =====')
    print(PAIRED_FREQUENCY43K8G.round(4).to_string(index=False))

    for name, table in [('frequency',FREQUENCY_SUMMARY43K8G),('paired',PAIRED_FREQUENCY43K8G)]:
        expected=pd.read_csv(Path(__file__).with_name('12-'+name+'.csv'))
        np.testing.assert_allclose(table.to_numpy(float),expected.to_numpy(float),atol=0.000051,rtol=0)
    print('Both summary tables match at displayed precision.')
