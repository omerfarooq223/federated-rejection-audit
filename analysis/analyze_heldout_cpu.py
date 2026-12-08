"""Validate and summarize the prospectively fixed new-seed CPU extension."""
from pathlib import Path
import hashlib
import json
import re
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
RUN=ROOT/'experiments/results/heldout_cpu_v1'
OUT=ROOT/'analysis/heldout_cpu_v1'
manifest=json.loads((RUN/'manifest.json').read_text())
assert manifest['status']=='complete' and manifest['exit_code']==0
scenarios=pd.read_csv(RUN/'scenario_summary.csv')
old=json.loads((ROOT/'experiments/configs/pilot_v2.json').read_text())
new=manifest['config'];assert not set(new['seeds'])&set(old['seeds'])
assert len(new['seeds'])==10 and len(scenarios)==120
for key,value in old.items():
    if key not in ['seeds','status']:assert new[key]==value,(key,new[key],value)
for name,expected in manifest['source_hashes'].items():
    assert hashlib.sha256((RUN/'source_snapshot'/Path(name).name).read_bytes()).hexdigest()==expected
OUT.mkdir(exist_ok=False)
records=[];budget_checks=0
for _,scenario in scenarios.iterrows():
    if scenario.status!='triggered':continue
    folder=RUN/scenario.scenario
    provenance=json.loads((folder/'provenance.json').read_text())
    assert not set(provenance['train_indices'])&set(provenance['test_indices'])
    parts=provenance['parts'];assert all(len(p)==100 for p in parts)
    assert len(set(sum(parts,[])))==1000
    frame=pd.read_csv(folder/'outcomes.csv')
    assert set(frame.arm)=={'reject','include','swap','filter_disabled'}
    assert len(frame)==40
    for arm in frame.arm.unique():assert set(frame[frame.arm==arm].horizon)==set(range(1,11))
    events=pd.read_csv(folder/'branch_events.csv');intervention=events[events.horizon==0]
    counts=intervention.groupby('arm').retained.sum()
    assert counts['swap']==counts['reject'] and counts['include']==counts['reject']+1
    target=int(scenario.target)
    for arm in ['include','swap']:
        row=intervention[(intervention.arm==arm)&(intervention.client_id==target)].iloc[0]
        assert row.honest and row.retained
    budget_checks+=1
    base=frame[frame.arm=='reject'].set_index('horizon')
    for arm in ['include','swap']:
        other=frame[frame.arm==arm].set_index('horizon')
        for h in base.index:
            a=base.loc[h];b=other.loc[h]
            records.append(dict(scenario=scenario.scenario,seed=int(scenario.seed),minority_clients=int(scenario.minority_clients),
                weight_mode=scenario.weight_mode,minority_label_fraction=float(scenario.minority_label_fraction),arm=arm,horizon=int(h),
                delta_rejection=float(a.shadow_rejected-b.shadow_rejected),
                delta_margin=float(a.distance/a.cutoff-b.distance/b.cutoff),
                minority_accuracy_gain=float(b.minority_accuracy-a.minority_accuracy)))
pairs=pd.DataFrame(records);pairs.to_csv(OUT/'paired_outcomes.csv',index=False)
primary=pairs[pairs.horizon==10]
byseed=primary.groupby(['seed','arm']).agg(mean_delta=('delta_rejection','mean'),mean_minority_accuracy_gain=('minority_accuracy_gain','mean'),n_configurations=('scenario','nunique')).reset_index()
byseed.to_csv(OUT/'seed_summary.csv',index=False)
byconfig=primary.groupby(['minority_clients','weight_mode','minority_label_fraction','arm']).agg(n_seed=('seed','nunique'),mean_delta=('delta_rejection','mean'),minority_accuracy_gain=('minority_accuracy_gain','mean')).reset_index()
byconfig.to_csv(OUT/'configuration_summary.csv',index=False)
log=(ROOT/'experiments/results/heldout_cpu_v1.log').read_text()
match=re.search(r'^\s*(\d+)\s+maximum resident set size\s*$',log,re.M)
resource={'grid_wall_seconds':manifest['wall_seconds'],'maximum_rss_bytes':int(match.group(1)) if match else None}
match=re.search(r'^\s*([\d.]+) real\s+([\d.]+) user\s+([\d.]+) sys',log,re.M)
if match:resource.update(process_elapsed_seconds=float(match.group(1)),user_seconds=float(match.group(2)),system_seconds=float(match.group(3)))
summary=dict(status='complete',scope='Same-laptop held-out-seed extension; not independent environment or new dataset',seeds=new['seeds'],
    planned_configurations=120,triggered_configurations=int((scenarios.status=='triggered').sum()),no_trigger_configurations=int((scenarios.status!='triggered').sum()),
    primary_contrasts=len(primary),h10_positive=int((primary.delta_rejection>0).sum()),h10_negative=int((primary.delta_rejection<0).sum()),h10_zero=int((primary.delta_rejection==0).sum()),
    future_contrasts=len(pairs),future_positive=int((pairs.delta_rejection>0).sum()),future_negative=int((pairs.delta_rejection<0).sum()),
    include_h10_mean=float(primary[primary.arm=='include'].delta_rejection.mean()),swap_h10_mean=float(primary[primary.arm=='swap'].delta_rejection.mean()),
    include_future_mean=float(pairs[pairs.arm=='include'].delta_rejection.mean()),swap_future_mean=float(pairs[pairs.arm=='swap'].delta_rejection.mean()),
    completed_budget_and_data_checks=budget_checks,resource=resource,
    analysis_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
(OUT/'summary.json').write_text(json.dumps(summary,indent=2))
fig,axes=plt.subplots(1,2,figsize=(9,3.5))
for arm,marker in [('include','o'),('swap','x')]:
    df=byseed[byseed.arm==arm];axes[0].plot(df.seed.astype(str),df.mean_delta,marker=marker,label=arm)
    grouped=pairs[pairs.arm==arm].groupby(['seed','horizon']).delta_rejection.mean().reset_index()
    for seed,data in grouped.groupby('seed'):axes[1].plot(data.horizon,data.delta_rejection,alpha=.15,lw=.8)
    means=grouped.groupby('horizon').delta_rejection.mean();axes[1].plot(means.index,means,marker=marker,label=arm,lw=2)
axes[0].set(xlabel='Held-out seed',ylabel='Mean paired rejection difference',title='A  Horizon 10, averaged within seed')
axes[1].set(xlabel='Rounds after intervention',ylabel='Reject minus alternative risk',title='B  Trajectories: light lines show seeds')
for ax in axes:
    ax.axhline(0,color='black',lw=.5);ax.grid(alpha=.2);ax.legend(fontsize=8)
fig.suptitle('Ten new seeds, same CPU environment — descriptive contrasts',fontsize=11)
fig.tight_layout();fig.savefig(ROOT/'paper/figures/heldout_cpu_summary.pdf',bbox_inches='tight');fig.savefig(ROOT/'paper/figures/heldout_cpu_summary.png',dpi=180,bbox_inches='tight')
print(json.dumps(summary,indent=2));print(byseed.to_string(index=False))
