"""One-round donor/trigger sensitivity and randomized omission diagnostics; no defense."""
import copy
import hashlib
import importlib.metadata
import itertools
import json
from pathlib import Path
import platform
import shutil
import sys
import time
import traceback

ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
import torch
from experiments.pilot.causal import Simulation,parameter_digest


def assignments(keep,target,honest,majority,seed,round_number):
    keep=list(keep)
    if target in keep or target not in honest:raise ValueError('Target must be a rejected honest client')
    donors=sorted(set(keep)&set(honest)&set(majority))
    if not donors:raise ValueError('No honest majority donor')
    rng=np.random.default_rng(np.random.SeedSequence([seed,round_number,771]))
    random_donor=int(rng.choice(donors))
    augmented=keep+[target]
    omitted=int(rng.choice(sorted(set(augmented)&set(honest))))
    return dict(reject=(keep,None),include=(augmented,None),
        swap_lowest=([i for i in augmented if i!=donors[0]],donors[0]),
        swap_highest=([i for i in augmented if i!=donors[-1]],donors[-1]),
        swap_random=([i for i in augmented if i!=random_donor],random_donor),
        random_exclude=([i for i in augmented if i!=omitted],omitted),sham=(keep.copy(),None))


def run_case(sim,out,min_round):
    out.mkdir(parents=True,exist_ok=False)
    provenance=sim.provenance();(out/'provenance.json').write_text(json.dumps(provenance,indent=2))
    np.savez_compressed(out/'schedule.npz',available=sim.available,trust=sim.trust,anomaly=sim.anomaly)
    state=sim.initial.clone();warm=[];trigger=None
    for _ in range(sim.cfg['trigger_last_round']):
        prepared=sim.prepare(state)
        eligible=sorted(i for i in prepared['candidates'] if i<sim.minority_clients and i not in sim.byz and i not in prepared['keep'])
        donors=[i for i in prepared['keep'] if i>=sim.minority_clients and i not in sim.byz]
        if state.round+1>=min_round and eligible and donors:
            trigger=eligible[0];break
        state,rows=sim.apply(state,prepared);warm.extend(rows)
    pd.DataFrame(warm).to_csv(out/'warmup_events.csv',index=False)
    if trigger is None:
        result=dict(status='no_trigger',evaluated_rounds=state.round,final=sim.evaluate(state))
        (out/'summary.json').write_text(json.dumps(result,indent=2));return result
    torch.save(dict(params=state.params,staleness=state.staleness,round=state.round,theta=state.theta,mu=state.mu),out/'fork_state.pt')
    rules=assignments(prepared['keep'],trigger,set(range(sim.n))-sim.byz,range(sim.minority_clients,sim.n),sim.seed,state.round+1)
    (out/'interventions.json').write_text(json.dumps(dict(target=trigger,trigger_round=state.round+1,natural_kept=prepared['keep'],arms={a:dict(kept=k,omitted=o) for a,(k,o) in rules.items()}),indent=2))
    outcomes=[];events=[];final_hashes={};fork_hash=parameter_digest(state.params)
    for arm,(keep,omitted) in rules.items():
        branch,rows=sim.apply(state,prepared,keep)
        for row in rows:row.update(arm=arm,horizon=0)
        events.extend(rows)
        for h in range(1,sim.cfg['horizon']+1):
            future=sim.prepare(branch);branch,rows=sim.apply(branch,future)
            for row in rows:row.update(arm=arm,horizon=h)
            events.extend(rows);t=rows[trigger]
            outcomes.append(dict(arm=arm,horizon=h,round=branch.round,target=trigger,omitted=omitted,
                shadow_rejected=int(t['shadow_rejected']),actual_rejected=t['actual_rejected'],
                normalized_distance=t['shadow_distance']/max(t['shadow_cutoff'],1e-12)-1,
                cosine_margin=t['shadow_cosine']-sim.cfg['brae_cosine_min'],distance=t['shadow_distance'],cutoff=t['shadow_cutoff'],
                target_staleness=t['staleness_after'],**sim.evaluate(branch)))
        final_hashes[arm]=parameter_digest(branch.params)
    assert fork_hash==parameter_digest(state.params)
    assert final_hashes['reject']==final_hashes['sham']
    frame=pd.DataFrame(outcomes)
    pd.testing.assert_frame_equal(frame[frame.arm=='reject'].drop(columns='arm').reset_index(drop=True),frame[frame.arm=='sham'].drop(columns='arm').reset_index(drop=True))
    frame.to_csv(out/'outcomes.csv',index=False);pd.DataFrame(events).to_csv(out/'branch_events.csv',index=False)
    (out/'final_parameter_hashes.json').write_text(json.dumps(final_hashes,indent=2))
    result=dict(status='triggered',target=trigger,trigger_round=state.round+1,primary_horizon=sim.cfg['horizon'],sham_exact=True)
    at=frame[frame.horizon==sim.cfg['horizon']].set_index('arm')
    for arm in rules:
        if arm in ['reject','sham']:continue
        result['delta_'+arm]=int(at.loc['reject','shadow_rejected']-at.loc[arm,'shadow_rejected'])
    (out/'summary.json').write_text(json.dumps(result,indent=2));return result


def main():
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--config',type=Path,required=True);p.add_argument('--out',type=Path,required=True);args=p.parse_args()
    cfg=json.loads(args.config.read_text());args.out.mkdir(parents=True,exist_ok=False);snap=args.out/'source_snapshot';snap.mkdir()
    sources={str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in (ROOT/'experiments/pilot').glob('*.py')}
    for f in sources:shutil.copy2(ROOT/f,snap/Path(f).name)
    import subprocess
    manifest=dict(status='running',command=[sys.executable,*sys.argv],config=cfg,config_sha256=hashlib.sha256(args.config.read_bytes()).hexdigest(),source_hashes=sources,python=sys.version,platform=platform.platform(),device='cpu',baseline_sha='98a86d7a392b0fe6a68f9818c2ae0a37c4a3b563',research_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),packages={k:importlib.metadata.version(k) for k in ['torch','numpy','pandas','scikit-learn','scipy']})
    (args.out/'manifest.json').write_text(json.dumps(manifest,indent=2));start=time.perf_counter();summaries=[]
    try:
        for seed,weight,min_round in itertools.product(cfg['seeds'],cfg['weight_modes'],cfg['trigger_min_rounds']):
            c=dict(cfg)
            if cfg.get('dataset','digits')=='digits':c['minority_label_fraction']=cfg.get('minority_label_fractions',[1.])[0]
            if cfg.get('dataset','digits')=='fsdd':
                from experiments.pilot.natural import FSDDSimulation
                sim=FSDDSimulation(c,seed,weight)
            else:sim=Simulation(c,seed,2,weight,0.)
            name=f'seed{seed}_{weight}_minround{min_round}'
            result=run_case(sim,args.out/name,min_round);result.update(scenario=name,seed=seed,weight_mode=weight,min_round=min_round,dataset=cfg.get('dataset','digits'))
            summaries.append(result);pd.DataFrame(summaries).to_csv(args.out/'scenario_summary.csv',index=False)
            print(json.dumps(result),flush=True)
        manifest.update(status='complete',exit_code=0)
    except BaseException:
        manifest.update(status='failed',exit_code=1);(args.out/'failure.txt').write_text(traceback.format_exc());raise
    finally:
        manifest['wall_seconds']=time.perf_counter()-start;(args.out/'manifest.json').write_text(json.dumps(manifest,indent=2))

if __name__=='__main__':main()
