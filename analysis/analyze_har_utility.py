"""Frozen seed-family utility analysis; no outcome-dependent exclusions or rescue."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t

def interval(x,q):
    x=np.asarray(x,dtype=float);n=len(x);mean=float(x.mean());var=float(x.var(ddof=1));L=float(np.log(80/q));half=float(np.sqrt(2*var*L/n)+28*L/(3*(n-1)))
    descriptive=None if var==0 else [float(mean-t.ppf(.975,n-1)*np.sqrt(var/n)),float(mean+t.ppf(.975,n-1)*np.sqrt(var/n))]
    return dict(n=n,mean=mean,sample_variance=var,primary_empirical_bernstein_lower=max(-2.,mean-half),primary_empirical_bernstein_upper=min(2.,mean+half),primary_halfwidth=half,nominal_iid_halfwidth=float(np.sqrt(2*var*np.log(80)/n)+28*np.log(80)/(3*(n-1))),secondary_model_based_t_interval=descriptive,secondary_status='Descriptive/model-based only; never substituted for primary bound',positive=int((x>1e-12).sum()),zero=int((np.abs(x)<=1e-12).sum()),negative=int((x<-1e-12).sum()),min=float(x.min()),max=float(x.max()))
def main():
    p=argparse.ArgumentParser();p.add_argument('--batch',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--amendment',type=Path,required=True);a=p.parse_args();a.out.mkdir(exist_ok=False);m=json.loads((a.batch/'manifest.json').read_text());assert m['status']=='complete';cfg=m['config'];amendment=json.loads(a.amendment.read_text());assert amendment['frozen_config_sha256']==m['config_sha256'];seed_probability=amendment['distinct_probability'];rows=[];cases=[]
    for seed in cfg['seeds']:
        for cohort,subjects in enumerate(cfg['cohorts']):
            d=a.batch/f'seed{seed}_cohort{cohort}';f=pd.read_csv(d/'outcomes.csv',float_precision='round_trip');prov=json.loads((d/'provenance.json').read_text())
            for cid in range(6):
                for horizon in range(1,cfg['common']['horizon']+1):
                    v=dict(seed=seed,cohort=cohort,client_id=cid,participant=prov['client_subjects'][cid],focal=cid==0,horizon=horizon)
                    for policy in ['brae','all']:
                        q=f[(f.client_id==cid)&(f.horizon==horizon)&(f.policy==policy)].set_index('omitted');others=q.loc[[i for i in range(6) if i!=cid]]
                        v['U_'+policy]=float(others.accuracy.mean()-q.loc[cid,'accuracy']);v['T_'+policy]=float(q.loc[cid,'rejected']-others.rejected.mean());v['full_accuracy_'+policy]=float(q.loc[-1,'accuracy']);v['full_minus_own_accuracy_'+policy]=float(q.loc[-1,'accuracy']-q.loc[cid,'accuracy'])
                    v['G']=v['U_brae']-v['U_all'];rows.append(v)
    frame=pd.DataFrame(rows);frame.to_csv(a.out/'client_horizon_contrasts.csv',index=False)
    auc=frame.groupby(['seed','cohort','participant','focal'],as_index=False).mean(numeric_only=True);auc.to_csv(a.out/'client_time_average.csv',index=False)
    endpoint=frame[frame.horizon==cfg['common']['horizon']];family=auc.groupby('seed',as_index=False).mean(numeric_only=True);family.to_csv(a.out/'seed_families.csv',index=False)
    person=auc.groupby('participant',as_index=False).agg(cases=('seed','size'),focal_cases=('focal','sum'),mean_G=('G','mean'),mean_U_brae=('U_brae','mean'),mean_U_all=('U_all','mean'),mean_T_brae=('T_brae','mean'),full_accuracy_brae=('full_accuracy_brae','mean'),full_accuracy_all=('full_accuracy_all','mean'));person.to_csv(a.out/'participant_summary.csv',index=False)
    cohorts=auc.groupby('cohort',as_index=False).mean(numeric_only=True);cohorts.to_csv(a.out/'cohort_summary.csv',index=False)
    assert len(auc)==32*24 and len(person)==24 and len(family)==32 and person.cases.eq(32).all()
    primary=interval(family.G,seed_probability);paired_end=endpoint.groupby('seed').G.mean();end_summary=interval(paired_end,seed_probability)
    # Rejection increased after own omission (T>0) versus accuracy cost (U>0).
    sign=lambda z:np.where(z>1e-12,1,np.where(z< -1e-12,-1,0))
    cross=pd.crosstab(sign(auc.T_brae),sign(auc.U_brae));cross.to_csv(a.out/'rejection_utility_signs.csv')
    empirical=dict(client_seed_units=len(auc),rejection_positive=int((auc.T_brae>1e-12).sum()),utility_positive=int((auc.U_brae>1e-12).sum()),rejection_positive_without_positive_utility=int(((auc.T_brae>1e-12)&(auc.U_brae<=1e-12)).sum()),utility_positive_without_positive_rejection=int(((auc.U_brae>1e-12)&(auc.T_brae<=1e-12)).sum()),both_positive=int(((auc.T_brae>1e-12)&(auc.U_brae>1e-12)).sum()),opposite_nonzero_sign=int(((sign(auc.T_brae)*sign(auc.U_brae))==-1).sum()),utility_at_least_0_02=int((auc.U_brae>=.02).sum()),utility_at_most_minus0_02=int((auc.U_brae<=-.02).sum()))
    result=dict(status='complete',cases=128,seed_families=32,participants=24,development_subjects_excluded=list(range(1,7)),primary_G_time_average=primary,secondary_G_endpoint10=end_summary,mean_U_brae=float(family.U_brae.mean()),mean_U_all=float(family.U_all.mean()),full_mean_client_accuracy_brae=float(family.full_accuracy_brae.mean()),full_mean_client_accuracy_all=float(family.full_accuracy_all.mean()),person_mean_G_min=float(person.mean_G.min()),person_mean_G_max=float(person.mean_G.max()),rejection_utility_cross=empirical,config_sha256=m['config_sha256'],seed_conditioning_amendment=amendment,scope='Fixed24people/fourcohorts,32seed families; existing conditional trials unchanged; no population fairness/general null/mitigation superiority claim',decision='No new confirmatory positivity criterion; report primary conservative uncertainty and all signs. Operational.02 accuracy reference is not a validated harm tolerance.')
    (a.out/'summary.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
