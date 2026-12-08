"""Controlled local-model operator adaptations; not reproduction of Yin et al.'s GD theory."""
import argparse
import hashlib
import importlib.metadata
import itertools
import json
from pathlib import Path
import platform
import shutil
import sys
import time

ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
import pandas as pd
import torch
from experiments.pilot.causal import Simulation,parameter_digest
from asfl_iot.models import average_params


def aggregate(params,rule,trim_fraction=.2):
    if not params:raise ValueError('Empty cohort')
    if rule=='mean':return average_params(params)
    result={}
    for key in params[0]:
        values=torch.stack([p[key] for p in params]).sort(dim=0).values
        n=len(params)
        if rule=='median':
            result[key]=(values[(n-1)//2]+values[n//2])/2
        elif rule=='trimmed_mean':
            cut=int(n*trim_fraction)
            if not 0<=trim_fraction<.5 or 2*cut>=n:raise ValueError('Invalid trimming')
            result[key]=values[cut:n-cut].mean(dim=0)
        else:raise ValueError(rule)
    return result


def main():
    p=argparse.ArgumentParser();p.add_argument('--config',type=Path,required=True);p.add_argument('--out',type=Path,required=True);args=p.parse_args()
    cfg=json.loads(args.config.read_text());args.out.mkdir(parents=True,exist_ok=False)
    snapshot=args.out/'source_snapshot';snapshot.mkdir()
    sources={str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in (ROOT/'experiments/pilot').glob('*.py')}
    for f in sources:shutil.copy2(ROOT/f,snapshot/Path(f).name)
    manifest=dict(status='running',command=[sys.executable,*sys.argv],config=cfg,config_sha256=hashlib.sha256(args.config.read_bytes()).hexdigest(),source_hashes=sources,python=sys.version,platform=platform.platform(),device='cpu',baseline_sha='98a86d7a392b0fe6a68f9818c2ae0a37c4a3b563',packages={k:importlib.metadata.version(k) for k in ['torch','numpy','pandas','scikit-learn','scipy']})
    (args.out/'manifest.json').write_text(json.dumps(manifest,indent=2));start=time.perf_counter();summaries=[]
    try:
        for seed,byz in itertools.product(cfg['seeds'],cfg['byzantine_fractions']):
            sim=Simulation(cfg,seed,2,'uniform',byz)
            group=args.out/f'seed{seed}_byz{byz:g}';group.mkdir()
            (group/'provenance.json').write_text(json.dumps(sim.provenance(),indent=2))
            import numpy as np
            np.savez_compressed(group/'schedule.npz',available=sim.available,trust=sim.trust,anomaly=sim.anomaly)
            for rule in cfg['operators']:
                state=sim.initial.clone();history=[];events=[]
                for r in range(cfg['rounds']):
                    prepared=sim.prepare(state)
                    if rule=='brae':state,rows=sim.apply(state,prepared)
                    else:
                        # Equal local budgets, same full-model attack; no admission or packet losses.
                        state,rows=sim.apply(state,prepared,prepared['candidates'])
                        state.params=aggregate([prepared['params'][i] for i in prepared['candidates']],rule,cfg['trim_fraction'])
                        for row in rows:row['aggregation_weight']=None # nonlinear operators have no scalar client weight
                        if rule=='mean':
                            for row in rows:row['aggregation_weight']=1/sim.n
                    history.append(dict(round=r+1,**sim.evaluate(state)))
                    for row in rows:row['operator']=rule
                    events.extend(rows)
                pd.DataFrame(history).to_csv(group/f'{rule}_history.csv',index=False)
                pd.DataFrame(events).to_csv(group/f'{rule}_events.csv',index=False)
                torch.save(state.params,group/f'{rule}_final.pt')
                result=dict(seed=seed,byz_frac=byz,operator=rule,parameter_sha256=parameter_digest(state.params),**history[-1]);summaries.append(result)
                pd.DataFrame(summaries).to_csv(args.out/'summary.csv',index=False)
                print(json.dumps(result),flush=True)
        manifest.update(status='complete',exit_code=0)
    except BaseException:
        manifest.update(status='failed',exit_code=1);raise
    finally:
        manifest['wall_seconds']=time.perf_counter()-start;(args.out/'manifest.json').write_text(json.dumps(manifest,indent=2))

if __name__=='__main__':main()
