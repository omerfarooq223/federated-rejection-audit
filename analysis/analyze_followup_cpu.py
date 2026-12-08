"""Validate and summarize fixed long-horizon and aggregation-operator extensions."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'analysis/followup_cpu_v1';OUT.mkdir(exist_ok=False)
long=ROOT/'experiments/results/long_horizon_cpu_v1'
operators=ROOT/'experiments/results/operator_cpu_v1'
for folder in [long,operators]:
    manifest=json.loads((folder/'manifest.json').read_text())
    assert manifest['status']=='complete' and manifest['exit_code']==0

summary=pd.read_csv(long/'scenario_summary.csv');assert len(summary)==20
paired=[];prefix_checks=[]
for _,row in summary.iterrows():
    f=pd.read_csv(long/row.scenario/'outcomes.csv')
    assert len(f)==200 and set(f.horizon)==set(range(1,51))
    events=pd.read_csv(long/row.scenario/'branch_events.csv')
    budgets=events.groupby(['arm','horizon']).retained.sum().unstack('arm')
    assert budgets.loc[0,'reject']==budgets.loc[0,'swap']
    assert budgets.loc[0,'include']==budgets.loc[0,'reject']+1
    old=ROOT/'experiments/results/heldout_cpu_v1'/row.scenario/'outcomes.csv'
    before=pd.read_csv(old)
    pd.testing.assert_frame_equal(f[f.horizon<=10].reset_index(drop=True),before,check_exact=True)
    prefix_checks.append(dict(scenario=row.scenario,first_ten_horizons_exact=True))
    for h in range(1,51):
        at=f[f.horizon==h].set_index('arm')
        for arm in ['include','swap']:
            delta=int(at.loc['reject','shadow_rejected']-at.loc[arm,'shadow_rejected'])
            if h==50:assert delta==row['delta_'+arm+'_primary']
            if h==10:assert delta==row['delta_'+arm+'_h10']
            paired.append(dict(seed=row.seed,weight_mode=row.weight_mode,horizon=h,arm=arm,delta=delta,minority_accuracy_gain=at.loc[arm,'minority_accuracy']-at.loc['reject','minority_accuracy']))
pd.DataFrame(prefix_checks).to_csv(OUT/'prefix_invariance.csv',index=False)
pairs=pd.DataFrame(paired);pairs.to_csv(OUT/'long_horizon_pairs.csv',index=False)
perseed=pairs.groupby(['seed','arm','horizon'],as_index=False)[['delta','minority_accuracy_gain']].mean();perseed.to_csv(OUT/'long_horizon_seed_means.csv',index=False)
ops=pd.read_csv(operators/'summary.csv');assert len(ops)==40
for (seed,byz),frame in ops.groupby(['seed','byz_frac']):
    assert len(frame)==4 and set(frame.operator)=={'brae','mean','median','trimmed_mean'}
    assert (frame['round']==30).all()
table=ops.groupby(['byz_frac','operator'])[['accuracy','minority_accuracy','majority_accuracy','macro_f1']].agg(['mean','std']);table.to_csv(OUT/'operator_summary.csv')
contrasts=[]
for _,r in ops[ops.operator!='brae'].iterrows():
    b=ops[(ops.seed==r.seed)&(ops.byz_frac==r.byz_frac)&(ops.operator=='brae')].iloc[0]
    contrasts.append(dict(seed=r.seed,byz_frac=r.byz_frac,operator=r.operator,accuracy_gain=r.accuracy-b.accuracy,minority_accuracy_gain=r.minority_accuracy-b.minority_accuracy))
pd.DataFrame(contrasts).to_csv(OUT/'operator_paired_contrasts.csv',index=False)
report=dict(long_horizon_cases=len(summary),long_horizon_primary_differences=pairs[pairs.horizon==50].delta.value_counts().to_dict(),all_horizon_contrasts=len(pairs),positive=int((pairs.delta>0).sum()),negative=int((pairs.delta<0).sum()),mean_future=perseed.groupby('arm').delta.mean().to_dict(),operator_cases=len(ops),prefix_invariance_cases=len(prefix_checks))
(OUT/'summary.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2));print(table.to_string())
fig,ax=plt.subplots(1,2,figsize=(7.1,2.5))
for arm in ['include','swap']:
    v=perseed[perseed.arm==arm].groupby('horizon').delta.mean();ax[0].plot(v.index,v.values,label=arm)
ax[0].set(xlabel='Follow-up horizon',ylabel='Mean paired rejection difference',title='A. Longer causal follow-up');ax[0].axhline(0,color='gray',lw=.5);ax[0].legend(fontsize=7)
labels=['brae','mean','median','trimmed_mean'];x=np.arange(4)
for j,byz in enumerate([0.,.2]):
    v=ops[ops.byz_frac==byz].groupby('operator').minority_accuracy.agg(['mean','std']).reindex(labels)
    ax[1].bar(x+(j-.5)*.35,v['mean'],width=.35,yerr=v['std'],label=f'Byzantine fraction {byz:g}',capsize=2)
ax[1].set_xticks(x, ['BRAE','Mean','Median','Trimmed'],rotation=15,fontsize=7);ax[1].set(ylabel='Minority-label test accuracy',ylim=(0,1.05),title='B. Local-model operator adaptations');ax[1].legend(fontsize=6)
fig.tight_layout();fig.savefig(ROOT/'paper/figures/followup_cpu_summary.pdf');fig.savefig(ROOT/'paper/figures/followup_cpu_summary.png',dpi=180)
