"""Checks for the new trainer and cross-architecture coupling, not old baseline reruns."""
import copy,json
from pathlib import Path
import numpy as np
import torch
from asfl_iot import federated
from asfl_iot.models import SmallMLP,get_params
from experiments.pilot import architecture_sensitivity as a

def test_ordered_trainer_matches_accepted_sgd_on_identical_batches(monkeypatch):
    torch.set_num_threads(1);torch.manual_seed(4201)
    x=np.random.default_rng(123).normal(size=(60,5)).astype(np.float32);y=np.arange(60,dtype=np.int64)%3
    left=SmallMLP(5,3,hidden=48);right=copy.deepcopy(left);orders=a.index_plan(42,4,2,60,2)
    class EpochLoader:
        epoch=0
        def __iter__(self):
            order=orders[self.epoch];self.epoch+=1
            for start in range(0,60,32):
                ids=order[start:start+32];yield torch.from_numpy(x[ids]),torch.from_numpy(y[ids])
    monkeypatch.setattr(federated,'make_loader',lambda *args,**kwargs:EpochLoader())
    federated.train_local(left,x,y,epochs=2,lr=.02,batch_size=32,device='cpu')
    a.ordered_train(right,x,y,orders,.02,32)
    assert all(torch.equal(v,get_params(right)[k]) for k,v in get_params(left).items())

def protocol():return json.loads(Path('experiments/configs/architecture_sensitivity_v1.json').read_text())
def make(variant,seed):
    p=protocol();a.install(variant)
    cfg=dict(p['common'],dataset=variant['dataset'],hidden=variant['hidden'],samples_per_client=variant['budget'],feature_cache=p['caches'][variant['dataset']])
    return a.simulation(cfg,seed)

def test_architecture_coupling_and_repeated_branch_orders():
    p=protocol();seed=p['seeds'][0];by_domain={}
    for v in p['variants']:
        if v['budget']!=60:continue
        sim=make(v,seed);sim.prepare(sim.initial);first=dict(sim.minibatch_plan_hashes);sim.prepare(sim.initial.clone())
        assert sim.minibatch_plan_hashes==first and len(first)==6
        record=(sim.provenance()['partition_sha256'],sim.provenance()['data_sha256'],first)
        if v['dataset'] in by_domain:assert record==by_domain[v['dataset']]
        by_domain[v['dataset']]=record

def test_fsdd_balanced_nested_budget_and_same_initial_parameters():
    p=protocol();variants={v['name']:v for v in p['variants']};seed=p['seeds'][0]
    small=make(variants['fsdd_mlp96_n60'],seed);large=make(variants['fsdd_mlp96_n100'],seed)
    assert small.provenance()['initial_parameter_sha256']==large.provenance()['initial_parameter_sha256']
    for s,l in zip(small.parts,large.parts):
        assert set(s)<=set(l) and np.array_equal(np.bincount(small.y[s]),np.full(10,6))
