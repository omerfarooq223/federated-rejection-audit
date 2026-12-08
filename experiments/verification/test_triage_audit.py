"""Forecast is not measurement; difficult cases remain exact and fully charged."""
import hashlib,json
from copy import deepcopy
import numpy as np
import torch
from experiments.pilot.triage_audit import ROOT,predict,allocation,calibrated_interval,run_trial

def settings():
    cfg=json.loads((ROOT/'experiments/configs/triage_audit_v2.json').read_text());profiles=json.loads((ROOT/cfg['profile']).read_text());return cfg,profiles

def test_forecast_never_reads_missing_counterfactuals():
    cfg,p=settings();profile=p['brae'];assert profile['cohorts']['1']['eligible'];d=np.full((6,6),np.nan);v,lo,hi=calibrated_interval(profile,1,d,[],1.);assert v==profile['cohorts']['1']['mu'] and lo<=v<=hi;assert allocation(profile,1,1.)==0
    d[:]=100;assert (v,lo,hi)==calibrated_interval(profile,1,d,[],1.)

def test_hard_or_uncertain_cohort_requires_full_reference():
    cfg,p=settings();profile=p['brae'];assert not profile['cohorts']['0']['eligible'];assert allocation(profile,0,0.)==6 and allocation(profile,1,1e9)==6
    d=np.eye(6);v,lo,hi=calibrated_interval(profile,0,d,list(range(6)),0.);assert v==lo==hi==-1

def test_real_forecast_sealed_before_all_oracle_queries(tmp_path):
    torch.set_num_threads(2);cfg,profiles=settings();cfg=deepcopy(cfg);cfg['rules']['brae']['common'].update(fork_round=2,trigger_last_round=2);row=dict(trial_id='unit_forecast',seed=2026112617,cohort=1,order=[0,1,2,3,4,5]);out=tmp_path/'forecast';r=run_trial(cfg,'brae','evaluation',row,profiles['brae'],.1,out);sealed=json.loads((out/'sealed_audit.json').read_text());ledger=json.loads((out/'ledger.json').read_text());assert sealed['output_mode']=='forecast' and sealed['branches']==r['operational_branches']==0 and r['oracle_branches']==12;assert all(x['phase']=='oracle' for x in ledger) and r['oracle_begin_ns']>=sealed['sealed_ns'];assert sealed['estimate']==profiles['brae']['cohorts']['1']['mu'];assert hashlib.sha256((out/'sealed_audit.json').read_bytes()).hexdigest()==r['sealed_sha256']

def test_hard_calibration_case_retains_raw_error_without_trimming(tmp_path):
    torch.set_num_threads(2);cfg,profiles=settings();cfg=deepcopy(cfg);cfg['rules']['brae']['common'].update(fork_round=2,trigger_last_round=2);row=dict(trial_id='unit_exact',seed=2026112617,cohort=0,order=[0,1,2,3,4,5]);r=run_trial(cfg,'brae','calibration',row,profiles['brae'],None,tmp_path/'exact');assert not r['eligible_forecast_stratum'];assert r['simultaneous_score']==0 and r['raw_prior_error']==abs(r['G']-profiles['brae']['cohorts']['0']['mu']);assert r['operational_branches']==r['total_reference_branches']==12
