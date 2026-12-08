"""Aggregate paired pilot outcomes without treating configurations as independent seeds."""
from pathlib import Path
import json
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'analysis/pilot_results';OUT.mkdir(exist_ok=True)
pairs=[];participation=[];counts=[]
for batch in ['pilot_v1','pilot_v2','pilot_v3']:
    directory=ROOT/'experiments/results'/batch
    manifest=json.loads((directory/'manifest.json').read_text());assert manifest['status']=='complete'
    scenarios=pd.read_csv(directory/'scenario_summary.csv')
    counts.append(dict(batch=batch,scenarios=len(scenarios),triggered=int((scenarios.status=='triggered').sum()),wall_seconds=manifest['wall_seconds'],unique_seeds=int(scenarios.seed.nunique())))
    for _,scenario in scenarios.iterrows():
        folder=directory/scenario.scenario
        common={k:scenario[k] for k in ['seed','minority_clients','weight_mode','byz_frac','packet_loss']}
        common.update(batch=batch,scenario=scenario.scenario,minority_label_fraction=scenario.get('minority_label_fraction',1.))
        warm=pd.read_csv(folder/'warmup_events.csv')
        if scenario.status!='triggered':continue
        outcomes=pd.read_csv(folder/'outcomes.csv');events=pd.read_csv(folder/'branch_events.csv')
        natural=pd.concat([warm,events[events.arm=='reject']],ignore_index=True)
        for minority in [False,True]:
            subset=natural[(natural.honest==True)&(natural.minority==minority)]
            evaluated=subset[subset.entered_brae==True]
            rejected=int((evaluated.actual_rejected==True).sum())
            participation.append(dict(**common,minority=minority,entered=len(evaluated),rejected=rejected,
                rejection_rate=rejected/len(evaluated) if len(evaluated) else np.nan,
                admission_excluded=int((~subset.admitted).sum()),
                offline_after_admission=int((subset.admitted&(~subset.available)).sum())))
        reject=outcomes[outcomes.arm=='reject'].set_index('horizon')
        for arm in ['include','swap','filter_disabled']:
            alternative=outcomes[outcomes.arm==arm].set_index('horizon')
            for h in reject.index:
                a=reject.loc[h];b=alternative.loc[h]
                eligible=pd.notna(a.actual_rejected) and pd.notna(b.actual_rejected)
                pairs.append(dict(**common,arm=arm,horizon=int(h),
                    delta_rejection=float(a.shadow_rejected-b.shadow_rejected),
                    delta_actual_rejection=float(bool(a.actual_rejected)-bool(b.actual_rejected)) if eligible else np.nan,
                    delta_distance=float(a.distance-b.distance),
                    delta_margin=float(a.distance/a.cutoff-b.distance/b.cutoff),
                    minority_accuracy_gain=float(b.minority_accuracy-a.minority_accuracy),
                    reject_minority_accuracy=float(a.minority_accuracy),alternative_minority_accuracy=float(b.minority_accuracy),
                    reject_risk=float(a.shadow_rejected),alternative_risk=float(b.shadow_rejected)))
pairs=pd.DataFrame(pairs);part=pd.DataFrame(participation)
pairs.to_csv(OUT/'paired_outcomes.csv',index=False);part.to_csv(OUT/'participation.csv',index=False)
primary=pairs[(pairs.horizon==10)&pairs.arm.isin(['include','swap'])]
primary.groupby(['batch','minority_clients','weight_mode','byz_frac','minority_label_fraction','arm'],dropna=False).agg(
    n_seed=('seed','nunique'),delta_rejection=('delta_rejection','mean'),delta_margin=('delta_margin','mean'),minority_accuracy_gain=('minority_accuracy_gain','mean')).reset_index().to_csv(OUT/'primary_by_configuration.csv',index=False)
summaries=[]
for batch in ['pilot_v1','pilot_v2','pilot_v3']:
    s=pairs[(pairs.batch==batch)&pairs.arm.isin(['include','swap'])]
    item=dict(batch=batch,paired_horizon_rows=len(s),h10_nonzero=int((s[s.horizon==10].delta_rejection!=0).sum()),
        future_nonzero=int((s.delta_rejection!=0).sum()),actual_evaluated=int(s.delta_actual_rejection.notna().sum()),
        actual_nonzero=int((s.delta_actual_rejection.fillna(0)!=0).sum()),
        include_mean_future=float(s[s.arm=='include'].delta_rejection.mean()),swap_mean_future=float(s[s.arm=='swap'].delta_rejection.mean()))
    summaries.append(item)
