"""Audit exact shams, intervention budgets and paired sensitivity outcomes."""
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
import argparse
parser=argparse.ArgumentParser();parser.add_argument('--batches',nargs='+',default=['sensitivity_cpu_v1','natural_fsdd_v1']);parser.add_argument('--out',type=Path,default=ROOT/'analysis/sensitivity_controls_v1');args=parser.parse_args()
OUT=args.out;OUT.mkdir(parents=True,exist_ok=False)
reports={};all_pairs=[];validation=[]
for batch in args.batches:
    root=ROOT/'experiments/results'/batch;manifest=json.loads((root/'manifest.json').read_text())
    assert manifest['status']=='complete' and manifest['exit_code']==0
    for filename,sha in manifest['source_hashes'].items():
        assert hashlib.sha256((root/'source_snapshot'/Path(filename).name).read_bytes()).hexdigest()==sha
    assert hashlib.sha256((ROOT/'experiments/configs'/f'{batch}.json').read_bytes()).hexdigest()==manifest['config_sha256']
    summary=pd.read_csv(root/'scenario_summary.csv');c=manifest['config'];assert len(summary)==len(c['seeds'])*len(c['weight_modes'])*len(c['trigger_min_rounds'])
    triggered=0;omitted_target=0;utility=[];prefix=0;choices=[]
    for _,case in summary.iterrows():
        folder=root/case.scenario;provenance=json.loads((folder/'provenance.json').read_text())
        assert not set(provenance['train_indices'])&set(provenance['test_indices'])
        parts=provenance['parts'];assert sum(len(x) for x in parts)==len(set(x for p in parts for x in p))
        result=json.loads((folder/'summary.json').read_text())
        if result['status']=='no_trigger':
            validation.append(dict(batch=batch,scenario=case.scenario,status='no_trigger',split_and_partitions_checked=True));continue
        triggered+=1;f=pd.read_csv(folder/'outcomes.csv');events=pd.read_csv(folder/'branch_events.csv')
        pd.testing.assert_frame_equal(f[f.arm=='reject'].drop(columns='arm').reset_index(drop=True),f[f.arm=='sham'].drop(columns='arm').reset_index(drop=True),check_exact=True)
        assignment=json.loads((folder/'interventions.json').read_text());k=len(assignment['natural_kept']);target=assignment['target']
        assert len(assignment['arms']['include']['kept'])==k+1
        for arm in ['swap_lowest','swap_highest','swap_random','random_exclude']:
            assert len(assignment['arms'][arm]['kept'])==k
        omitted_target+=int(assignment['arms']['random_exclude']['omitted']==target)
        budgets=events[events.horizon==0].groupby('arm').retained.sum()
        assert all(budgets[a]==len(v['kept']) for a,v in assignment['arms'].items())
        hashes=json.loads((folder/'final_parameter_hashes.json').read_text());assert hashes['reject']==hashes['sham']
        if assignment['arms']['random_exclude']['omitted']==target:assert hashes['random_exclude']==hashes['reject']
        # Prove the dimension refactor and new harness preserved old matched paths.
        if batch=='sensitivity_cpu_v1' and case.min_round==5:
            prior=ROOT/'experiments/results/heldout_cpu_v1'/f'seed{int(case.seed)}_minority2_{case.weight_mode}_byz0_loss0_labels0.6'/'outcomes.csv'
            old=pd.read_csv(prior)
            for newarm,oldarm in [('reject','reject'),('include','include'),('swap_lowest','swap')]:
                cols=['horizon','round','shadow_rejected','distance','cutoff','target_staleness','accuracy','macro_f1','minority_accuracy','majority_accuracy']
                pd.testing.assert_frame_equal(f[f.arm==newarm][cols].reset_index(drop=True),old[old.arm==oldarm][cols].reset_index(drop=True),check_exact=True)
            prefix+=1
        for arm in ['include','swap_lowest','swap_highest','swap_random','random_exclude']:
            for h in range(1,manifest['config']['horizon']+1):
                at=f[f.horizon==h].set_index('arm');a=at.loc['reject'];b=at.loc[arm]
                all_pairs.append(dict(batch=batch,scenario=case.scenario,seed=int(case.seed),weight_mode=case.weight_mode,min_round=int(case.min_round),trigger_round=assignment['trigger_round'],arm=arm,horizon=h,primary_horizon=manifest['config']['horizon'],delta_rejection=int(a.shadow_rejected-b.shadow_rejected),distance_margin_difference=float(a.normalized_distance-b.normalized_distance),minority_accuracy_gain=float(b.minority_accuracy-a.minority_accuracy)))
        final=f[(f.horizon==manifest['config']['horizon'])&(f.arm=='reject')].iloc[0];utility.append(dict(scenario=case.scenario,accuracy=final.accuracy,minority_accuracy=final.minority_accuracy))
        choices.append(dict(scenario=case.scenario,target=target,**{a+'_omitted':x['omitted'] for a,x in assignment['arms'].items() if a.startswith('swap') or a=='random_exclude'}))
        validation.append(dict(batch=batch,scenario=case.scenario,status='triggered',split_and_partitions_checked=True,sham_exact=True,matched_budgets=True))
    pd.DataFrame(choices).to_csv(OUT/f'{batch}_donors.csv',index=False)
    reports[batch]=dict(cases=len(summary),triggered=triggered,no_trigger=len(summary)-triggered,random_omitted_target=omitted_target,old_trajectory_matches=prefix,reference_terminal_utility=utility)

pairs=pd.DataFrame(all_pairs);pairs.to_csv(OUT/'paired_outcomes.csv',index=False)
pairs[pairs.horizon==pairs.primary_horizon].to_csv(OUT/'primary_outcomes.csv',index=False)
seedmeans=pairs.groupby(['batch','seed','arm','horizon'],as_index=False)[['delta_rejection','distance_margin_difference','minority_accuracy_gain']].mean();seedmeans.to_csv(OUT/'seed_means.csv',index=False)
for batch in reports:
    p=pairs[pairs.batch==batch];primary=p[p.horizon==p.primary_horizon]
    reports[batch]['primary_horizon']=int(p.primary_horizon.iloc[0]) if len(p) else None
    reports[batch]['h10_sign_counts']={str(k):int(v) for k,v in p[p.horizon==10].delta_rejection.value_counts().items()}
    reports[batch]['primary_contrasts']=len(primary)
    reports[batch]['primary_sign_counts']={str(k):int(v) for k,v in primary.delta_rejection.value_counts().items()}
    reports[batch]['all_horizon_sign_counts']={str(k):int(v) for k,v in p.delta_rejection.value_counts().items()}
    reports[batch]['primary_mean_by_arm']=primary.groupby('arm').delta_rejection.mean().to_dict()
    reports[batch]['mean_future_by_arm']=p.groupby('arm').delta_rejection.mean().to_dict()
    reports[batch]['interpretation']='Exploratory paired diagnostics conditional on eligible natural rejection. Seed-level means retained; dependent arms/triggers/rounds are not independent evidence. Random omission is an oracle diagnostic, not a defense.'
pd.DataFrame(validation).to_csv(OUT/'validation.csv',index=False)
(OUT/'summary.json').write_text(json.dumps(reports,indent=2))
print(json.dumps(reports,indent=2))
