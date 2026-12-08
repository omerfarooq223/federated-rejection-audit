"""Independent array-level reconstruction of utility estimands and witnesses."""
import argparse,json,math,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
from experiments.pilot import har_utility as h
from experiments.verification.audit_digit_cases import read
import torch

def main():
    p=argparse.ArgumentParser();p.add_argument('--batch',type=Path,required=True);p.add_argument('--analysis',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(exist_ok=False);torch.set_num_threads(4)
    m=json.loads((a.batch/'manifest.json').read_text());cfg=m['config'];checked=read(a.analysis/'client_time_average.csv');summary=json.loads((a.analysis/'summary.json').read_text());families=[];rows=[];case_records=[]
    for seed in cfg['seeds']:
        cohort_values=[]
        for cohort,subjects in enumerate(cfg['cohorts']):
            folder=a.batch/f'seed{seed}_cohort{cohort}';data=read(folder/'outcomes.csv');prov=json.loads((folder/'provenance.json').read_text());values={}
            for policy in ['brae','all']:
                f=data[(data.policy==policy)&(data.omitted>=0)]
                # Cube axes=horizon, evaluated client, omitted client.
                cube=f.pivot(index=['horizon','client_id'],columns='omitted',values='accuracy').loc[pd.MultiIndex.from_product([range(1,11),range(6)],names=['horizon','client_id']),list(range(6))].to_numpy().reshape(10,6,6)
                reject=f.pivot(index=['horizon','client_id'],columns='omitted',values='rejected').loc[pd.MultiIndex.from_product([range(1,11),range(6)],names=['horizon','client_id']),list(range(6))].to_numpy().reshape(10,6,6)
                own=cube[:,np.arange(6),np.arange(6)];other=(cube.sum(axis=2)-own)/5;rejection_own=reject[:,np.arange(6),np.arange(6)];values[policy]=(other-own,rejection_own-(reject.sum(axis=2)-rejection_own)/5)
            G=values['brae'][0]-values['all'][0];cohort_values.append(float(G.mean()))
            for cid in range(6):
                r=checked[(checked.seed==seed)&(checked.cohort==cohort)&(checked.participant==prov['client_subjects'][cid])].iloc[0]
                for policy in ['brae','all']:
                    assert np.isclose(values[policy][0][:,cid].mean(),r['U_'+policy],rtol=0,atol=1e-14)
                    assert np.isclose(values[policy][1][:,cid].mean(),r['T_'+policy],rtol=0,atol=1e-14)
                assert np.isclose(G[:,cid].mean(),r.G,rtol=0,atol=1e-14)
            rows.append(dict(seed=seed,cohort=cohort,independent_array_mean_G=float(G.mean()),pass_all_client_horizons=True))
        families.append(float(np.mean(cohort_values)))
    expected=read(a.analysis/'seed_families.csv').set_index('seed').loc[cfg['seeds']].G.to_numpy();assert np.allclose(families,expected,rtol=0,atol=1e-14)
    primary=summary['primary_G_time_average'];mean=math.fsum(families)/32;var=math.fsum((x-mean)**2 for x in families)/31;amendment=summary['seed_conditioning_amendment'];q=math.prod(1-j/amendment['eligible_population'] for j in range(32));assert math.isclose(q,amendment['distinct_probability'],rel_tol=0,abs_tol=2e-15)
    L=math.log(4/(.05*q));half=math.sqrt(2*var*L/32)+28*L/(3*31)
    assert abs(mean-primary['mean'])<1e-14 and abs(mean-half-primary['primary_empirical_bernstein_lower'])<1e-14 and abs(mean+half-primary['primary_empirical_bernstein_upper'])<1e-14
    assert primary['primary_halfwidth']>=primary['nominal_iid_halfwidth']
    witnesses=[];selections=[('rejection_without_accuracy_cost',(checked.T_brae>1e-12)&(checked.U_brae<=1e-12)),('accuracy_cost_without_rejection_sensitivity',(checked.U_brae>1e-12)&(checked.T_brae<=1e-12))]
    for label,mask in selections:
        candidates=checked[mask].sort_values(['seed','cohort','participant']);assert len(candidates)>0;r=candidates.iloc[0];source=a.batch/f'seed{int(r.seed)}_cohort{int(r.cohort)}';dest=a.out/(label+'_replay');subjects=cfg['cohorts'][int(r.cohort)];h.run_case(cfg['common'],int(r.seed),subjects,dest)
        for filename in ['events.csv','outcomes.csv','client_summary.csv']:pd.testing.assert_frame_equal(read(source/filename),read(dest/filename),check_exact=True)
        assert json.loads((source/'final_hashes.json').read_text())==json.loads((dest/'final_hashes.json').read_text())
        witnesses.append(dict(kind=label,selection='Smallest(seed,cohort,participant) satisfying sign rule after full fixed-panel analysis; existence illustration,not independent confirmation',seed=int(r.seed),cohort=int(r.cohort),participant=int(r.participant),T_brae=float(r.T_brae),U_brae=float(r.U_brae),G=float(r.G),full_case_replay_exact=True))
    pd.DataFrame(rows).to_csv(a.out/'array_checks.csv',index=False);(a.out/'witnesses.json').write_text(json.dumps(witnesses,indent=2));result=dict(status='pass',cases=128,all_client_horizon_accuracy_and_rejection_contrasts_reconstructed=True,seed_means_and_conditional_bound_independently_recomputed=True,nonrescue_seed_amendment_only_widens=True,additional_exact_witness_replays=2,witnesses=witnesses);(a.out/'summary.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
