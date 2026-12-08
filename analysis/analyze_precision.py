"""Frozen one-sided seed-event precision audit; conditional on a fixed client cohort."""
from pathlib import Path
import hashlib
import json
import math
import pandas as pd
from scipy.stats import beta,binom,binomtest

ROOT=Path(__file__).resolve().parents[1]


def upper_bound(events,n,alpha):
    if n<=0 or not 0<=events<=n or not 0<alpha<1:raise ValueError('Invalid binomial inputs')
    return 1. if events==n else float(beta.ppf(1-alpha,events+1,n-events))


def main():
    root=ROOT/'experiments/results/natural_fsdd_precision_v1'
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('--out',type=Path,default=ROOT/'analysis/natural_fsdd_precision_v1');args=parser.parse_args()
    out=args.out;out.mkdir(parents=True,exist_ok=False)
    m=json.loads((root/'manifest.json').read_text());cfg=m['config'];rule=cfg['precision'];alpha=rule['alpha']
    assert m['status']=='complete' and m['exit_code']==0
    assert hashlib.sha256((ROOT/'experiments/configs/natural_fsdd_precision_v1.json').read_bytes()).hexdigest()==m['config_sha256']
    for source,sha in m['source_hashes'].items():assert hashlib.sha256((root/'source_snapshot'/Path(source).name).read_bytes()).hexdigest()==sha
    # Check sidedness, the zero-event closed form and binomial-CDF inversion.
    for n in [10,29]:
        assert abs(upper_bound(0,n,.05)-(1-.05**(1/n)))<1e-12
        for k in [0,1,3,n-1,n]:
            u=upper_bound(k,n,.05)
            reference=binomtest(k,n,.1,alternative='less').proportion_ci(.95,method='exact').high
            assert abs(u-reference)<1e-10
            if k<n:assert abs(binom.cdf(k,n,u)-.05)<1e-10
    pd.DataFrame([dict(n=10,events=0,upper=upper_bound(0,10,.05)),dict(n=29,events=0,upper=upper_bound(0,29,.05))]).to_csv(out/'formula_checks.csv',index=False)
    cases=pd.read_csv(root/'scenario_summary.csv');assert len(cases)==58
    arms=['include','swap_lowest','swap_highest','swap_random','random_exclude'];seedrows=[];pairs=[];validations=[]
    for seed in cfg['seeds']:
        group=cases[cases.seed==seed];complete=True;changed=False;contrasts=0
        assert len(group)==2 and set(group.weight_mode)=={'uniform','staleness'}
        for _,case in group.iterrows():
            folder=root/case.scenario;summary=json.loads((folder/'summary.json').read_text())
            if summary['status']!='triggered':complete=False;continue
            frame=pd.read_csv(folder/'outcomes.csv')
            pd.testing.assert_frame_equal(frame[frame.arm=='reject'].drop(columns='arm').reset_index(drop=True),frame[frame.arm=='sham'].drop(columns='arm').reset_index(drop=True),check_exact=True)
            assignment=json.loads((folder/'interventions.json').read_text());k=len(assignment['natural_kept'])
            assert all(len(assignment['arms'][a]['kept'])==k for a in arms if a!='include')
            assert len(assignment['arms']['include']['kept'])==k+1
            event_frame=pd.read_csv(folder/'branch_events.csv')
            counts=event_frame[event_frame.horizon==0].groupby('arm').retained.sum()
            assert all(counts[a]==len(v['kept']) for a,v in assignment['arms'].items())
            hashes=json.loads((folder/'final_parameter_hashes.json').read_text());assert hashes['reject']==hashes['sham']
            if assignment['arms']['random_exclude']['omitted']==assignment['target']:assert hashes['random_exclude']==hashes['reject']
            at=frame[frame.horizon==30].set_index('arm');base=at.loc['reject']
            for arm in arms:
                alt=at.loc[arm];delta=int(base.shadow_rejected-alt.shadow_rejected);changed=changed or delta!=0;contrasts+=1
                pairs.append(dict(seed=seed,weight_mode=case.weight_mode,arm=arm,delta_rejection=delta,minority_accuracy_gain=alt.minority_accuracy-base.minority_accuracy,distance_margin_difference=base.normalized_distance-alt.normalized_distance))
            validations.append(dict(scenario=case.scenario,sham_exact=True,matched_budgets=True))
        seedrows.append(dict(seed=seed,complete=complete and contrasts==10,event_any_nonzero=(int(changed) if complete and contrasts==10 else None),observed_contrasts=contrasts))
    seeds=pd.DataFrame(seedrows);seeds.to_csv(out/'seed_events.csv',index=False);pd.DataFrame(validations).to_csv(out/'validation.csv',index=False)
    pairs=pd.DataFrame(pairs);pairs.to_csv(out/'primary_pairs.csv',index=False)
    means=pairs.groupby(['seed','arm'],as_index=False)[['delta_rejection','minority_accuracy_gain','distance_margin_difference']].mean()
    means['complete_seed']=means.seed.map(seeds.set_index('seed').complete);means.to_csv(out/'seed_means.csv',index=False)
    means[means.complete_seed].groupby('arm')[['delta_rejection','minority_accuracy_gain','distance_margin_difference']].agg(['count','mean','std','min','max']).to_csv(out/'seed_summary.csv')
    complete=bool(seeds.complete.all());n=len(seeds);events=int(seeds.event_any_nonzero.sum()) if complete else None
    upper=upper_bound(events,n,alpha) if complete else None
    result=dict(status='complete',independent_unit='seed under conditional iid seed-replication model; not a new person',seeds=n,cases=len(cases),complete_seed_count=int(seeds.complete.sum()),incomplete_seed_count=int((~seeds.complete).sum()),observed_events_among_complete_seeds=int(seeds.loc[seeds.complete,'event_any_nonzero'].sum()),complete_seed_records=complete,events=events,total_primary_contrasts=len(pairs),upper_probability_one_sided_95=upper,margin=rule['upper_probability_margin'],precision_pass=bool(complete and upper<rule['upper_probability_margin']),primary_sign_counts={str(k):int(v) for k,v in pairs.delta_rejection.value_counts().items()},assumptions='IID seed-driven stochastic replications conditional on this frozen six-speaker cohort, selected speaker, source, preprocessing, training and horizon30. No population, wearable, asynchronous deployment or other-horizon inference.',no_sample_expansion=True,method_reference='https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats._result_classes.BinomTestResult.proportion_ci.html',analysis_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),config_sha256=m['config_sha256'])
    (out/'summary.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))

if __name__=='__main__':main()
