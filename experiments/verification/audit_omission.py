"""Complete trace audit and selected exact replay for new omission diagnostics."""
import argparse,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
import torch
from experiments.verification.audit_digit_cases import validate_events,read
from experiments.pilot.omission import simulation,balanced_case


def main():
    p=argparse.ArgumentParser();p.add_argument('--batch',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(exist_ok=False)
    torch.set_num_threads(4)
    m=json.loads((a.batch/'manifest.json').read_text());cfg=m['config'];assert m['status']=='complete';checks=[];total=0;replayed=False
    if cfg['dataset']=='wisdm':assert hashlib.sha256((ROOT/'experiments/pilot/wisdm.py').read_bytes()).hexdigest()==cfg['dataset_module_sha256']
    for seed in cfg['seeds']:
        d=a.batch/f'seed{seed}';sim=simulation(cfg,seed);prov=json.loads((d/'provenance.json').read_text());assert json.loads(json.dumps(sim.provenance()))==prov
        assert not set(prov['train_indices'])&set(prov['test_indices']);assert len(set(i for p in sim.parts for i in p))==6*cfg['samples_per_client']
        if cfg['dataset']=='wisdm':
            assert not set(prov['train_wave_hashes'])&set(prov['test_wave_hashes']);assert prov['validation_used'] is False
        events=read(d/'events.csv');fork=torch.load(d/'fork_state.pt',weights_only=False);arms=[f'omit{i}' for i in range(6)]
        validate_events(events,dict(cfg,arms=arms),fork,'uniform',{},interventions=False)
        f=read(d/'outcomes.csv');assert len(f)==6*6*cfg['horizon']
        e=events.set_index(['arm','horizon','client_id'])
        for r in f.itertuples():
            row=e.loc[(r.arm,r.horizon,r.client_id)];assert r.rejected==int(row.shadow_rejected) and r.distance==row.shadow_distance and r.cutoff==row.shadow_cutoff
        total+=len(events);checks.append(dict(seed=seed,status='pass',all_event_geometry_ages_weights_checked=True,outcome_links_exact=True,provenance_exact=True))
        # Fixed first configured seed, not selected by result sign.
        if not replayed:
            original=__import__('experiments.pilot.causal',fromlist=['State']).State(**fork);age_only=original.clone();age_only.staleness+=np.arange(6)+17
            p0=sim.prepare(original);p1=sim.prepare(age_only)
            assert all(torch.equal(x[k],y[k]) for x,y in zip(p0['params'],p1['params']) for k in x)
            keep=[0,1,2,3,4];next0,_=sim.apply(original,p0,keep);next1,_=sim.apply(age_only,p1,keep)
            assert all(torch.equal(next0.params[k],next1.params[k]) for k in next0.params)
            dest=a.out/'first_seed_exact_replay';assert balanced_case(cfg,seed,dest)==json.loads((d/'summary.json').read_text())
            for name in ['warmup_events.csv','events.csv','outcomes.csv']:pd.testing.assert_frame_equal(read(d/name),read(dest/name),check_exact=True)
            assert json.loads((d/'final_hashes.json').read_text())==json.loads((dest/'final_hashes.json').read_text());replayed=True
    pd.DataFrame(checks).to_csv(a.out/'case_checks.csv',index=False);r=dict(status='pass',cases=len(checks),event_rows=total,first_preselected_seed_replay_exact=replayed,first_seed_age_only_model_invariance=True,dataset=cfg['dataset'],config_sha256=m['config_sha256']);(a.out/'summary.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))

if __name__=='__main__':main()
