"""Balanced all-client omission and exhaustive donor diagnostics; no defense."""
import argparse,hashlib,importlib.metadata,itertools,json,platform,shutil,sys,time,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
import torch
from asfl_iot.models import SmallMLP,set_params
from experiments.pilot.causal import State,parameter_digest
from experiments.pilot.natural import FSDDSimulation


def omission_sensitivity(matrix):
    """Rows are evaluated clients, columns are omitted clients."""
    x=np.asarray(matrix,dtype=float);n=x.shape[0]
    assert x.shape==(n,n) and n>1
    own=np.diag(x);return own-(x.sum(axis=1)-own)/(n-1)


def control_mixture(reject,donor_values):
    donor_values=np.asarray(donor_values,dtype=float);k=len(donor_values);assert k>=1
    return (reject+donor_values.sum())/(k+1)


def client_test_ids(sim):
    if hasattr(sim,'test_client_ids'):return sim.test_client_ids
    cache=np.load(ROOT/sim.cfg['feature_cache']);speakers=cache['speakers'][sim.test_indices]
    return np.array([sim.client_speakers.index(s) for s in speakers])


def evaluate_clients(sim,state):
    with sim.rng_scope(state.round+1000,999):
        model=SmallMLP(sim.input_dim,sim.num_classes,hidden=sim.cfg['hidden']);set_params(model,state.params)
        with torch.no_grad():
            logits=model(torch.from_numpy(sim.Xtest));pred=logits.argmax(dim=1).numpy()
            losses=torch.nn.functional.cross_entropy(logits,torch.from_numpy(sim.ytest),reduction='none').numpy()
    ids=client_test_ids(sim)
    return {i:dict(client_accuracy=float((pred[ids==i]==sim.ytest[ids==i]).mean()),client_loss=float(losses[ids==i].mean()),test_examples=int((ids==i).sum())) for i in range(sim.n)}


def run_branch(sim,state,prepared,keep,arm):
    branch,trace=sim.apply(state,prepared,keep)
    for r in trace:r.update(arm=arm,horizon=0)
    outcomes=[]
    for h in range(1,sim.cfg['horizon']+1):
        branch,rows=sim.apply(branch,sim.prepare(branch));metrics=evaluate_clients(sim,branch)
        for r in rows:
            r.update(arm=arm,horizon=h)
            outcomes.append(dict(arm=arm,horizon=h,client_id=r['client_id'],rejected=int(r['shadow_rejected']),distance=r['shadow_distance'],cutoff=r['shadow_cutoff'],cosine=r['shadow_cosine'],**metrics[r['client_id']]))
        trace.extend(rows)
    return outcomes,trace,parameter_digest(branch.params)


def simulation(cfg,seed):
    if cfg['dataset']=='fsdd':return FSDDSimulation(cfg,seed,'uniform')
    if cfg['dataset']=='wisdm':
        from experiments.pilot.wisdm import WISDMSimulation
        return WISDMSimulation(cfg,seed)
    raise ValueError(cfg['dataset'])


def balanced_case(cfg,seed,out):
    out.mkdir(exist_ok=False);sim=simulation(cfg,seed);state=sim.initial.clone();warm=[]
    (out/'provenance.json').write_text(json.dumps(sim.provenance(),indent=2))
    for _ in range(cfg['fork_round']-1):state,rows=sim.apply(state,sim.prepare(state));warm.extend(rows)
    pd.DataFrame(warm).to_csv(out/'warmup_events.csv',index=False);prepared=sim.prepare(state)
    assert prepared['candidates']==list(range(sim.n)) and not sim.byz and sim.weight_mode=='uniform'
    torch.save(vars(state),out/'fork_state.pt');outcomes=[];events=[];hashes={}
    original=parameter_digest(state.params);assignments={}
    for omitted in range(sim.n):
        keep=[j for j in range(sim.n) if j!=omitted];arm=f'omit{omitted}';assignments[arm]=keep
        o,t,h=run_branch(sim,state,prepared,keep,arm);outcomes.extend(o);events.extend(t);hashes[arm]=h
    assert parameter_digest(state.params)==original
    pd.DataFrame(outcomes).to_csv(out/'outcomes.csv',index=False);pd.DataFrame(events).to_csv(out/'events.csv',index=False)
    (out/'assignments.json').write_text(json.dumps(assignments,indent=2));(out/'final_hashes.json').write_text(json.dumps(hashes,indent=2))
    f=pd.DataFrame(outcomes);at=f[f.horizon==cfg['horizon']].pivot(index='client_id',columns='arm',values='rejected').loc[list(range(sim.n)),[f'omit{i}' for i in range(sim.n)]].values
    ts=omission_sensitivity(at);z=float(ts[0]-ts[1:].mean())
    result=dict(seed=seed,status='complete',focal=0,fork_round=cfg['fork_round'],horizon=cfg['horizon'],T=ts.tolist(),Z=z,all_clients_evaluated=True,n=sim.n)
    (out/'summary.json').write_text(json.dumps(result,indent=2));return result


