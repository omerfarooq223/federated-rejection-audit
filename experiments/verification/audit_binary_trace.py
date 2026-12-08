"""Verify complete fresh-case provenance and replay the two archived witnesses."""
import argparse
from collections import defaultdict
import csv
import gzip
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from experiments.pilot import causal
from experiments.pilot.architecture_sensitivity import index_plan
from experiments.pilot.triage_audit import run_trial


def read(path):
    return json.loads(path.read_text())


def gz_json(path):
    with gzip.open(path,'rt') as stream:
        return json.load(stream)


def gz_csv(path):
    with gzip.open(path,'rt',newline='') as stream:
        return list(csv.DictReader(stream))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def reconstruct(path):
    rejection = np.full((6,6,10),-1,dtype=np.int8)
    accuracy = np.full((6,6,10),np.nan)
    ids = {}
    sizes = {}
    for row in gz_csv(path/'events.csv.gz'):
        h = int(row['horizon'])
        if row['policy']=='brae' and h>0:
            i,j=int(row['client_id']),int(row['omitted'])
            assert rejection[i,j,h-1]==-1 and row['actual_rejected'] in ('True','False')
            rejection[i,j,h-1] = row['actual_rejected']=='True'
    for row in gz_csv(path/'outcomes.csv.gz'):
        if row['policy']=='brae':
            i,j,h=int(row['client_id']),int(row['omitted']),int(row['horizon'])-1
            assert np.isnan(accuracy[i,j,h])
            accuracy[i,j,h]=float(row['accuracy'])
            ids[i]=int(row['participant'])
            sizes[i]=int(row['test_examples'])
    assert (rejection>=0).all() and np.isfinite(accuracy).all()
    means=accuracy.mean(axis=2)
    own=means.diagonal()
    utility=(means.sum(axis=1)-own)/5-own
    return rejection,utility,tuple(ids[i] for i in range(6)),tuple(sizes[i] for i in range(6))


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    a.out.mkdir(exist_ok=False)
    torch.set_num_threads(2)
    ref=ROOT/'experiments/results/proxy_confirmation_brae_v1'
    fresh=ROOT/'experiments/results/binary_trace_holdout_brae_v1'
    cfg=read(fresh/'config.json')
    manifest=read(fresh/'manifest.json')
    assert manifest['status']=='complete' and manifest['cases']==24
    assert digest(fresh/'config.json')==manifest['config_sha256']==digest(ROOT/'experiments/configs/binary_trace_holdout_v1.json')
    for name,expected in cfg['source_hashes'].items():
        assert digest(ROOT/name)==digest(fresh/'source_snapshot'/name)==expected
    seeds=[]
    excluded=set(cfg['excluded_seeds'])
    rng=np.random.default_rng(cfg['generator_seeds']['brae'])
    while len(seeds)<6:
        seed=int(rng.integers(1,2**31))
        if seed not in excluded:
            seeds.append(seed)
    assert seeds==cfg['seeds']['brae']
    primary=read(ROOT/'analysis/binary_trace_checked_v1/summary.json')
    threshold=.02+1e-12
    classes=defaultdict(list)
    for row in read(ref/'config.json')['queries']['brae']:
        bits,values,ids,sizes=reconstruct(ref/row['trial_id'])
        for i in range(6):
            classes[ids,i,sizes[i],bits.tobytes()].append(values[i]>=threshold)
    assert sum(len(set(flags))==2 for flags in classes.values())==primary['mixed_classes']
    assert sum(min(sum(flags),len(flags)-sum(flags)) for flags in classes.values())==primary['unavoidable_reference_errors']
    checked_plans=0
    matches=set()
    opposite=set()
    for irow,query in enumerate(cfg['queries']['brae']):
        family,cohort=divmod(irow,4)
        assert (query['family_index'],query['cohort'],query['seed'])==(family,cohort,seeds[family])
        path=fresh/query['trial_id']
        result=read(path/'result.json')
        assert result['operational_branches']==12 and result['oracle_branches']==0
        events=gz_csv(path/'events.csv.gz')
        outcome=gz_csv(path/'outcomes.csv.gz')
        assert len(events)==792 and len(outcome)==720
        for policy in ('brae','all'):
            for j in range(6):
                fork=[r for r in events if r['policy']==policy and int(r['horizon'])==0 and int(r['omitted'])==j]
                assert len(fork)==6 and sum(r['retained']=='True' for r in fork)==5
                assert all(float(r['aggregation_weight'])==(.2 if int(r['client_id'])!=j else 0) for r in fork)
        provenance=gz_json(path/'provenance.json.gz')
        assert provenance['byzantine_ids']==[] and not set(provenance['test_indices'])&set(provenance['train_indices'])
        assert sorted(provenance['client_subjects'])==sorted(cfg['rules']['brae']['cohorts'][cohort])
        state=torch.load(path/'fork_state.pt',map_location='cpu',weights_only=False)
        assert causal.parameter_digest(state['params'])==result['fork_hash']
        plans=read(path/'minibatch_plan_hashes.json')
        assert len(plans)==426
        for key,expected in plans.items():
            rr,client=map(int,key.split(':'))
            assert causal.digest_arrays(*index_plan(query['seed'],rr,client,60,2))==expected
            checked_plans+=1
        bits,values,ids,sizes=reconstruct(path)
        for i in range(6):
            candidates=classes.get((ids,i,sizes[i],bits.tobytes()),[])
            if candidates:
                matches.add((query['trial_id'],i))
                if any(flag!=(values[i]>=threshold) for flag in candidates):
                    opposite.add((query['trial_id'],i))
    assert len(matches)==primary['matched_observations'] and len(opposite)==primary['opposite_label_observations']
    assert opposite=={(r['fresh']['case'],r['fresh']['client']) for r in primary['fresh_witnesses']}
    strongest=primary['witnesses'][0]
    low,high=strongest['low'],strongest['high']
    lbits,lc,lids,ln=reconstruct(ref/low['case'])
    hbits,hc,hids,hn=reconstruct(ref/high['case'])
    i=low['client']
    assert np.array_equal(lbits,hbits) and lids==hids and ln==hn and lc[i]<threshold<=hc[i]
    lprov=gz_json(ref/low['case']/'provenance.json.gz')
    hprov=gz_json(ref/high['case']/'provenance.json.gz')
    assert lprov['test_indices']==hprov['test_indices']
    replays=[]
    rcfg=read(ref/'config.json')
    dummy={'cohorts':{str(i):dict(mu=0.,scale=1.,eligible=False) for i in range(4)}}
    for label,base,config,case in [('archived_low',ref,rcfg,low['case']),('archived_high',ref,rcfg,high['case']),('fresh_first',fresh,cfg,cfg['queries']['brae'][0]['trial_id'])]:
        query=next(q for q in config['queries']['brae'] if q['trial_id']==case)
        destination=a.out/label
        run_trial(config,'brae','calibration',query,dummy,None,destination)
        for name in ['outcomes.csv.gz','events.csv.gz','final_hashes.json','minibatch_plan_hashes.json']:
            assert digest(base/case/name)==digest(destination/name),(case,name)
        replays.append(dict(case=case,selection=label,exact=True))
    summary=dict(status='pass',fresh_cases=24,fresh_binary_decisions=8640,fresh_plan_hashes=checked_plans,archive_mixed_classes=primary['mixed_classes'],opposite_label_observations=len(opposite),exact_replays=replays,witness_full_test_indices_match=True)
    (a.out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary))


if __name__=='__main__':
    main()
