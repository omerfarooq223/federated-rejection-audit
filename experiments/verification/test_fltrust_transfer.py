"""New comparator contracts; do not alter accepted tests."""
import json
from pathlib import Path
import numpy as np
import torch
from experiments.pilot import causal
from experiments.pilot.fltrust_transfer import TransferSimulation,fltrust_weights,root_indices,ROOT

def config():return json.loads((ROOT/'experiments/configs/fltrust_transfer_development_v1.json').read_text())

def test_fltrust_matches_independent_numpy_and_degenerate_guards():
    a=np.array([[1.,2.],[-1.,-2.],[0.,0.],[2.,1.]]);b=np.array([2.,3.]);u,c,s,w,k=fltrust_weights(torch.tensor(a),torch.tensor(b))
    ns=np.linalg.norm(a,axis=1);nr=np.linalg.norm(b);cs=a.dot(b)/(ns+1e-9)/(nr+1e-9);sc=np.maximum(cs,0);ww=sc/(sc.sum()+1e-9);expected=(a*(nr/(ns+1e-9)*ww)[:,None]).sum(0)
    np.testing.assert_allclose(u.numpy(),expected,rtol=1e-14);np.testing.assert_allclose(w.numpy(),ww,rtol=1e-14);assert w[1]==w[2]==0
    for aa,bb in [(np.zeros((6,2)),b),(-np.ones((6,2)),b),(a,np.zeros(2))]:
        uu,*_=fltrust_weights(torch.tensor(aa),torch.tensor(bb));assert torch.isfinite(uu).all() and not torch.any(uu)

def test_root_training_separation_and_policy_independent_rng():
    torch.set_num_threads(2);cfg=config();idx=root_indices(cfg);d=np.load(ROOT/cfg['common']['signal_cache']);assert set(d['uid'][idx])<=set(range(1,7));assert np.all(d['split'][idx]=='train');assert np.bincount(d['y'][idx]).tolist()==[10]*6
    sim=TransferSimulation(cfg['common'],123454321,cfg['cohorts'][0],idx);s=sim.initial.clone();before=causal.parameter_digest(s.params);rng=torch.get_rng_state().clone();a=sim.prepare(s);b=sim.prepare(s)
    assert torch.equal(rng,torch.get_rng_state()) and torch.equal(a['gradients'],b['gradients']) and torch.equal(a['root'],b['root']);assert not set(idx)&set(sim.train_indices)
    first,r1=sim.apply(s,a,'all',[0,1,2,3,4]);second,r2=sim.apply(s,b,'all',[0,1,2,3,4]);assert causal.parameter_digest(first.params)==causal.parameter_digest(second.params);assert causal.parameter_digest(s.params)==before;assert sum(r['retained'] for r in r1)==5
    aged=s.clone();aged.staleness[:]=999;ageout,_=sim.apply(aged,sim.prepare(aged));natural,_=sim.apply(s,a);assert causal.parameter_digest(ageout.params)==causal.parameter_digest(natural.params)

def test_gradient_subtraction_descends_and_scores_not_state():
    torch.set_num_threads(2);cfg=config();sim=TransferSimulation(dict(cfg['common'],lr=1e-4),98765432,cfg['cohorts'][1],root_indices(cfg));s=sim.initial.clone();ready=sim.prepare(s)
    # Every client receives the same root gradient: aggregate should descend root loss.
    ready['gradients']=ready['root'].repeat(6,1);u,c,sc,w,k=fltrust_weights(ready['gradients'],ready['root']);ready.update(update=u,cosine=c,scores=sc,weights=w,scales=k)
    from asfl_iot.models import set_params
    from experiments.pilot.har_utility import SignalCNN
    def loss(state):
        m=SignalCNN();set_params(m,state.params)
        with torch.no_grad():return float(torch.nn.functional.cross_entropy(m(torch.from_numpy(sim.root_X)),torch.from_numpy(sim.root_y)))
    out,rows=sim.apply(s,ready);assert loss(out)<loss(s);assert set(vars(out))=={'params','staleness','round','theta','mu'};assert all(r['score']>0 for r in rows)