(OUT/'summary.json').write_text(json.dumps(dict(runs=counts,endpoints=summaries,independent_seeds=5,note='120 configurations reuse the same five seeds; no pooled-independent-trial confidence claim. V2/V3 are exploratory adaptations, not confirmation.'),indent=2))
# Grid-averaged descriptive plot; each seed contributes equally within a batch.
fig,axes=plt.subplots(2,2,figsize=(9,6.8));colors={'reject':'#3c4e62','include':'#1a907f','swap':'#ba6c1a','filter_disabled':'#b14d68'}
batches=['pilot_v1','pilot_v2','pilot_v3'];labels=['Disjoint labels','Shared labels','Shared + DATT/loss']
noattack=part[part.byz_frac==0]
for j,minority in enumerate([False,True]):
    values=[noattack[(noattack.batch==batch)&(noattack.minority==minority)].groupby('seed').rejection_rate.mean().mean() for batch in batches]
    axes[0,0].bar(np.arange(3)+(j-.5)*.32,values,width=.32,color=['#879bac','#bf6538'][j],label=['Honest majority','Honest minority'][j])
axes[0,0].set(xticks=np.arange(3),xticklabels=labels,ylim=(0,1.05),ylabel='Actual BRAE rejection rate',title='A  Static false rejection (no attack)');axes[0,0].legend(fontsize=8)
for arm in ['include','swap']:
    s=pairs[(pairs.byz_frac==0)&(pairs.arm==arm)]
    avg=s.groupby(['seed','horizon']).delta_rejection.mean().groupby('horizon').mean()
    axes[0,1].plot(avg.index,avg.values,marker='o' if arm=='include' else 'x',label=arm,color=colors[arm])
axes[0,1].axhline(0,color='black',lw=.5);axes[0,1].set(xlabel='Rounds after intervention',ylabel='Reject minus alternative risk',title='B  Full-cohort paired rejection',ylim=(-.05,.05));axes[0,1].legend(fontsize=8)
for j,arm in enumerate(['reject','include','swap','filter_disabled']):
    vals=[]
    for batch in batches:
        s=pairs[(pairs.batch==batch)&(pairs.byz_frac==0)&(pairs.horizon==10)]
        a=s[s.arm==('include' if arm=='reject' else arm)]
        col='reject_minority_accuracy' if arm=='reject' else 'alternative_minority_accuracy'
        vals.append(a.groupby('seed')[col].mean().mean())
    axes[1,0].bar(np.arange(3)+(j-1.5)*.18,vals,width=.18,label=arm,color=colors[arm])
axes[1,0].set(xticks=np.arange(3),xticklabels=labels,ylabel='Held-out minority-label accuracy',ylim=(0,1),title='C  Utility at horizon 10 (no attack)');axes[1,0].legend(fontsize=7,ncol=2)
for batch,label in zip(batches,labels):
    s=pairs[(pairs.batch==batch)&(pairs.byz_frac==0)&(pairs.arm=='include')]
    byseed=s.groupby(['seed','horizon']).delta_margin.mean().reset_index()
    avg=byseed.groupby('horizon').delta_margin.mean();axes[1,1].plot(avg.index,avg.values,label=label)
axes[1,1].axhline(0,color='black',lw=.5);axes[1,1].set(xlabel='Rounds after intervention',ylabel='Change in distance / cutoff',title='D  Geometry can change without retention');axes[1,1].legend(fontsize=7)
for ax in axes.flat:
    ax.grid(axis='y',alpha=.2);ax.tick_params(axis='x',labelsize=7)
fig.suptitle('Exploratory digits pilot — five reused seeds; no independent confirmation',fontsize=11)
fig.tight_layout(rect=(0,0,1,.96));fig.savefig(ROOT/'paper/figures/pilot_summary.pdf',bbox_inches='tight');fig.savefig(ROOT/'paper/figures/pilot_summary.png',dpi=180,bbox_inches='tight')
print((OUT/'summary.json').read_text())
