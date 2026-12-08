import copy
import random
import numpy as np
import pandas as pd
import pytest
import torch
from asfl_iot.federated import run_federated as original
from experiments.pilot.instrumented import run_federated as observed


@pytest.mark.parametrize('flags', [
    dict(use_brae=True, byz_frac=.3),
    dict(use_datt=True, use_async=True, use_brae=True, use_pfl=True, dp_mode='sadp', packet_loss=.2, byz_frac=.2),
    dict(sync_blocking=True, packet_loss=1., use_datt=True),
])
def test_logging_preserves_parameters_history_and_rng(flags):
    kwargs=dict(seed=42, rounds=3, num_clients=10, device='cpu', return_state=True, **flags)
    before,state=original(**kwargs)
    np_before=np.random.get_state();torch_before=torch.get_rng_state().clone();py_before=random.getstate()
    trace=[];after,state2=observed(**kwargs,trace=trace)
    pd.testing.assert_frame_equal(before.drop(columns='elapsed_sec'),after.drop(columns='elapsed_sec'))
    assert all(torch.equal(state['global_params'][k],state2['global_params'][k]) for k in state['global_params'])
    assert torch.equal(torch_before,torch.get_rng_state()) and py_before==random.getstate()
    np_after=np.random.get_state();assert np_before[0]==np_after[0] and np.array_equal(np_before[1],np_after[1]) and np_before[2:]==np_after[2:]
    assert len(trace)==30 and len({(r['round'],r['client_id']) for r in trace})==30
    for row in trace:
        assert row['staleness_after']==(0 if row['retained'] else row['staleness_before']+1)
        if not row['entered_brae']:assert row['brae_rejected'] is None and row['brae_distance'] is None
    for h in range(1,4):
        selected=[r for r in trace if r['round']==h and r['retained']]
        if selected:assert sum(r['aggregation_weight'] for r in selected)==pytest.approx(1.)


def test_equal_curvature_counterexample():
    # Heterogeneous optima do not imply growing cross-population gradient gaps.
    gaps=[((w-1.)-(w+2.)) for w in [-100.,0.,1.,50.]]
    assert gaps==[-3.]*4

from experiments.pilot.causal import Simulation, intervention_keep
from pathlib import Path
import json


def test_pilot_clone_exogenous_rng_and_training_split():
    cfg=json.loads(Path('experiments/configs/pilot_v1.json').read_text())
    sim=Simulation(cfg,42,1,'staleness',0.)
    assert not set(sim.train_indices)&set(sim.test_indices)
    assert len(set(np.concatenate(sim.parts)))==1000
    assert all(len(p)==100 for p in sim.parts)
    state=sim.initial.clone();other=state.clone();key=next(iter(state.params))
    assert state.params[key].data_ptr()!=other.params[key].data_ptr()
    rng=torch.get_rng_state().clone();p=sim.prepare(state);q=sim.prepare(other)
    assert torch.equal(rng,torch.get_rng_state())
    assert all(torch.equal(a[k],b[k]) for a,b in zip(p['params'],q['params']) for k in a)
    a,rows=sim.apply(state,p);b,_=sim.apply(other,q)
    assert all(torch.equal(a.params[k],b.params[k]) for k in a.params)
    assert np.array_equal(a.staleness,b.staleness)
    assert all(torch.equal(state.params[k],sim.initial.params[k]) for k in state.params)


def test_one_round_intervention_budget():
    assert intervention_keep([1,2,3],'reject',0)==[1,2,3]
    assert intervention_keep([1,2,3],'include',0)==[1,2,3,0]
    assert intervention_keep([1,2,3],'swap',0,1)==[2,3,0]
    with pytest.raises(ValueError):intervention_keep([1,2,3],'swap',0,9)

@pytest.mark.parametrize('minority',[1,2])
@pytest.mark.parametrize('fraction',[.4,.6,.8])
def test_mixed_support_equal_counts_and_disjoint_records(minority,fraction):
    cfg=json.loads(Path('experiments/configs/pilot_v2.json').read_text());cfg['minority_label_fraction']=fraction
    sim=Simulation(cfg,42,minority,'uniform',0.)
    assert len(set(np.concatenate(sim.parts)))==1000
    for cid,idx in enumerate(sim.parts):
        expected=int(100*(fraction if cid<minority else .1))
        assert len(idx)==100 and int(np.isin(sim.y[idx],[8,9]).sum())==expected


def test_intervention_changes_model_and_sham_branches_match():
    cfg=json.loads(Path('experiments/configs/pilot_v1.json').read_text());sim=Simulation(cfg,42,1,'uniform',0.)
    state=sim.initial.clone()
    for _ in range(5):
        p=sim.prepare(state)
        if state.round>=4 and 0 not in p['keep']:break
        state,_=sim.apply(state,p)
    assert 0 not in p['keep'] and 0 in p['candidates']
    reject,_=sim.apply(state,p);include,_=sim.apply(state,p,intervention_keep(p['keep'],'include',0))
    assert any(not torch.equal(reject.params[k],include.params[k]) for k in reject.params)
    a,_=sim.apply(reject,sim.prepare(reject));b,_=sim.apply(reject.clone(),sim.prepare(reject.clone()))
    assert all(torch.equal(a.params[k],b.params[k]) for k in a.params)
    assert a.round==b.round==state.round+2


def test_common_translation_preserves_mad_but_not_full_model_cosine():
    from asfl_iot.brae import brae_filter
    global_params={'p':torch.tensor([1.,0.])}
    clients=[{'p':torch.tensor([-1.,1.])} for _ in range(9)]
    shift=torch.tensor([10.,0.])
    keep,a=brae_filter(global_params,clients)
    keep2,b=brae_filter({'p':global_params['p']+shift},[{'p':p['p']+shift} for p in clients])
    assert np.array_equal(a['distances'],b['distances'])
    assert len(keep)==0 and len(keep2)==9
