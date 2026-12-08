"""Behavioral evidence for source-paper discrepancies and logging boundary paths.

Fixtures/spies affect tests only. They are not experimental results or baseline fixes.
"""
import copy
import random
import numpy as np
import pandas as pd
import pytest
import torch
import asfl_iot.federated as core
import asfl_iot.pfl as pfl
import asfl_iot.dataset as dataset
from asfl_iot.brae import brae_filter
from asfl_iot.datt import compute_datt_threshold
from asfl_iot.asyncflp import compute_staleness_weights
from asfl_iot.sadp import add_sadp
from asfl_iot.models import get_params
from experiments.pilot.instrumented import run_federated as logged


def test_brae_small_cohort_bypasses_even_opposite_models():
    reference={'p':torch.tensor([1.])};opposite={'p':torch.tensor([-1.])}
    keep,info=brae_filter(reference,[opposite,opposite]);assert keep==[0,1] and 'cosines' not in info
    keep,info=brae_filter(reference,[opposite]*3);assert keep==[] and info['detected']==3


def test_classifier_heads_are_visible_to_brae():
    reference={'body.weight':torch.tensor([1.]),'head.weight':torch.tensor([100.])}
    models=[{'body.weight':torch.tensor([1.]),'head.weight':torch.tensor([-100.])} for _ in range(3)]
    assert brae_filter(reference,models)[0]==[]
    assert brae_filter({'body.weight':reference['body.weight']},[{'body.weight':p['body.weight']} for p in models])[0]==[0,1,2]


def test_datt_uses_fleet_decline_not_individual_history():
    scores=np.array([.2,.4,.6,.8]);zero=np.zeros(4)
    theta,mu=compute_datt_threshold(scores,zero,prev_mu=.7,prev_theta=.6)
    assert theta==pytest.approx(.44) and mu==pytest.approx(.5)
    theta,_=compute_datt_threshold(scores,zero,prev_mu=.3,prev_theta=.2)
    assert theta==pytest.approx(.32)
    reverse,_=compute_datt_threshold(scores[::-1],zero,prev_mu=.7,prev_theta=.6)
    assert reverse==pytest.approx(.44)


def test_staleness_order_decay_and_underflow_fallback():
    age=np.array([0.,2.,0.,5.]);w=compute_staleness_weights(age,[1,3])
    assert w.sum()==pytest.approx(1.) and w[0]/w[1]==pytest.approx(np.exp(.9))
    assert np.allclose(w[::-1],compute_staleness_weights(age,[3,1]))
    assert np.array_equal(compute_staleness_weights(np.full(4,1e6),[1,3]),[.5,.5])
    assert len(compute_staleness_weights(age,[]))==0


def test_sadp_scales_are_parameter_names_not_privacy_accounting(monkeypatch):
    monkeypatch.setattr(torch,'randn_like',lambda v:torch.ones_like(v))
    zero={k:torch.zeros(1) for k in ['head.weight','body.0.weight','body.0.bias']}
    out=add_sadp(zero,base_noise=1.)
    assert out['head.weight'].item()==pytest.approx(.6)
    assert out['body.0.weight'].item()==pytest.approx(.8)
    assert out['body.0.bias'].item()==pytest.approx(.35)
    assert all(v.item()==0 for v in zero.values())


def test_epsilon_delta_knobs_do_not_change_sadp_parameters():
    kwargs=dict(seed=42,rounds=1,num_clients=4,use_static_trust=False,dp_mode='sadp',device='cpu',return_state=True)
    _,a=core.run_federated(**kwargs,config=dict(dp_epsilon=.01,dp_delta=1e-12,local_epochs=1))
    _,b=core.run_federated(**kwargs,config=dict(dp_epsilon=99.,dp_delta=.1,local_epochs=1))
    assert all(torch.equal(a['global_params'][k],b['global_params'][k]) for k in a['global_params'])


def test_pfl_heads_survive_rejection_but_global_model_does_not_update(monkeypatch):
    monkeypatch.setattr(core,'brae_filter',lambda g,p:([],{'detected':len(p)}))
    kwargs=dict(seed=42,num_clients=4,use_static_trust=False,use_pfl=True,use_brae=True,device='cpu',return_state=True,config={'local_epochs':1})
    _,initial=core.run_federated(**kwargs,rounds=0)
    history,state=core.run_federated(**kwargs,rounds=1)
    assert history.iloc[-1]['round']==0
    assert all(h is not None for h in state['client_heads'])
    assert all(torch.equal(initial['global_params'][k],state['global_params'][k]) for k in initial['global_params'])
    assert not {'staleness','rng_state','prev_theta','round'}&set(state)


def test_local_bodies_always_start_from_latest_global_even_with_age_weights(monkeypatch):
    starts=[];aggregates=[];average=core.average_params
    def train(model,*args,**kwargs):
        starts.append(get_params(model))
        with torch.no_grad():
            for p in model.body.parameters():p.add_(.01)
    def record_average(*args,**kwargs):
        result=average(*args,**kwargs);aggregates.append(copy.deepcopy(result));return result
    monkeypatch.setattr(core,'train_local',train);monkeypatch.setattr(core,'average_params',record_average)
    core.run_federated(seed=42,rounds=3,num_clients=4,use_static_trust=False,use_async=True,device='cpu')
    assert len(starts)==12 and len(aggregates)==3
    for r in range(1,3):
        for start in starts[r*4:(r+1)*4]:
            assert all(torch.equal(start[k],aggregates[r-1][k]) for k in start if k.startswith('body.'))
    assert any(not torch.equal(starts[0][k],starts[4][k]) for k in starts[0] if k.startswith('body.'))


