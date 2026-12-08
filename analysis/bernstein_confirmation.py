"""Frozen two-domain confirmation; no optional sample size or endpoint changes."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
import pandas as pd
from experiments.pilot.omission import omission_sensitivity


def bernstein(values,alpha=.025,low=-2.,high=2.):
    x=np.asarray(values,dtype=float);n=len(x)
    if n<2 or not np.isfinite(x).all() or x.min()<low-1e-12 or x.max()>high+1e-12:raise ValueError('Invalid bounded sample')
    mean=float(x.mean());variance=float(x.var(ddof=1));log=np.log(4/alpha)
    half=float(np.sqrt(2*variance*log/n)+(high-low)*7*log/(3*(n-1)))
    return dict(n=n,mean=mean,sample_variance=variance,halfwidth=half,lower=max(low,mean-half),upper=min(high,mean+half),alpha=alpha,known_range=[low,high],method='Maurer-Pontil2009 Thm4, two-sided union bound')


def analyze(root,amendment_path):
    manifest=json.loads((root/'manifest.json').read_text());cfg=manifest['config'];assert manifest['status']=='complete' and manifest['cases']==512
    summary=pd.read_csv(root/'summary.csv');assert len(summary)==512 and set(summary.seed)==set(cfg['seeds']) and summary.seed.is_unique
    rows=[]
    for seed in cfg['seeds']:
        d=root/f'seed{seed}';f=pd.read_csv(d/'outcomes.csv',float_precision='round_trip');at=f[f.horizon==30];assert len(f)==1080 and len(at)==36
        matrix=at.pivot(index='client_id',columns='arm',values='rejected').loc[range(6),[f'omit{i}' for i in range(6)]].to_numpy();t=omission_sensitivity(matrix);z=float(t[0]-t[1:].mean())
        saved=json.loads((d/'summary.json').read_text());assert np.allclose(saved['T'],t) and saved['Z']==z
        acc=at.pivot(index='client_id',columns='arm',values='client_accuracy').loc[range(6),[f'omit{i}' for i in range(6)]].to_numpy();ta=omission_sensitivity(acc)
        rows.append(dict(seed=seed,Z=z,focal_T=float(t[0]),other_T=float(t[1:].mean()),focal_accuracy_own_omission=float(ta[0]),other_accuracy_own_omission=float(ta[1:].mean())))
    frame=pd.DataFrame(rows);nominal=bernstein(frame.Z);amendment=json.loads(amendment_path.read_text());ci=bernstein(frame.Z,alpha=amendment['iid_tail_alpha']);ci['conditional_domain_alpha_target']=.025;z=frame.Z.to_numpy()
    return frame,dict(dataset=cfg['dataset'],primary=ci,registered_nominal_iid_interval=nominal,seed_uniqueness_correction=amendment['probability_iid_allowed_draws_all_distinct'],positive=int((z>0).sum()),zero=int((z==0).sum()),negative=int((z<0).sum()),mean_absolute_Z=float(np.abs(z).mean()),focal_T_mean=float(frame.focal_T.mean()),other_T_mean=float(frame.other_T.mean()),focal_accuracy_own_omission_mean=float(frame.focal_accuracy_own_omission.mean()),other_accuracy_own_omission_mean=float(frame.other_accuracy_own_omission.mean()),config_sha256=manifest['config_sha256'],scope='Seed/cohort distribution conditional on fixed data; no new-person population inference')


def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--fsdd-batch',type=Path,default=Path('experiments/results/fsdd_balanced_confirmation_v1'));p.add_argument('--wisdm-batch',type=Path,default=Path('experiments/results/wisdm_balanced_confirmation_v1'));p.add_argument('--seed-amendment',type=Path,default=Path('../research_docs/evidence/strengthening_v1/seed_conditioning_amendment.json'));a=p.parse_args();a.out.mkdir(exist_ok=False);results={}
    for dataset in ['fsdd','wisdm']:
        frame,result=analyze(getattr(a,dataset+'_batch'),a.seed_amendment);frame.to_csv(a.out/f'{dataset}_seed_endpoints.csv',index=False);results[dataset]=result
    f=results['fsdd']['primary'];w=results['wisdm']['primary'];r=dict(status='complete',seed_families=512,configurations=1024,family_alpha=.05,results=results,speaker_positive_conditional_mean_supported=f['lower']>0,phone_mean_equivalence_within_0_10_supported=w['lower']>=-.1 and w['upper']<=.1,cross_domain_mean_difference_interval=[f['lower']-w['upper'],f['upper']-w['lower']],no_optional_extension=True,old_protocols_unchanged=True)
    (a.out/'summary.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))

if __name__=='__main__':main()
