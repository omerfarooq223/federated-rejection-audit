"""Filter-input recombinations, not natural indirect effects or a defense."""
import hashlib,itertools,json,sys,time,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
import torch
from asfl_iot.brae import brae_filter
from experiments.pilot.causal import State,parameter_digest
from experiments.pilot.natural import FSDDSimulation


def at_endpoint(sim,fork,prepared,keep):
    state,_=sim.apply(fork,prepared,keep)
    for _ in range(1,sim.cfg['horizon']):state,_=sim.apply(state,sim.prepare(state))
    messages=sim.prepare(state);final,_=sim.apply(state,messages)
    return state,messages,parameter_digest(final.params)


def main():
    source=ROOT/'experiments/results/fsdd_availability_confirmation_v1';out=ROOT/'experiments/results/fsdd_filter_input_factorial_v1';out.mkdir(exist_ok=False);torch.set_num_threads(1)
    cfg=json.loads((source/'manifest.json').read_text())['config'];summary=pd.read_csv(source/'scenario_summary.csv');rows=[];start=time.perf_counter()
    protocol=dict(status='Frozen before factorial recombination outputs; reanalysis of all154 eligible old cases',endpoint='Original horizon30 fixed full-cohort BRAE decision',interventions='Cross target upload, all peer uploads and server reference between natural reject and original random-swap branch;2x2x2 combinations',interpretation='Controlled software-input sensitivity. Hybrid cohorts need not arise in a jointly trained trajectory; no claim of natural indirect effects or independent confirmation',source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),source_batch_sha256=hashlib.sha256((source/'manifest.json').read_bytes()).hexdigest(),seeds='Every triggered source case, no selection by effect sign',command=[sys.executable,*sys.argv])
    (out/'protocol.json').write_text(json.dumps(protocol,indent=2));shutil_copy=Path(__file__).read_bytes();(out/'source.py').write_bytes(shutil_copy)
    try:
        for r in summary[summary.status=='triggered'].itertuples():
            folder=source/r.scenario;sim=FSDDSimulation(cfg,r.seed,'uniform');fork=State(**torch.load(folder/'fork_state.pt',weights_only=False));prepared=sim.prepare(fork);rules=json.loads((folder/'interventions.json').read_text())['arms']
            a,pa,ha=at_endpoint(sim,fork,prepared,rules['reject']['kept']);b,pb,hb=at_endpoint(sim,fork,prepared,rules['swap_random']['kept']);hashes=json.loads((folder/'final_parameter_hashes.json').read_text());assert ha==hashes['reject'] and hb==hashes['swap_random']
            branches=[pa,pb];states=[a,b];old=pd.read_csv(folder/'outcomes.csv');old=old[old.horizon==30].set_index('arm')
            for target,peers,reference in itertools.product([0,1],repeat=3):
                messages=[branches[target]['params'][0]]+[branches[peers]['params'][i] for i in range(1,6)]
                kept,info=brae_filter(states[reference].params,messages,3.,-.3);d=info['distances'];med=float(np.median(d));mad=float(np.median(np.abs(d-med)))+1e-12;cut=med+3*mad;rejected=int(0 not in kept)
                if target==peers==reference:assert rejected==int(old.loc['reject' if target==0 else 'swap_random','shadow_rejected'])
                rows.append(dict(seed=r.seed,target_from_swap=target,peers_from_swap=peers,reference_from_swap=reference,rejected=rejected,distance=float(d[0]),cutoff=cut,cosine=float(info['cosines'][0]),kept=json.dumps(kept)))
            pd.DataFrame(rows).to_csv(out/'factorial_scores.csv',index=False);print(json.dumps(dict(seed=r.seed,endpoint_branch_hashes_exact=True,combinations=8)),flush=True)
        status=dict(status='complete',cases=int((summary.status=='triggered').sum()),combinations=len(rows),wall_seconds=time.perf_counter()-start,exit_code=0)
    except BaseException:
        (out/'failure.txt').write_text(traceback.format_exc());status=dict(status='failed',exit_code=1);raise
    finally:
        (out/'manifest.json').write_text(json.dumps(status,indent=2))

if __name__=='__main__':main()
