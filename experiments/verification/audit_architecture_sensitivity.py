"""Validate every new trace, coupling hashes and first-seed replay for each variant."""
import argparse,hashlib,json,sys,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
import torch
from experiments.pilot import architecture_sensitivity as a
from experiments.pilot.omission import omission_sensitivity
from experiments.verification.audit_digit_cases import read,validate_events

def load(p):return json.loads(p.read_text())
def main():
    p=argparse.ArgumentParser();p.add_argument('--batch',type=Path,required=True);p.add_argument('--out',type=Path,required=True);args=p.parse_args()
    out=args.out;out.mkdir(exist_ok=False);torch.set_num_threads(4);checks=[]
    try:
        m=load(args.batch/'manifest.json');protocol=m['config'];assert m['status']=='complete' and m['exit_code']==0 and m['cases']==144
        assert hashlib.sha256((args.batch/'config.json').read_bytes()).hexdigest()==m['config_sha256']
        for name,h in m['source_hashes'].items():
            assert hashlib.sha256((args.batch/'source_snapshot'/name).read_bytes()).hexdigest()==h
            assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==h
        summaries=read(args.batch/'summary.csv');assert len(summaries)==144 and not summaries.duplicated(['variant','seed']).any()
        same_budget={};same_init={};total=0;warm_total=0;replays=[]
        for variant in protocol['variants']:
            a.install(variant);cfg=dict(protocol['common'],dataset=variant['dataset'],hidden=variant['hidden'],samples_per_client=variant['budget'],feature_cache=protocol['caches'][variant['dataset']])
            for seed in protocol['seeds']:
                d=args.batch/f"{variant['name']}_seed{seed}";a.ACTIVE.pop('sim',None);sim=a.simulation(cfg,seed);prov=load(d/'provenance.json')
                assert json.loads(json.dumps(sim.provenance()))==prov
                assert not set(prov['train_indices'])&set(prov['test_indices'])
                assert len(set(np.concatenate(sim.parts)))==6*variant['budget']
                plan=load(d/'minibatch_plan_hashes.json')
                expected={f'{r}:{cid}':a.causal.digest_arrays(*a.index_plan(seed,r,cid,variant['budget'],cfg['local_epochs'])) for r in range(1,41) for cid in range(6)}
                assert plan==expected
                if variant['budget']==60:
                    key=(variant['dataset'],seed);value=(prov['data_sha256'],prov['partition_sha256'],plan)
                    if key in same_budget:assert same_budget[key]==value
                    same_budget[key]=value
                if variant['dataset']=='fsdd' and variant['model']=='mlp' and variant['hidden']==96:
                    if seed in same_init:assert same_init[seed]==prov['initial_parameter_sha256']
                    same_init[seed]=prov['initial_parameter_sha256']
                original=prov['architecture_study']['original_selection_parts']
                for ids,parent in zip(sim.parts,original):assert set(ids)<=set(parent)
                if variant['dataset']=='fsdd':
                    for ids in sim.parts:assert np.array_equal(np.bincount(sim.y[ids],minlength=10),np.full(10,variant['budget']//10))
                else:assert not set(prov['train_wave_hashes'])&set(prov['test_wave_hashes']) and prov['validation_used'] is False
                fork=torch.load(d/'fork_state.pt',weights_only=False);events=read(d/'events.csv');arms=[f'omit{i}' for i in range(6)]
                validate_events(events,dict(cfg,arms=arms),fork,'uniform',{},interventions=False)
                warm=read(d/'warmup_events.csv');validate_events(warm.assign(arm='reject',horizon=warm['round']-1),dict(cfg,arms=['reject'],horizon=8),{'staleness':np.zeros(6)},'uniform',{},interventions=False)
                assert np.array_equal(warm[warm['round']==9].sort_values('client_id').staleness_after,fork['staleness'])
                assignments=load(d/'assignments.json')
                for omitted in range(6):
                    ids=events[(events.arm==f'omit{omitted}')&(events.horizon==0)].sort_values('client_id')
                    assert assignments[f'omit{omitted}']==[i for i in range(6) if i!=omitted]
                    assert ids.retained.tolist()==[i!=omitted for i in range(6)]
                f=read(d/'outcomes.csv');assert len(f)==1080 and not f.duplicated(['arm','horizon','client_id']).any()
                linked=f.merge(events,on=['arm','horizon','client_id'],validate='one_to_one',suffixes=('_out','_event'))
                assert len(linked)==1080 and np.array_equal(linked.rejected,linked.shadow_rejected.astype(int))
                for x,y in [('distance','shadow_distance'),('cosine','shadow_cosine'),('cutoff','shadow_cutoff')]:assert np.array_equal(linked[x],linked[y])
                assert f.client_accuracy.between(0,1).all() and np.isfinite(f.client_loss).all()
                endpoint=f[f.horizon==30].pivot(index='client_id',columns='arm',values='rejected').loc[list(range(6)),arms].to_numpy()
                t=omission_sensitivity(endpoint);z=float(t[0]-t[1:].mean());s=load(d/'summary.json');assert s['Z']==z and s['T']==t.tolist()
                r=summaries[(summaries.variant==variant['name'])&(summaries.seed==seed)].iloc[0];assert np.isclose(r.Z,z,rtol=0,atol=1e-15)
                if seed==protocol['seeds'][0]:
                    dest=out/(variant['name']+'_first_seed_replay');a.ACTIVE.pop('sim',None);assert a.omission.balanced_case(cfg,seed,dest)==s
                    for name in ['warmup_events.csv','events.csv','outcomes.csv']:pd.testing.assert_frame_equal(read(d/name),read(dest/name),check_exact=True)
                    assert load(d/'final_hashes.json')==load(dest/'final_hashes.json')
                    replays.append(variant['name'])
                total+=len(events);warm_total+=len(warm);checks.append(dict(variant=variant['name'],seed=seed,status='pass',provenance=True,batch_plan=True,geometry_age_weight=True,assignment=True,endpoint=True))
        assert len(checks)==144 and len(replays)==9
        pd.DataFrame(checks).to_csv(out/'case_checks.csv',index=False)
        result=dict(status='pass',cases=len(checks),event_rows=total,warmup_event_rows=warm_total,first_seed_exact_replays=replays,same_budget_records_and_actual_minibatch_plans_match=True,fsdd_same_shape_initializations_match=True,source_hashes_exact=True)
        (out/'summary.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
    except BaseException:
        pd.DataFrame(checks).to_csv(out/'case_checks_partial.csv',index=False);(out/'failure.txt').write_text(traceback.format_exc());raise
if __name__=='__main__':main()
