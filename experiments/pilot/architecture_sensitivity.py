"""Fixed exploratory architecture study, isolated from accepted and frozen code.

Only research-module aliases are replaced in this process. Accepted SGD/BRAE
and all prior experiments remain unchanged on disk.
"""
import argparse, hashlib, importlib.metadata, json, platform, shutil, sys, time, traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
import torch
from asfl_iot.models import SmallMLP as AcceptedMLP
from experiments.pilot import causal, natural, wisdm, omission

CONTEXT={}
ACTIVE={}

class LinearClassifier(torch.nn.Module):
    def __init__(self,input_dim,num_classes):
        super().__init__();self.body=torch.nn.Identity();self.head=torch.nn.Linear(input_dim,num_classes)
    def forward(self,x):return self.head(self.body(x))

def factory(input_dim,num_classes,hidden=96):
    return LinearClassifier(input_dim,num_classes) if ACTIVE['model']=='linear' else AcceptedMLP(input_dim,num_classes,hidden=ACTIVE['hidden'])

def index_plan(seed,round_id,cid,n,epochs):
    rng=np.random.default_rng(np.random.SeedSequence([seed,round_id,cid,3837]))
    return [rng.permutation(n) for _ in range(epochs)]

def ordered_train(model,X,y,orders,lr,batch_size,device='cpu'):
    model.train();opt=torch.optim.SGD(model.parameters(),lr=lr,momentum=.9)
    loss_fn=torch.nn.CrossEntropyLoss()
    for order in orders:
        for start in range(0,len(y),batch_size):
            ids=order[start:start+batch_size]
            xb=torch.from_numpy(X[ids]).to(device);yb=torch.from_numpy(y[ids]).to(device)
            opt.zero_grad();loss=loss_fn(model(xb),yb);loss.backward();opt.step()

def keyed_train(model,X,y,epochs=2,lr=.02,batch_size=32,device='cpu'):
    cid=CONTEXT['cid'];CONTEXT['cid']+=1
    orders=index_plan(CONTEXT['seed'],CONTEXT['round'],cid,len(y),epochs)
    h=causal.digest_arrays(*orders);key=f"{CONTEXT['round']}:{cid}"
    old=CONTEXT['plans'].setdefault(key,h)
    assert old==h,'Policy-dependent local minibatch order'
    ordered_train(model,X,y,orders,lr,batch_size,device)

def install(variant):
    ACTIVE.clear();ACTIVE.update(variant)
    for module in [causal,natural,wisdm,omission]:module.SmallMLP=factory
    causal.train_local=keyed_train
    omission.simulation=simulation

def simulation(cfg,seed):
    sim=natural.FSDDSimulation(cfg,seed,'uniform') if cfg['dataset']=='fsdd' else wisdm.WISDMSimulation(cfg,seed)
    original=[p.copy() for p in sim.parts];budget=ACTIVE['budget']
    if cfg['dataset']=='fsdd' and budget==60:
        sim.parts=[np.concatenate([p[sim.y[p]==label][:6] for label in range(10)]) for p in original]
    elif cfg['dataset']=='wisdm':sim.parts=[p[:budget].copy() for p in original]
    assert all(len(p)==budget and len(np.unique(p))==budget for p in sim.parts)
    sim.extra['architecture_study']={'variant':dict(ACTIVE),'original_selection_parts':[p.tolist() for p in original],
        'training_examples_per_client':budget,'index_plan_key':'SeedSequence([seed,round,client,3837])',
        'batch_order_change':'Independent of model-construction RNG; separately labeled experimental variant'}
    if cfg['dataset']=='wisdm':sim.extra['client_label_counts']=[np.bincount(sim.y[p],minlength=6).tolist() for p in sim.parts]
    plans={};sim.minibatch_plan_hashes=plans
    prepare=sim.prepare
    def coupled_prepare(state):
        CONTEXT.clear();CONTEXT.update(seed=seed,round=state.round+1,cid=0,plans=plans)
        result=prepare(state)
        assert CONTEXT['cid']==sim.n
        return result
    sim.prepare=coupled_prepare
    ACTIVE['sim']=sim
    return sim

def source_manifest():
    paths=[Path(__file__),*[ROOT/f'experiments/pilot/{n}.py' for n in ['causal','natural','wisdm','omission']],*[ROOT/f'asfl_iot/{n}.py' for n in ['models','federated','brae','asyncflp','datt']]]
    return {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}

def main():
    p=argparse.ArgumentParser();p.add_argument('--config',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    protocol=json.loads(a.config.read_text());a.out.mkdir(exist_ok=False);torch.set_num_threads(4)
    sources=source_manifest();snap=a.out/'source_snapshot';snap.mkdir()
    for name in sources:
        dest=snap/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,dest)
    shutil.copy2(a.config,a.out/'config.json')
    manifest=dict(status='running',command=[sys.executable,*sys.argv],config_sha256=hashlib.sha256(a.config.read_bytes()).hexdigest(),
        source_hashes=sources,python=sys.version,platform=platform.platform(),packages={k:importlib.metadata.version(k) for k in ['torch','numpy','pandas','scipy','scikit-learn']},
        accepted_baseline_sha='98a86d7a392b0fe6a68f9818c2ae0a37c4a3b563',device='cpu',config=protocol)
    start=time.perf_counter();rows=[]
    try:
        for variant in protocol['variants']:
            install(variant);cfg=dict(protocol['common'],dataset=variant['dataset'],hidden=variant['hidden'],samples_per_client=variant['budget'],feature_cache=protocol['caches'][variant['dataset']])
            for seed in protocol['seeds']:
                case=a.out/f"{variant['name']}_seed{seed}"
                r=omission.balanced_case(cfg,seed,case)
                sim=ACTIVE.pop('sim');(case/'minibatch_plan_hashes.json').write_text(json.dumps(sim.minibatch_plan_hashes,sort_keys=True,indent=2))
                r.update(variant=variant['name'],dataset=variant['dataset'],model=variant['model'],hidden=variant['hidden'],budget=variant['budget'],scenario=case.name)
                rows.append(r);pd.DataFrame(rows).to_csv(a.out/'summary.csv',index=False);print(json.dumps(r),flush=True)
        manifest.update(status='complete',exit_code=0,cases=len(rows))
    except BaseException:
        manifest.update(status='failed',exit_code=1);(a.out/'failure.txt').write_text(traceback.format_exc());raise
    finally:
        manifest['wall_seconds']=time.perf_counter()-start;(a.out/'manifest.json').write_text(json.dumps(manifest,indent=2))
if __name__=='__main__':main()