def test_pfl_evaluation_samples_records_already_passed_to_local_training(monkeypatch):
    X=np.arange(160,dtype=np.float32).reshape(20,8);y=np.tile([0,1],10);test=np.full((8,8),-999.,dtype=np.float32)
    monkeypatch.setattr(core,'load_dataset',lambda *args:(X,test,y,np.tile([0,1],4),2,8))
    monkeypatch.setattr(core,'dirichlet_partition',lambda *args,**kwargs:[list(range(10)),list(range(10,20))])
    trained=[];evaluated=[];original=core.train_local
    def record_training(model,features,*args,**kwargs):
        trained.extend(tuple(row) for row in features);return original(model,features,*args,**kwargs)
    monkeypatch.setattr(core,'train_local',record_training)
    _,state=core.run_federated(seed=42,rounds=1,num_clients=2,use_static_trust=False,use_pfl=True,config={'local_epochs':1},device='cpu',return_state=True)
    def record_evaluation(model,features,*args,**kwargs):
        evaluated.extend(tuple(row) for row in features);return {'accuracy':0.,'macro_f1':0.}
    monkeypatch.setattr(pfl,'evaluate_model',record_evaluation)
    pfl.evaluate_personalized_clients(state,device='cpu')
    assert evaluated and set(evaluated)<=set(trained) and not set(evaluated)&{tuple(row) for row in test}


def test_accepted_preprocessing_fits_all_records_before_split(monkeypatch):
    from sklearn.preprocessing import StandardScaler
    fitted=[]
    class ObservedScaler(StandardScaler):
        def fit_transform(self,X,*args,**kwargs):
            fitted.append(len(X));return super().fit_transform(X,*args,**kwargs)
    monkeypatch.setattr(dataset,'StandardScaler',ObservedScaler)
    train,test,*_=dataset.load_digits_dataset(42)
    assert fitted==[1797] and len(train)==1347 and len(test)==450


@pytest.mark.parametrize('flags',[
    dict(num_clients=2,use_brae=True,use_pfl=True,use_static_trust=False),
    dict(num_clients=4,packet_loss=1.,use_static_trust=False),
    dict(num_clients=4,config={'trust_threshold':1.}),
    dict(num_clients=4,byz_frac=1.,use_static_trust=False,use_brae=True,use_pfl=True),
    dict(num_clients=4,dp_mode='fixed_dp',use_pfl=True,use_async=True),
    dict(num_clients=4,hidden=192,use_pfl=True,use_datt=True,use_brae=True,packet_loss=.3),
])
def test_passive_logging_preserves_heads_data_parameters_and_rng_on_boundaries(flags):
    kwargs=dict(seed=42,rounds=2,device='cpu',return_state=True,**flags)
    before,a=core.run_federated(**kwargs);rng=(random.getstate(),np.random.get_state(),torch.get_rng_state().clone())
    trace=[];after,b=logged(**kwargs,trace=trace)
    pd.testing.assert_frame_equal(before.drop(columns='elapsed_sec'),after.drop(columns='elapsed_sec'),check_exact=True)
    assert all(torch.equal(a['global_params'][k],b['global_params'][k]) for k in a['global_params'])
    for x,z in zip(a['client_heads'],b['client_heads']):
        assert (x is None)==(z is None)
        if x is not None:assert all(torch.equal(x[k],z[k]) for k in x)
    assert a['parts']==b['parts'] and all(np.array_equal(x,z) for x,z in zip(a['data'],b['data']))
    assert random.getstate()==rng[0] and torch.equal(torch.get_rng_state(),rng[2])
    now=np.random.get_state();assert rng[1][0]==now[0] and np.array_equal(rng[1][1],now[1]) and rng[1][2:]==now[2:]
    assert len(trace)==kwargs['num_clients']*kwargs['rounds']
    for row in trace:
        assert row['staleness_after']==(0 if row['retained'] else row['staleness_before']+1)
        if not row['entered_brae']:assert row['brae_rejected'] is None
        if row['brae_bypassed']:assert row['brae_distance'] is None and row['brae_cosine'] is None


def test_quorum_skip_labels_online_untrained_clients_without_changing_execution():
    kwargs=dict(seed=42,rounds=3,num_clients=4,packet_loss=.5,use_static_trust=False,sync_blocking=True,config={'sync_quorum':1.},device='cpu',return_state=True)
    before,a=core.run_federated(**kwargs);state=torch.get_rng_state().clone()
    trace=[];after,b=logged(**kwargs,trace=trace)
    pd.testing.assert_frame_equal(before.drop(columns='elapsed_sec'),after.drop(columns='elapsed_sec'),check_exact=True)
    assert all(torch.equal(a['global_params'][k],b['global_params'][k]) for k in a['global_params'])
    assert torch.equal(state,torch.get_rng_state())
    waiting=[row for row in trace if row['online'] and not row['trained']]
    assert waiting and all(row['exclusion_reason']=='quorum' for row in waiting)
