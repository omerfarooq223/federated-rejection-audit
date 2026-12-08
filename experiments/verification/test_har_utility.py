"""Boundary checks for isolated CNN and no-leakage/keyed diagnostics."""
import copy,hashlib,json
from pathlib import Path
import numpy as np
import pytest
import torch
from asfl_iot.models import get_params
from experiments.pilot import har_utility as h,causal

@pytest.fixture
def cfg():
    p=json.loads(Path('experiments/configs/har_utility_development_v1.json').read_text())['common']
    return dict(p,lr=.05,trigger_last_round=61,horizon=10,fork_round=61)

def test_keyed_cnn_preparation_preserves_global_rng_and_repeats(cfg):
    torch.set_num_threads(1);sim=h.HARSimulation(cfg,707,[1,2,3,4,5,6]);rng=torch.get_rng_state().clone();left=sim.prepare(sim.initial);right=sim.prepare(sim.initial.clone())
    assert torch.equal(rng,torch.get_rng_state())
    assert all(torch.equal(a[k],b[k]) for a,b in zip(left['params'],right['params']) for k in a)
    for policy in ['natural','all']:
        state,_=sim.apply(sim.initial,left,None if policy=='natural' else left['candidates']);sim.metrics(state,'validation');assert torch.equal(rng,torch.get_rng_state())

def test_cnn_ordered_sgd_matches_accepted_sgd_on_identical_batches(monkeypatch):
    from asfl_iot import federated
    from experiments.pilot.architecture_sensitivity import ordered_train,index_plan
    torch.manual_seed(4202);model=h.SignalCNN();other=copy.deepcopy(model);rng=np.random.default_rng(12);x=rng.normal(size=(12,9,128)).astype(np.float32);y=np.arange(12,dtype=np.int64)%6;orders=index_plan(22,1,0,12,2)
    class Loader:
        epoch=0
        def __iter__(self):
            ids=orders[self.epoch];self.epoch+=1
            for start in range(0,12,8):
                p=ids[start:start+8];yield torch.from_numpy(x[p]),torch.from_numpy(y[p])
    monkeypatch.setattr(federated,'make_loader',lambda *a,**k:Loader());federated.train_local(model,x,y,epochs=2,lr=.05,batch_size=8,device='cpu');ordered_train(other,x,y,orders,.05,8)
    assert all(torch.equal(v,get_params(other)[k]) for k,v in get_params(model).items())

def test_test_values_cannot_change_training_selection_scaler_or_focal(cfg,tmp_path):
    path=Path(cfg['signal_cache']);d=dict(np.load(path));mask=d['split']=='test';d['X'][mask]=d['X'][mask]*13+91
    dest=tmp_path/'signals.npz';np.savez_compressed(dest,**d);meta=json.loads((path.parent/'manifest.json').read_text());meta['signals_sha256']=hashlib.sha256(dest.read_bytes()).hexdigest();(tmp_path/'manifest.json').write_text(json.dumps(meta))
    original=h.HARSimulation(cfg,708,[1,2,3,4,5,6]);altered=h.HARSimulation(dict(cfg,signal_cache=str(dest)),708,[1,2,3,4,5,6]);assert original.client_subjects==altered.client_subjects
    assert np.array_equal(original.X,altered.X) and all(np.array_equal(a,b) for a,b in zip(original.parts,altered.parts))
    assert original.extra['channel_mean']==altered.extra['channel_mean'] and original.extra['channel_scale']==altered.extra['channel_scale']
    assert causal.parameter_digest(original.initial.params)==causal.parameter_digest(altered.initial.params)
