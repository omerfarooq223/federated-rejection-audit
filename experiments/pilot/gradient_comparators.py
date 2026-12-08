"""Separate synchronous worker-momentum benchmark; no accepted baseline edits.

History2021 Algorithms1-2; Bucketing2022 Algorithms1-2. Model/data and fixed
hyperparameters are benchmark adaptations, not reproductions of published scores.
"""
import argparse,hashlib,itertools,json,sys,time,traceback,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
import torch
from asfl_iot.models import SmallMLP,get_params,set_params
from asfl_iot.brae import brae_filter
from experiments.pilot.natural import FSDDSimulation
from experiments.pilot.causal import parameter_digest


def centered_clip(messages,center,radius):
    delta=messages-center;norm=delta.norm(dim=1,keepdim=True)
    return center+(delta*torch.clamp(radius/norm.clamp_min(1e-12),max=1)).mean(dim=0)


def coordinate_median(messages):return torch.quantile(messages,.5,dim=0)


def bucket_median(messages,permutation,size):
    assert len(messages)%size==0
    return coordinate_median(messages[permutation].reshape(-1,size,messages.shape[1]).mean(dim=1))


def pack(params):return torch.cat([v.reshape(-1) for v in params.values()])


def unpack(vector,template):
    result={};start=0
    for k,v in template.items():result[k]=vector[start:start+v.numel()].reshape(v.shape).clone();start+=v.numel()
    assert start==len(vector)
    return result


def attack(messages,cid,factor):
    result=messages.clone();honest=[i for i in range(len(messages)) if i!=cid];result[cid]=-factor*messages[honest].mean(dim=0);return result


def run(cfg,seed,threat,method,out):
    out.mkdir(parents=True,exist_ok=False);sim=FSDDSimulation(cfg,seed,'uniform')
    provenance=sim.provenance();(out/'provenance.json').write_text(json.dumps(provenance,indent=2))
    model=SmallMLP(64,10,hidden=cfg['hidden']);set_params(model,sim.initial.params)
    template=get_params(model);vector=pack(template);momentum=torch.zeros((6,len(vector)));center=torch.zeros_like(vector)
    batches=np.array([[np.random.default_rng(np.random.SeedSequence([seed,t,cid,419])).choice(sim.parts[cid],cfg['batch_size'],replace=False) for cid in range(6)] for t in range(cfg['steps'])])
    np.save(out/'batches.npy',batches);rows=[];start=time.perf_counter()
    from sklearn.metrics import f1_score
    cache=np.load(ROOT/cfg['feature_cache']);test_speakers=cache['speakers'][sim.test_indices]
    for t in range(cfg['steps']):
        for cid in range(6):
            model.zero_grad();idx=batches[t,cid]
            loss=torch.nn.functional.cross_entropy(model(torch.from_numpy(sim.X[idx])),torch.from_numpy(sim.y[idx]));loss.backward()
            gradient=torch.cat([p.grad.detach().reshape(-1) for p in model.parameters()])
            momentum[cid].mul_(cfg['beta']).add_(gradient,alpha=1-cfg['beta'])
        messages=momentum.clone()
        if threat=='negative_mean':messages=attack(messages,cfg['byzantine_client'],cfg['attack_factor'])
        kept=None
        if method=='mean':agg=messages.mean(dim=0)
        elif method=='median':agg=coordinate_median(messages)
        elif method=='centered_clip':agg=centered_clip(messages,center,cfg['clip_radius'])
        elif method=='bucket_median':
            perm=np.random.default_rng(np.random.SeedSequence([seed,t,9917])).permutation(6)
            agg=bucket_median(messages,perm,cfg['bucket_size'])
        elif method=='brae_model_adapter':
            candidates=[unpack(vector-cfg['step_size']*v,template) for v in messages]
            kept,_=brae_filter(unpack(vector,template),candidates,mad_beta=3.,cosine_min=-.3)
            agg=messages[kept].mean(dim=0) if kept else torch.zeros_like(vector)
        else:raise ValueError(method)
        center=agg.clone();vector=vector-cfg['step_size']*agg;set_params(model,unpack(vector,template))
        row=dict(step=t+1,aggregate_norm=float(agg.norm()),max_message_norm=float(messages.norm(dim=1).max()),kept_count=len(kept) if kept is not None else None,target_rejected=int(0 not in kept) if kept is not None else None)
        if (t+1)%10==0:
            with torch.no_grad():pred=model(torch.from_numpy(sim.Xtest)).argmax(dim=1).numpy()
            acc={s:float((pred[test_speakers==s]==sim.ytest[test_speakers==s]).mean()) for s in sim.client_speakers}
            row.update(accuracy=float((pred==sim.ytest).mean()),macro_f1=float(f1_score(sim.ytest,pred,average='macro')),minority_accuracy=acc[sim.extra['minority_speaker']],worst_speaker_accuracy=min(acc.values()),speaker_accuracies=json.dumps(acc,sort_keys=True))
        rows.append(row)
    pd.DataFrame(rows).to_csv(out/'trajectory.csv',index=False);torch.save(unpack(vector,template),out/'final_params.pt')
    result=dict(seed=seed,threat=threat,method=method,**{k:rows[-1][k] for k in ['accuracy','macro_f1','minority_accuracy','worst_speaker_accuracy']},wall_seconds=time.perf_counter()-start,batches_sha256=hashlib.sha256(batches.tobytes()).hexdigest(),initial_sha256=parameter_digest(template),final_sha256=parameter_digest(unpack(vector,template)),target_rejection_rate=float(np.mean([r['target_rejected'] for r in rows])) if method=='brae_model_adapter' else None)
    (out/'summary.json').write_text(json.dumps(result,indent=2));return result


def main():
    p=argparse.ArgumentParser();p.add_argument('--config',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();cfg=json.loads(a.config.read_text());a.out.mkdir(parents=True,exist_ok=False)
    torch.set_num_threads(4);shutil.copy2(__file__,a.out/'source.py');shutil.copy2(a.config,a.out/'configuration.json')
    manifest=dict(status='running',command=sys.argv,config_sha256=hashlib.sha256(a.config.read_bytes()).hexdigest(),source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),python=sys.version,torch=torch.__version__,numpy=np.__version__,device='cpu');(a.out/'manifest.json').write_text(json.dumps(manifest,indent=2));rows=[]
    try:
        for seed,threat,method in itertools.product(cfg['seeds'],cfg['threats'],cfg['methods']):
            result=run(cfg,seed,threat,method,a.out/f'seed{seed}_{threat}_{method}');rows.append(result);pd.DataFrame(rows).to_csv(a.out/'summary.csv',index=False);print(json.dumps(result),flush=True)
        f=pd.DataFrame(rows);assert (f.groupby('seed').batches_sha256.nunique()==1).all();assert (f.groupby('seed').initial_sha256.nunique()==1).all();manifest.update(status='complete',exit_code=0,runs=len(rows))
    except BaseException:
        manifest.update(status='failed',exit_code=1);(a.out/'failure.txt').write_text(traceback.format_exc());raise
    finally:(a.out/'manifest.json').write_text(json.dumps(manifest,indent=2))

if __name__=='__main__':main()
