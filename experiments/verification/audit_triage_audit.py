"""All-case raw/observability/accounting audit and preselected exact replays."""
import argparse,gzip,hashlib,json,math,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
import torch

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def jread(p):return json.loads(p.read_text())
def gzread(p):
    with gzip.open(p,'rt') as f:return json.load(f)
def target(d):return float(np.mean([(sum(d[i,j] for j in range(6) if i!=j)/5-d[i,i]) for i in range(6)]))
def sealed_check(path,claimed):
    assert sha(path)==claimed,'Sealed forecast changed after oracle completion'
    return jread(path)

def verify_old_profile(profile,domain):
    old=pd.read_csv(ROOT/'experiments/results/budgeted_audit_pilot_v1/case_budget_metrics.csv',float_precision='round_trip');old=old[(old.domain==domain)&(old.method=='paired_kernel')&(old.budget==3)];rows=[dict(seed=int(r.seed),cohort=int(r.cohort),G=float(r.target_G)) for r in old.itertuples()]
    files=sorted((ROOT/f'experiments/results/predictive_audit_{domain}_v1').glob('calibration_*/result.json'));assert len(files)==59
    for p in files:
        r=jread(p);rows.append(dict(seed=r['seed'],cohort=r['cohort'],G=r['G']))
    f=pd.DataFrame(rows)
    for c,g in f.groupby('cohort'):
        mu=float(g.G.mean());errors=[]
        for seed,h in g.groupby('seed'):
            train=g[g.seed!=seed];m=float(train.G.mean());errors.extend((h.G-m).to_numpy())
        scale=max(.001,float(np.sqrt(np.mean(np.array(errors)**2))));p=profile['cohorts'][str(int(c))];maximum=float(abs(g.G-mu).max());assert abs(mu-p['mu'])<1e-14 and abs(scale-p['scale'])<1e-14 and abs(maximum-p['maximum_development_error'])<1e-14;assert bool(maximum<=.02)==p['eligible'] and len(g)==p['development_cases']

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(exist_ok=False);(a.out/'auditor_source.py').write_text(Path(__file__).read_text());torch.set_num_threads(2);records=[];replays=[];source_hashes={};checked=0;rawrows=0;eventrows=0;plan_checks=0
    gen=jread(ROOT.parent/'research_docs/evidence/state_aware_audit_v1/query_generation_and_accounting.json')
    for domain in ['brae','fltrust']:
        root=ROOT/f'experiments/results/triage_audit_{domain}_v2';manifest=jread(root/'manifest.json');assert manifest['status']=='complete' and manifest['cases']==119;cfg=jread(root/'config.json');profile=jread(root/'profile.json')[domain];verify_old_profile(profile,domain);assert sha(root/'config.json')==manifest['config_sha256'] and sha(root/'profile.json')==cfg['profile_sha256']
        for name,h in manifest['source_hashes'].items():assert sha(ROOT/name)==sha(root/'source_snapshot'/name)==h
        source_hashes[domain]=manifest['source_hashes'];rng=np.random.default_rng(cfg['seed_sampling']['generator_seeds'][domain]);exclude=set(cfg['seed_sampling']['excluded_old_seeds']);cal_scores=[]
        for phase,n in [('calibration',59),('evaluation',60)]:
            for index,row in enumerate(cfg['queries'][domain][phase]):
                while True:
                    seed=int(rng.integers(1,2147483647))
                    if seed not in exclude:break
                cohort=int(rng.integers(0,4));order=rng.permutation(6).tolist();assert row==dict(trial_id=f'{phase}_{index:03d}',seed=seed,cohort=cohort,order=order)
                path=root/row['trial_id'];r=jread(path/'result.json');assert r['status']=='complete' and r['seed']==seed and r['cohort']==cohort and r['order']==order
                f=pd.read_csv(path/'outcomes.csv.gz',float_precision='round_trip');events=pd.read_csv(path/'events.csv.gz',float_precision='round_trip');assert len(f)==720 and len(events)==792;assert not f.duplicated(['policy','omitted','horizon','client_id']).any();assert f.accuracy.between(0,1).all();rawrows+=len(f);eventrows+=len(events)
                matrices=[]
                for policy in [domain,'all']:
                    matrix=f[f.policy==policy].pivot_table(index='client_id',columns='omitted',values='accuracy',aggfunc='mean').reindex(index=range(6),columns=range(6)).to_numpy();assert np.isfinite(matrix).all();matrices.append(matrix)
                    q=events[events.policy==policy]
                    for omitted,part in q.groupby('omitted'):
                        atfork=part[part.horizon==0];assert atfork[atfork.retained].client_id.tolist()==[i for i in range(6) if i!=omitted];np.testing.assert_allclose(atfork.aggregation_weight,[.2 if i!=omitted else 0 for i in range(6)],rtol=0,atol=1e-15)
                        later=part[part.horizon>0]
                        if policy=='all':assert later.retained.all();np.testing.assert_allclose(later.aggregation_weight,1/6,rtol=0,atol=1e-15)
                        elif domain=='fltrust':
                            expected=later.groupby('horizon').score.transform(lambda x:x/(x.sum()+1e-9));np.testing.assert_allclose(later.aggregation_weight,expected,rtol=1e-12,atol=1e-15)
                d=matrices[0]-matrices[1];np.testing.assert_allclose(d,np.load(path/'paired_accuracy_difference.npy'),rtol=0,atol=1e-15);g=target(d);assert abs(g-r['G'])<1e-13
                stratum=profile['cohorts'][str(cohort)];raw_error=abs(g-stratum['mu']);score=raw_error/stratum['scale'] if stratum['eligible'] else 0.;assert abs(score-r['simultaneous_score'])<1e-10 and abs(raw_error-r['raw_prior_error'])<1e-13 and stratum['eligible']==r['eligible_forecast_stratum']
                prov=gzread(path/'provenance.json.gz');assert prov['byzantine_ids']==[] and sorted(prov['client_subjects'])==sorted(cfg['rules'][domain]['cohorts'][cohort]);assert not set(prov['train_indices'])&set(prov['test_indices']);assert prov['client_label_counts']==[[10]*6]*6
                warm=gzread(path/'warmup.json.gz');rounds=cfg['rules'][domain]['common']['fork_round'];assert len(warm)==rounds-1 and warm[-1]['parameters']==r['fork_hash'];saved=torch.load(path/'fork_state.pt',map_location='cpu',weights_only=False)
                from experiments.pilot import causal
                assert causal.parameter_digest(saved['params'])==r['fork_hash'] and saved['round']==rounds-1
                plans=jread(path/'minibatch_plan_hashes.json');assert len(plans)==(rounds+10)*6
                for key,h in plans.items():
                    rr,cid=map(int,key.split(':'))
                    if domain=='brae':
                        from experiments.pilot.architecture_sensitivity import index_plan
                        arrays=index_plan(seed,rr,cid,60,2)
                    else:arrays=[np.random.default_rng(np.random.SeedSequence([seed,rr,cid,26591])).choice(60,32,replace=False)]
                    assert causal.digest_arrays(*arrays)==h;plan_checks+=1
                ledger=jread(path/'ledger.json');assert len(ledger)==6 and [z['omitted'] for z in ledger]==order and sum(z['branches'] for z in ledger)==12
                if phase=='calibration':cal_scores.append(score);assert all(z['phase']=='calibration' for z in ledger)
                else:
                    cal=jread(root/'calibration.json');q=cal['q'];sealed=sealed_check(path/'sealed_audit.json',r['sealed_sha256']);k=0 if stratum['eligible'] and q*stratum['scale']<=.02 else 6;assert sealed['k']==k and sealed['queried_columns']==order[:k] and sealed['q']==q and sealed['branches']==r['operational_branches']==2*k;assert r['oracle_branches']==12-2*k and r['oracle_begin_ns']>=sealed['sealed_ns'];assert [z['phase'] for z in ledger]==['audit']*k+['oracle']*(6-k)
                    predicted=g if k==6 else stratum['mu'];rad=0 if k==6 else q*stratum['scale'];assert sealed['output_mode']==('exact' if k==6 else 'forecast');lower=max(-2,predicted-rad);upper=min(2,predicted+rad);assert abs(predicted-sealed['estimate'])<1e-13 and abs(lower-sealed['lower'])<1e-13 and abs(upper-sealed['upper'])<1e-13;assert sealed['halfwidth']<=.02+1e-12
                    records.append(dict(domain=domain,cohort=cohort,k=k,mode='forecast' if k==0 else 'exact',covered=lower-1e-12<=g<=upper+1e-12))
                checked+=1
            if phase=='calibration':assert abs(max(cal_scores)-jread(root/'calibration.json')['q'])<1e-10
        # First case from each phase was selected before outcomes.
        from experiments.pilot.triage_audit import run_trial
        selections=[('calibration',cfg['queries'][domain]['calibration'][0])];q_final=jread(root/'calibration.json')['q']
        for mode in ['forecast','exact']:
            eligible=[]
            for row in cfg['queries'][domain]['evaluation']:
                pco=profile['cohorts'][str(row['cohort'])];isforecast=pco['eligible'] and q_final*pco['scale']<=.02
                if isforecast==(mode=='forecast'):eligible.append(row)
            assert eligible;selections.append(('evaluation',eligible[0]))
        for phase,row in selections:
            original=root/row['trial_id'];dest=a.out/f"replay_{domain}_{row['trial_id']}";q=None if phase=='calibration' else q_final;run_trial(cfg,domain,phase,row,profile,q,dest)
            for name in ['outcomes.csv.gz','events.csv.gz','paired_accuracy_difference.npy','final_hashes.json','minibatch_plan_hashes.json']:assert sha(original/name)==sha(dest/name),(domain,phase,name)
            assert gzread(original/'provenance.json.gz')==gzread(dest/'provenance.json.gz') and gzread(original/'warmup.json.gz')==gzread(dest/'warmup.json.gz')
            if phase=='evaluation':
                s0=jread(original/'sealed_audit.json');s1=jread(dest/'sealed_audit.json')
                for name in ['estimate','lower','upper','k','queried_columns','q']:assert s0[name]==s1[name]
            replays.append(dict(domain=domain,phase=phase,trial=row['trial_id'],exact=True))
    # Demonstrate that a modified sealed decision is rejected; no original file is touched.
    example=ROOT/'experiments/results/triage_audit_brae_v2/evaluation_000';corrupt=a.out/'corruption_copy.json';x=jread(example/'sealed_audit.json');x['estimate']+=1;corrupt.write_text(json.dumps(x));caught=False
    try:sealed_check(corrupt,jread(example/'result.json')['sealed_sha256'])
    except AssertionError:caught=True
    assert caught and checked==238
    pd.DataFrame(records).to_csv(a.out/'independent_validation_coverage.csv',index=False);result=dict(status='pass',fresh_cases=checked,horizon_outcomes_checked=rawrows,event_rows_checked=eventrows,all_rng_plans_checked=plan_checks,query_generator_regenerated=True,old_profile_fit_and_scales_reconstructed=True,selected_exact_replays=replays,sealed_corruption_detected=True,no_missing_outcome_in_operational_allocation=True,forecast_outputs_not_misrepresented_as_measurements=True,hard_cases_retained_with_raw_prior_errors=True,scope='Implementation audit; overall future-query tolerance promise is not uniform per-case, forecast-mode-only or subgroup coverage');(a.out/'summary.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
