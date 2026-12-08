"""Prospectively specified exact categorical inference; no trigger imputation."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import beta


def exact_interval(k,n,alpha=.05):
    if not 0<=k<=n or n<1:raise ValueError('Invalid binomial counts')
    return (0. if k==0 else float(beta.ppf(alpha/2,k,n-k+1)),1. if k==n else float(beta.ppf(1-alpha/2,k+1,n-k)))


def contrast_interval(values,alpha=.05,family=1):
    v=np.asarray(values);assert len(v)>0 and np.isin(v,[-1,0,1]).all()
    positive=int((v==1).sum());negative=int((v==-1).sum());n=len(v)
    lp,up=exact_interval(positive,n,alpha/(2*family));ln,un=exact_interval(negative,n,alpha/(2*family))
    return dict(n=n,positive=positive,zero=int((v==0).sum()),negative=negative,mean=float(v.mean()),lower=lp-un,upper=up-ln,width=up-ln-lp+un)


def main():
    p=argparse.ArgumentParser();p.add_argument('--batch',type=Path,required=True);p.add_argument('--out',type=Path,required=True);args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=False);m=json.loads((args.batch/'manifest.json').read_text());c=m['config'];assert m['status']=='complete'
    s=pd.read_csv(args.batch/'scenario_summary.csv');assert len(s)==len(c['seeds'])==160 and set(s.seed)==set(c['seeds']) and s.seed.is_unique
    pairs=[];trajectories=[];rows=0
    arms=['include','swap_lowest','swap_highest','swap_random','random_exclude']
    for r in s.itertuples():
        case=args.batch/r.scenario;summary=json.loads((case/'summary.json').read_text());assert summary['status']==r.status
        if r.status=='no_trigger':assert not (case/'outcomes.csv').exists();continue
        f=pd.read_csv(case/'outcomes.csv',float_precision='round_trip');assert len(f)==7*30
        events=pd.read_csv(case/'branch_events.csv',float_precision='round_trip');assert len(events)==7*31*6;rows+=len(events)
        pd.testing.assert_frame_equal(f[f.arm=='reject'].drop(columns='arm').reset_index(drop=True),f[f.arm=='sham'].drop(columns='arm').reset_index(drop=True),check_exact=True)
        rules=json.loads((case/'interventions.json').read_text());k=len(rules['natural_kept']);target=rules['target']
        for arm in ['swap_lowest','swap_highest','swap_random','random_exclude']:assert len(rules['arms'][arm]['kept'])==k
        assert target in rules['arms']['swap_random']['kept'] and target not in rules['natural_kept']
        for h in range(1,31):
            at=f[f.horizon==h].set_index('arm')
            for arm in arms:
                d=int(at.loc['reject','shadow_rejected']-at.loc[arm,'shadow_rejected'])
                item=dict(seed=r.seed,arm=arm,horizon=h,delta=d,accuracy_delta=float(at.loc[arm,'accuracy']-at.loc['reject','accuracy']),minority_accuracy_delta=float(at.loc[arm,'minority_accuracy']-at.loc['reject','minority_accuracy']))
                trajectories.append(item)
                if h==30:
                    assert d==summary['delta_'+arm];pairs.append(item)
    f=pd.DataFrame(pairs);f.to_csv(args.out/'endpoint_pairs.csv',index=False);pd.DataFrame(trajectories).to_csv(args.out/'trajectories.csv',index=False)
    triggered=int((s.status=='triggered').sum());primary=contrast_interval(f[f.arm=='swap_random'].delta)
    secondary={a:contrast_interval(f[f.arm==a].delta,family=5) for a in arms}
    result=dict(protocol_sha256=m['config_sha256'],cases=len(s),triggered=triggered,no_trigger=len(s)-triggered,trigger_probability=triggered/len(s),trigger_interval=exact_interval(triggered,len(s)),primary=primary,secondary=secondary,precision_pass=primary['width']<=.2,precision_target_width=.2,branch_rows_checked=rows,shams_exact=True,unit='independent seed, conditional on eligible trigger in fixed six-speaker cohort',old_precision_criterion='unchanged non-pass; distinct estimand',continuous_descriptives={a:{k:dict(mean=float(g[k].mean()),sd=float(g[k].std(ddof=1)),min=float(g[k].min()),max=float(g[k].max())) for k in ['accuracy_delta','minority_accuracy_delta']} for a,g in f.groupby('arm')})
    (args.out/'summary.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))

if __name__=='__main__':main()
