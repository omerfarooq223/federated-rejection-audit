"""P05/P06 artifact audit and diagnostic replay; does not add scientific replications."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback
import zipfile

ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
import torch
from experiments.verification.audit_digit_cases import validate_events,truth,read
from experiments.pilot.causal import Simulation,State,parameter_digest
from experiments.pilot.natural import FSDDSimulation,build_cache
from experiments.pilot.sensitivity import assignments,run_case


def norm_difference(a,b):return float(sum(torch.sum((a[k].double()-b[k].double())**2) for k in a).sqrt())


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--out',type=Path,required=True);args=parser.parse_args();out=args.out;out.mkdir(parents=True,exist_ok=False)
    checks=[];effects=[];replays=[];branch_rows=warm_rows=0;no_trigger=0
    try:
        source=ROOT/'data/fsdd/source.zip';cache=ROOT/'data/fsdd/features_v1.npz';metadata=json.loads(cache.with_suffix('.json').read_text())
        assert hashlib.sha256(source.read_bytes()).hexdigest()==metadata['source_zip_sha256']
        assert hashlib.sha256(cache.read_bytes()).hexdigest()==metadata['feature_sha256']
        assert hashlib.sha256((ROOT/'experiments/pilot/natural.py').read_bytes()).hexdigest()==metadata['extractor_sha256']
        with zipfile.ZipFile(source) as z:
            assert z.testzip() is None and z.comment.decode()==metadata['source_commit']
            assert all(hashlib.sha256(z.read(f)).hexdigest()==sha for f,sha in zip(metadata['files'],metadata['wave_sha256']))
        train_hashes={sha for f,sha in zip(metadata['files'],metadata['wave_sha256']) if int(Path(f).stem.split('_')[2])>=5}
        test_hashes={sha for f,sha in zip(metadata['files'],metadata['wave_sha256']) if int(Path(f).stem.split('_')[2])<5}
        assert not train_hashes&test_hashes and len(set(metadata['wave_sha256']))==3000
        rebuilt=out/'features_rebuilt.npz';build_cache(source,rebuilt)
        with np.load(cache,allow_pickle=False) as old,np.load(rebuilt,allow_pickle=False) as new:
            assert old.files==new.files and all(np.array_equal(old[k],new[k]) for k in old.files)
        for batch in ['sensitivity_cpu_v1','natural_fsdd_v1','natural_fsdd_v2','natural_fsdd_precision_v1']:
            root=ROOT/'experiments/results'/batch;m=json.loads((root/'manifest.json').read_text());cfg=m['config']
            assert m['status']=='complete' and m['exit_code']==0
            assert hashlib.sha256((ROOT/'experiments/configs'/f'{batch}.json').read_bytes()).hexdigest()==m['config_sha256']
            for filename,sha in m['source_hashes'].items():assert hashlib.sha256((root/'source_snapshot'/Path(filename).name).read_bytes()).hexdigest()==sha
            cases=read(root/'scenario_summary.csv')
            assert len(cases)==len(cfg['seeds'])*len(cfg['weight_modes'])*len(cfg['trigger_min_rounds'])
            for _,case in cases.iterrows():
                folder=root/case.scenario;c=dict(cfg,minority_label_fraction=cfg['minority_label_fractions'][0]);seed=int(case.seed)
                sim=FSDDSimulation(c,seed,case.weight_mode) if cfg.get('dataset')=='fsdd' else Simulation(c,seed,2,case.weight_mode,0.)
                provenance=json.loads((folder/'provenance.json').read_text());assert sim.provenance()==provenance
                assert not set(provenance['train_indices'])&set(provenance['test_indices'])
                parts=provenance['parts'];assert len(set(v for p in parts for v in p))==sim.n*100 and all(len(p)==100 for p in parts)
                if cfg.get('dataset')=='fsdd':
                    assert not set(provenance['train_files'])&set(provenance['test_files'])
                    assert len(provenance['train_files'])==2700 and len(provenance['test_files'])==300 and len(set(provenance['client_speakers']))==6
                    assert sim.test_mask.sum()==50
                    for ids,speaker in zip(parts,provenance['client_speakers']):
                        assert np.array_equal(np.bincount(sim.y[ids],minlength=10),np.full(10,10))
                        assert all(Path(provenance['train_files'][i]).stem.split('_')[1]==speaker for i in ids)
                with np.load(folder/'schedule.npz') as z:assert all(np.array_equal(z[k],getattr(sim,k)) for k in ['available','trust','anomaly'])
                summary=json.loads((folder/'summary.json').read_text());warm=read(folder/'warmup_events.csv')
                end=int(warm['round'].max());assert len(warm)==end*sim.n
                wc=dict(cfg,arms=['reject'],horizon=end-1)
                validate_events(warm.assign(arm='reject',horizon=warm['round']-1),wc,{'staleness':np.zeros(sim.n)},case.weight_mode,summary,interventions=False)
                warm_rows+=len(warm)
                eligible=[]
                for r,g in warm.groupby('round'):
                    if r<int(case.min_round):continue
                    minority=truth(g.minority);honest=truth(g.honest);entry=truth(g.entered_brae);reject=truth(g.actual_rejected);kept=truth(g.retained)
                    if (minority&honest&entry&reject).any() and ((~minority)&honest&kept).any():eligible.append(int(r))
                assert not eligible,'Earlier eligible trigger was bypassed'
                is_no_trigger=summary['status']=='no_trigger'
                if is_no_trigger:
                    no_trigger+=1;assert end==cfg['trigger_last_round'] and not (folder/'outcomes.csv').exists()
                else:
                    fork=torch.load(folder/'fork_state.pt',map_location='cpu',weights_only=False)
                    assert end==fork['round'] and fork['round']+1==summary['trigger_round']
                    assert np.array_equal(warm[warm['round']==end].sort_values('client_id').staleness_after,fork['staleness'])
                    assignment=json.loads((folder/'interventions.json').read_text());target=assignment['target']
                    rules=assignments(assignment['natural_kept'],target,set(range(sim.n))-sim.byz,range(sim.minority_clients,sim.n),seed,assignment['trigger_round'])
                    expected={a:dict(kept=k,omitted=o) for a,(k,o) in rules.items()};assert assignment['arms']==expected
                    events=read(folder/'branch_events.csv');validate_events(events,cfg,fork,case.weight_mode,summary,interventions=False)
                    for arm,spec in expected.items():
                        actual=events[(events.arm==arm)&(events.horizon==0)]
                        assert actual.loc[truth(actual.retained),'client_id'].tolist()==spec['kept'] or set(actual.loc[truth(actual.retained),'client_id'])==set(spec['kept'])
                    frame=read(folder/'outcomes.csv');assert len(frame)==7*cfg['horizon'] and not frame.duplicated(['arm','horizon']).any()
                    pd.testing.assert_frame_equal(frame[frame.arm=='reject'].drop(columns='arm').reset_index(drop=True),frame[frame.arm=='sham'].drop(columns='arm').reset_index(drop=True),check_exact=True)
                    hashes=json.loads((folder/'final_parameter_hashes.json').read_text());assert hashes['reject']==hashes['sham']
                    if assignment['arms']['random_exclude']['omitted']==target:assert hashes['reject']==hashes['random_exclude']
                    for _,r in frame.iterrows():
                        t=events[(events.arm==r.arm)&(events.horizon==r.horizon)&(events.client_id==r.target)].iloc[0]
                        assert int(r.shadow_rejected)==int(truth(pd.Series([t.shadow_rejected]))[0])
                        assert r.distance==t.shadow_distance and r.cutoff==t.shadow_cutoff and r.target_staleness==t.staleness_after
                        assert np.isclose(r.normalized_distance,t.shadow_distance/max(t.shadow_cutoff,1e-12)-1,atol=1e-12)
                        assert np.isclose(r.cosine_margin,t.shadow_cosine-cfg['brae_cosine_min'],atol=1e-12)
                    final=frame[frame.horizon==cfg['horizon']].set_index('arm')
                    for arm in rules:
                        if arm not in ['reject','sham']:assert int(final.loc['reject','shadow_rejected']-final.loc[arm,'shadow_rejected'])==summary['delta_'+arm]
                    branch_rows+=len(events)
                    if summary['delta_include']>0:
                        state=State(**fork);p=sim.prepare(state);assert p['keep']==assignment['natural_kept']
                        a,_=sim.apply(state,p,rules['reject'][0]);b,_=sim.apply(state,p,rules['include'][0]);swap,_=sim.apply(state,p,rules['swap_lowest'][0])
                        assert norm_difference(a.params,b.params)>0 and len(rules['swap_lowest'][0])==len(rules['reject'][0])
                        age_invariance=None
                        if case.weight_mode=='uniform':
                            age_only=a.clone();age_only.staleness+=np.arange(sim.n)+17
                            q=sim.prepare(a);z=sim.prepare(age_only)
                            assert all(torch.equal(x[k],y[k]) for x,y in zip(q['params'],z['params']) for k in x)
                            qa,_=sim.apply(a,q);za,_=sim.apply(age_only,z)
                            assert all(torch.equal(qa.params[k],za.params[k]) for k in qa.params);age_invariance=True
                        effects.append(dict(batch=batch,scenario=case.scenario,seed=seed,weight_mode=case.weight_mode,trigger_round=summary['trigger_round'],horizon=cfg['horizon'],immediate_model_l2_include=norm_difference(a.params,b.params),immediate_model_l2_swap=norm_difference(a.params,swap.params),age_only_perturbation_leaves_next_model_identical=age_invariance,path_interpretation='model_path_in_fixed_simulator' if age_invariance else 'model_and_contribution_age_paths_not_separated'))
                replay=(batch=='natural_fsdd_v1' and seed==107 and case.weight_mode=='uniform' and int(case.min_round)==10) or (batch=='natural_fsdd_precision_v1' and seed in [1833088583,366273169] and case.weight_mode=='uniform')
                if replay:
                    destination=out/'replays'/f'{batch}_{case.scenario}';new=run_case(sim,destination,int(case.min_round));assert new==summary
                    files=['warmup_events.csv']+([] if is_no_trigger else ['branch_events.csv','outcomes.csv'])
                    for file in files:pd.testing.assert_frame_equal(read(folder/file),read(destination/file),check_exact=True)
                    replays.append(dict(batch=batch,scenario=case.scenario,status=summary['status'],all_event_outcome_rows_exact=True))
                checks.append(dict(batch=batch,scenario=case.scenario,status=summary['status'],provenance_exact=True,full_trace_checked=True,assignment_and_sham_checked=not is_no_trigger))
            pd.DataFrame(checks).to_csv(out/'case_checks.csv',index=False);print(batch,len(cases),'verified',flush=True)
        assert len(checks)==138 and no_trigger==1 and len(replays)==3 and len(effects)==7
        pd.DataFrame(effects).to_csv(out/'positive_inclusion_forensics.csv',index=False)
        result=dict(status='pass',cases=len(checks),triggered=len(checks)-no_trigger,no_trigger=no_trigger,branch_client_rows=branch_rows,warmup_client_rows=warm_rows,raw_audio_files_verified=3000,unique_audio_hashes=3000,train_test_audio_hash_overlap=0,rebuilt_feature_arrays_bitwise=True,positive_inclusion_cases_inspected=len(effects),uniform_positive_cases_age_invariance_checked=sum(e['age_only_perturbation_leaves_next_model_identical'] is True for e in effects),replays=replays,scope='Exact fixed-data diagnostic verification, not new seeds, new speakers, statistical confirmation or wearable deployment.')
        (out/'summary.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
    except BaseException:
        pd.DataFrame(checks).to_csv(out/'case_checks_partial.csv',index=False);(out/'failure.txt').write_text(traceback.format_exc());raise

if __name__=='__main__':main()
