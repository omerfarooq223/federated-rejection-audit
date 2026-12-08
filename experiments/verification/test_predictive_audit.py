"""Scope, observed-column purity, exact fallback and real scalar-branch identity."""
import json,math
from pathlib import Path
import numpy as np
import pytest
import torch
from experiments.pilot.predictive_audit import ROOT,kernel,truth,predict,allocation,calibrated_interval,column
from experiments.pilot.har_utility import HARSimulation
from experiments.pilot import causal

def test_tolerance_confidence_and_simultaneous_prefix_logic():
    assert 1-.95**59>=.95 and 1-.95**58<.95
    rng=np.random.default_rng(2026112617);d=rng.uniform(-.05,.05,(6,6));g=truth(d);profile=dict(mu={'0':0.},beta={str(k):.5 for k in [2,3,4,5]},scales={f'0:{k}':.01/k for k in [2,3,4,5]});order=[3,0,4,1,5,2];q=max(abs(g-predict(profile,0,d,order[:k]))/profile['scales'][f'0:{k}'] for k in [2,3,4,5]);k=allocation(profile,0,q);_,lo,hi=calibrated_interval(profile,0,d,order[:k],q);assert lo-1e-14<=g<=hi+1e-14 and (hi-lo)/2<=.02+1e-14

def test_partial_prediction_uses_only_observed_columns():
    p=json.loads((ROOT/'analysis/predictive_audit_development_v1/models.json').read_text())['brae'];d=np.random.default_rng(43).uniform(-1,1,(6,6));s=[0,2,5];q=2.;a=calibrated_interval(p,0,d,s,q);missing=[1,3,4];d[:,missing]=np.nan;b=calibrated_interval(p,0,d,s,q);assert a==b

def test_wide_forecast_falls_back_without_clipping_or_missing_outcomes():
    p=json.loads((ROOT/'analysis/predictive_audit_development_v1/models.json').read_text())['fltrust'];assert allocation(p,0,1e6)==6;d=np.zeros((6,6));d[0,0]=1;v,lo,hi=calibrated_interval(p,0,d,list(range(6)),1e6);assert v==lo==hi==truth(d)
    d[0,0]=np.nan
    with pytest.raises(AssertionError):calibrated_interval(p,0,d,list(range(6)),1e6)

def test_real_column_matches_manual_existing_simulator():
    torch.set_num_threads(2);cfg=json.loads((ROOT/'experiments/configs/har_utility_external_v1.json').read_text());sim=HARSimulation(cfg['common'],2026112617,cfg['cohorts'][0]);state=sim.initial.clone();ready=sim.prepare(state);before=causal.parameter_digest(state.params);d,metrics,events,hashes=column(sim,state,ready,2,'brae');manual=[]
    for policy in ['brae','all']:
        b,_=sim.apply(state,ready,[i for i in range(6) if i!=2]);values=[]
        for _ in range(10):
            r=sim.prepare(b);b,_=sim.apply(b,r,None if policy=='brae' else r['candidates']);values.append([m['accuracy'] for m in sim.metrics(b)])
        manual.append(np.mean(values,axis=0));assert causal.parameter_digest(b.params)==hashes[policy]
    np.testing.assert_allclose(d,manual[0]-manual[1],rtol=0,atol=3e-16);assert causal.parameter_digest(state.params)==before and len(metrics)==120 and len(events)==132