def donor_cases(protocol,out):
    source=ROOT/'experiments/results'/protocol['source_batch'];manifest=json.loads((source/'manifest.json').read_text());cfg=manifest['config']
    summary=pd.read_csv(source/'scenario_summary.csv');rows=[]
    for r in summary.itertuples():
        if r.status=='no_trigger':rows.append(dict(seed=r.seed,status='no_trigger',source_scenario=r.scenario));continue
        src=source/r.scenario;dest=out/r.scenario;dest.mkdir();sim=FSDDSimulation(cfg,r.seed,'uniform')
        assert sim.provenance()==json.loads((src/'provenance.json').read_text())
        state=State(**torch.load(src/'fork_state.pt',weights_only=False));prepared=sim.prepare(state)
        rule=json.loads((src/'interventions.json').read_text());keep=rule['natural_kept'];target=rule['target'];assert prepared['keep']==keep and target==0 and target not in keep
        shutil.copy2(src/'fork_state.pt',dest/'fork_state.pt');shutil.copy2(src/'provenance.json',dest/'provenance.json');shutil.copy2(src/'interventions.json',dest/'source_interventions.json')
        outcomes=[];events=[];hashes={};assign={}
        for donor in keep:
            arm=f'donor{donor}';k=[i for i in keep if i!=donor]+[target];assign[arm]=k
            o,t,h=run_branch(sim,state,prepared,k,arm);outcomes.extend(o);events.extend(t);hashes[arm]=h
        # Reconstruct already archived donor arms exactly by final parameter hashes.
        oldhash=json.loads((src/'final_parameter_hashes.json').read_text())
        for oldarm in ['swap_lowest','swap_highest','swap_random']:
            donor=rule['arms'][oldarm]['omitted'];assert hashes[f'donor{donor}']==oldhash[oldarm]
        pd.DataFrame(outcomes).to_csv(dest/'outcomes.csv',index=False);pd.DataFrame(events).to_csv(dest/'events.csv',index=False)
        (dest/'assignments.json').write_text(json.dumps(assign,indent=2));(dest/'final_hashes.json').write_text(json.dumps(hashes,indent=2))
        f=pd.DataFrame(outcomes);endpoint=f[(f.client_id==target)&(f.horizon==cfg['horizon'])];old=pd.read_csv(src/'outcomes.csv');reject=int(old[(old.arm=='reject')&(old.horizon==cfg['horizon'])].iloc[0].shadow_rejected)
        vals=endpoint.rejected.values;swap=float(reject-vals.mean());omission=float(reject-control_mixture(reject,vals));assert np.isclose(omission,len(keep)/(len(keep)+1)*swap)
        result=dict(seed=r.seed,status='complete',source_scenario=r.scenario,donors=len(keep),reject=reject,donor_averaged_contrast=swap,exact_random_omission_contrast=omission,min_contrast=float((reject-vals).min()),max_contrast=float((reject-vals).max()),source_arm_hashes_exact=True)
        rows.append(result);pd.DataFrame(rows).to_csv(out/'summary.csv',index=False);print(json.dumps(result),flush=True)
    return rows


def main():
    p=argparse.ArgumentParser();p.add_argument('--config',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--mode',choices=['balanced','donors'],required=True);a=p.parse_args()
    cfg=json.loads(a.config.read_text());a.out.mkdir(exist_ok=False);torch.set_num_threads(4)
    shutil.copy2(__file__,a.out/'source.py');shutil.copy2(a.config,a.out/'config.json')
    sources={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [Path(__file__),ROOT/'experiments/pilot/causal.py',ROOT/'experiments/pilot/natural.py',ROOT/'asfl_iot/brae.py',ROOT/'asfl_iot/models.py']}
    manifest=dict(status='running',command=[sys.executable,*sys.argv],config=cfg,config_sha256=hashlib.sha256(a.config.read_bytes()).hexdigest(),source_hashes=sources,python=sys.version,platform=platform.platform(),packages={k:importlib.metadata.version(k) for k in ['torch','numpy','pandas','scipy','scikit-learn']},accepted_baseline_sha='98a86d7a392b0fe6a68f9818c2ae0a37c4a3b563',device='cpu');(a.out/'manifest.json').write_text(json.dumps(manifest,indent=2));start=time.perf_counter()
    try:
        if a.mode=='donors':rows=donor_cases(cfg,a.out)
        else:
            rows=[]
            for seed in cfg['seeds']:
                r=balanced_case(cfg,seed,a.out/f'seed{seed}');rows.append(r);pd.DataFrame(rows).to_csv(a.out/'summary.csv',index=False);print(json.dumps(r),flush=True)
        manifest.update(status='complete',exit_code=0,cases=len(rows))
    except BaseException:
        manifest.update(status='failed',exit_code=1);(a.out/'failure.txt').write_text(traceback.format_exc());raise
    finally:
        manifest['wall_seconds']=time.perf_counter()-start;(a.out/'manifest.json').write_text(json.dumps(manifest,indent=2))

if __name__=='__main__':main()
