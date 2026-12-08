"""Check exact fork-state equivalence using extra common training state.
No future counterfactual outcome is read; no approximation tolerance.
"""
import hashlib,json,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import torch
from experiments.pilot import causal
from experiments.pilot.har_utility import HARSimulation
from experiments.pilot.fltrust_transfer import TransferSimulation

def main():
    out=ROOT/'analysis/fork_coalescence_v1';out.mkdir(exist_ok=False);(out/'source.py').write_text(Path(__file__).read_text());torch.set_num_threads(4);rows=[];start=time.perf_counter()
    for domain,batch,cls in [('brae','har_utility_external_v1',HARSimulation),('fltrust','fltrust_transfer_external_v1',TransferSimulation)]:
        folder=ROOT/'experiments/results'/batch;cfg=json.loads((folder/'config.json').read_text())
        for seed in cfg['seeds']:
            for cohort,subjects in enumerate(cfg['cohorts']):
                path=folder/f'seed{seed}_cohort{cohort}'/'fork_state.pt';state=causal.State(**torch.load(path,map_location='cpu',weights_only=False));sim=cls(cfg['common'],seed,subjects) if domain=='brae' else cls(cfg['common'],seed,subjects,cfg['root_indices']);ready=sim.prepare(state);hashes=[]
                for omit in range(6):
                    keep=[i for i in range(6) if i!=omit]
                    fork,_=sim.apply(state,ready,keep) if domain=='brae' else sim.apply(state,ready,'all',keep);hashes.append(causal.parameter_digest(fork.params))
                rows.append(dict(domain=domain,seed=seed,cohort=cohort,distinct_parameter_states=len(set(hashes)),hashes=hashes,fork_snapshot_sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
        print(domain,'complete',flush=True)
    result=dict(status='complete',cases=len(rows),cases_at_most3_unique_states=sum(r['distinct_parameter_states']<=3 for r in rows),cases_with_any_duplicate=sum(r['distinct_parameter_states']<6 for r in rows),wall_seconds=time.perf_counter()-start,scope='Exact fork-state equality only; old uniform/no-age-weighting controls justify future equality for matching states within the same policy. No future outcome used. Failure does not rule out other dynamical certificates.',rows=rows);(out/'summary.json').write_text(json.dumps(result,indent=2));print(json.dumps({k:v for k,v in result.items() if k!='rows'},indent=2))
if __name__=='__main__':main()
