"""Independent array contrasts and fixed-family uncertainty; no seed selection."""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from analysis.analyze_har_utility import interval

def main():
    p=argparse.ArgumentParser();p.add_argument('--batch',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(exist_ok=False);m=json.loads((a.batch/'manifest.json').read_text());assert m['status']=='complete' and m['cases']==64;cfg=m['config'];rows=[];input_hashes={}
    for seed in cfg['seeds']:
        for cohort in range(4):
            d=a.batch/f'seed{seed}_cohort{cohort}';p=d/'outcomes.csv';f=pd.read_csv(p,float_precision='round_trip');input_hashes[str(p)]=hashlib.sha256(p.read_bytes()).hexdigest();prov=json.loads((d/'provenance.json').read_text());assert len(f)==840 and not f.duplicated(['policy','omitted','horizon','client_id']).any()
            # Build explicit[p,omission,horizon,client] tensors, separate from group-by estimator.
            accuracy=np.empty((2,7,10,6));rejection=np.empty_like(accuracy)
            for pi,policy in enumerate(['fltrust','all']):
                for ji,j in enumerate([-1,*range(6)]):
                    q=f[(f.policy==policy)&(f.omitted==j)].sort_values(['horizon','client_id']);assert len(q)==60
                    accuracy[pi,ji]=q.accuracy.to_numpy().reshape(10,6);rejection[pi,ji]=q.rejected.to_numpy().reshape(10,6)
            for cid in range(6):
                others=[j+1 for j in range(6) if j!=cid]
                U=np.take(accuracy,others,axis=1)[:,:,:,cid].mean(axis=1)-accuracy[:,cid+1,:,cid];T=rejection[:,cid+1,:,cid]-np.take(rejection,others,axis=1)[:,:,:,cid].mean(axis=1)
                for h in range(10):
                    v=dict(seed=seed,cohort=cohort,participant=prov['client_subjects'][cid],client_id=cid,focal=cid==0,horizon=h+1,U_fltrust=float(U[0,h]),U_all=float(U[1,h]),T_fltrust=float(T[0,h]),T_all=float(T[1,h]),G=float(U[0,h]-U[1,h]),full_accuracy_fltrust=float(accuracy[0,0,h,cid]),full_accuracy_all=float(accuracy[1,0,h,cid]));rows.append(v)
                    for pi,policy in enumerate(['fltrust','all']):
                        q=f[(f.client_id==cid)&(f.horizon==h+1)&(f.policy==policy)].set_index('omitted');assert np.isclose(v['U_'+policy],q.loc[[i for i in range(6) if i!=cid]].accuracy.mean()-q.loc[cid,'accuracy'],rtol=0,atol=1e-15);assert np.isclose(v['T_'+policy],q.loc[cid,'rejected']-q.loc[[i for i in range(6) if i!=cid]].rejected.mean(),rtol=0,atol=1e-15)
    frame=pd.DataFrame(rows);auc=frame.groupby(['seed','cohort','participant','focal'],as_index=False).mean(numeric_only=True);family=auc.groupby('seed',as_index=False).mean(numeric_only=True);assert len(auc)==384 and len(family)==16 and len(frame)==3840
    for name,table in [('client_horizon_contrasts',frame),('client_time_average',auc),('seed_families',family),('participant_summary',auc.groupby('participant',as_index=False).mean(numeric_only=True))]:table.to_csv(a.out/(name+'.csv'),index=False)
    eps=1e-12;t=auc.T_fltrust.to_numpy();u=auc.U_fltrust.to_numpy();g=auc.G.to_numpy();count=lambda x:int(np.sum(x));counts=dict(pairs=len(auc),positive_T=count(t>eps),positive_U=count(u>eps),T_positive_U_nonpositive=count((t>eps)&(u<=eps)),U_positive_T_nonpositive=count((u>eps)&(t<=eps)),U_at_least_0_02=count(u>=.02),U_at_least_0_02_T_nonpositive=count((u>=.02)&(t<=eps)),U_positive_G_nonpositive=count((u>eps)&(g<=eps)),U_at_least_0_02_G_nonpositive=count((u>=.02)&(g<=eps)))
    summary=dict(status='complete',cases=64,seed_families=16,participants=24,primary_G_time_average=interval(family.G,cfg['seed_sampling']['distinct_probability']),mean_U_fltrust=float(family.U_fltrust.mean()),mean_U_all=float(family.U_all.mean()),full_accuracy_fltrust=float(family.full_accuracy_fltrust.mean()),full_accuracy_all=float(family.full_accuracy_all.mean()),counts=counts,config_sha256=m['config_sha256'],scope='Fixed24people; scores are ephemeral, T refers to zero score before aggregation, U accuracy after aggregation; G whole-rule continuation interaction, not pure gating/mediation/defense ranking',decision='Descriptive transfer; no new positivity/equivalence rule; earlier failed criteria unchanged',input_hashes=input_hashes)
    (a.out/'summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps({k:v for k,v in summary.items() if k!='input_hashes'},indent=2))
if __name__=='__main__':main()
