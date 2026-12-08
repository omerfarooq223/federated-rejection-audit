"""Checked balanced omission outputs and preregistered bounded inference."""
import argparse,json
from pathlib import Path
import numpy as np
import pandas as pd
from experiments.pilot.omission import omission_sensitivity


def main():
    p=argparse.ArgumentParser();p.add_argument('--batch',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(exist_ok=False)
    m=json.loads((a.batch/'manifest.json').read_text());cfg=m['config'];assert m['status']=='complete';summary=pd.read_csv(a.batch/'summary.csv');assert len(summary)==len(cfg['seeds']) and set(summary.seed)==set(cfg['seeds'])
    endpoints=[];trajectories=[];subjects=set()
    for r in summary.itertuples():
        d=a.batch/f'seed{r.seed}';prov=json.loads((d/'provenance.json').read_text());subjects.update(prov.get('client_subjects',prov.get('client_speakers',[])))
        f=pd.read_csv(d/'outcomes.csv',float_precision='round_trip');events=pd.read_csv(d/'events.csv',float_precision='round_trip');assign=json.loads((d/'assignments.json').read_text());n=6
        assert len(f)==6*6*cfg['horizon'] and len(events)==6*6*(cfg['horizon']+1) and not f.duplicated(['arm','horizon','client_id']).any()
        for j in range(n):
            assert assign[f'omit{j}']==[i for i in range(n) if i!=j]
            e=events[(events.arm==f'omit{j}')&(events.horizon==0)];assert e.loc[e.retained,'client_id'].tolist()==assign[f'omit{j}'] and np.isclose(e.aggregation_weight.sum(),1.)
        for h,g in f.groupby('horizon'):
            mat=g.pivot(index='client_id',columns='arm',values='rejected').loc[range(n),[f'omit{i}' for i in range(n)]].to_numpy();t=omission_sensitivity(mat);z=float(t[0]-t[1:].mean())
            acc=g.pivot(index='client_id',columns='arm',values='client_accuracy').loc[range(n),[f'omit{i}' for i in range(n)]].to_numpy();own_acc=omission_sensitivity(acc)
            item=dict(seed=r.seed,horizon=int(h),Z=z,T_focal=float(t[0]),T_others=float(t[1:].mean()),focal_own_omission_accuracy_change=float(own_acc[0]),others_own_omission_accuracy_change=float(own_acc[1:].mean()),T=t.tolist())
            trajectories.append(item)
            if h==cfg['horizon']:
                old=json.loads((d/'summary.json').read_text());assert old['Z']==z and np.allclose(old['T'],t);endpoints.append(item)
    e=pd.DataFrame(endpoints);e.to_csv(a.out/'seed_endpoints.csv',index=False);pd.DataFrame(trajectories).to_csv(a.out/'trajectories.csv',index=False)
    z=e.Z.to_numpy();half=4*np.sqrt(np.log(2/.05)/(2*len(z)));boot=np.random.default_rng(2026112518).choice(z,(10000,len(z)),replace=True).mean(axis=1)
    result=dict(status='pass',cases=len(e),dataset=cfg['dataset'],people_or_speakers_observed=sorted(subjects),primary=dict(mean=float(z.mean()),sd=float(z.std(ddof=1)),positive=int((z>0).sum()),zero=int((z==0).sum()),negative=int((z<0).sum()),hoeffding95=[max(-2.,float(z.mean()-half)),min(2.,float(z.mean()+half))],exploratory_bootstrap95=np.quantile(boot,[.025,.975]).tolist(),bootstrap_note='Descriptive paired-seed percentile interval; zero spread does not establish equivalence'),focal_T_mean=float(e.T_focal.mean()),other_T_mean=float(e.T_others.mean()),focal_accuracy_own_omission_mean=float(e.focal_own_omission_accuracy_change.mean()),other_accuracy_own_omission_mean=float(e.others_own_omission_accuracy_change.mean()),budget_and_outcome_links_checked=True,interpretation='Fixed-round oracle diagnostic with identical5 contributors; no trigger conditioning or population-level person inference')
    (a.out/'summary.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))

if __name__=='__main__':main()
