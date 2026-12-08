"""Exact observational ambiguity for matched omission accuracy from rejection bits."""
import argparse
from collections import defaultdict
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = .02 + 1e-12


def load(path):
    with gzip.open(path, 'rt', newline='') as stream:
        return list(csv.DictReader(stream))


def read_case(path, query):
    decisions = {}
    for row in load(path/'events.csv.gz'):
        if row['policy'] == 'brae' and int(row['horizon']) > 0:
            key = tuple(int(row[k]) for k in ('client_id','omitted','horizon'))
            assert key not in decisions and row['actual_rejected'] in ('True','False')
            decisions[key] = int(row['actual_rejected']=='True')
    assert len(decisions) == 360
    tensor = bytes(decisions[i,j,h] for i in range(6) for j in range(6) for h in range(1,11))
    accuracies = defaultdict(dict)
    identities = defaultdict(set)
    for row in load(path/'outcomes.csv.gz'):
        if row['policy'] == 'brae':
            i,j,h = (int(row[k]) for k in ('client_id','omitted','horizon'))
            assert h not in accuracies[i,j]
            accuracies[i,j][h] = float(row['accuracy'])
            identities[i].add((int(row['participant']),int(row['test_examples'])))
    assert all(len(identities[i])==1 for i in range(6))
    ordered = tuple(next(iter(identities[i])) for i in range(6))
    assert all(set(accuracies[i,j])==set(range(1,11)) for i in range(6) for j in range(6))
    observations=[]
    for i,(person,n) in enumerate(ordered):
        branch_means=[math.fsum(accuracies[i,j].values())/10 for j in range(6)]
        cost=math.fsum(v for j,v in enumerate(branch_means) if j!=i)/5-branch_means[i]
        key=(tuple(p for p,_ in ordered),i,n,tensor)
        observations.append((key,dict(case=query['trial_id'],seed=query['seed'],family=query['family_index'],cohort=query['cohort'],participant=person,client=i,test_count=n,U=cost,label=cost>=REFERENCE,trace_sha256=hashlib.sha256(tensor).hexdigest())))
    return observations


def batch(config,run):
    config=json.loads(config.read_text())
    manifest=json.loads((run/'manifest.json').read_text())
    queries=config['queries']['brae']
    assert manifest['status']=='complete' and manifest['cases']==len(queries)
    return [pair for query in queries for pair in read_case(run/query['trial_id'],query)]


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--holdout',action='store_true')
    args=parser.parse_args()
    args.out.mkdir(exist_ok=False)
    reference=batch(ROOT/'experiments/configs/proxy_confirmation_v1.json',ROOT/'experiments/results/proxy_confirmation_brae_v1')
    classes=defaultdict(list)
    for key,row in reference:
        classes[key].append(row)
    mixed=[]
    for rows in classes.values():
        positive=sum(r['label'] for r in rows)
        if 0<positive<len(rows):
            lo=min(rows,key=lambda r:r['U']);hi=max(rows,key=lambda r:r['U'])
            mixed.append(dict(low=lo,high=hi,group_size=len(rows),positive=positive,unavoidable_errors=min(positive,len(rows)-positive),pair_minimax_abs_error=(hi['U']-lo['U'])/2))
    mixed.sort(key=lambda r:r['pair_minimax_abs_error'],reverse=True)
    result=dict(reference_cases=len(reference)//6,reference_observations=len(reference),mixed_classes=len(mixed),unavoidable_reference_errors=sum(m['unavoidable_errors'] for m in mixed),witnesses=mixed)
    if args.holdout:
        fresh=batch(ROOT/'experiments/configs/binary_trace_holdout_v1.json',ROOT/'experiments/results/binary_trace_holdout_brae_v1')
        matched=[];opposite=[]
        for key,row in fresh:
            if key in classes:
                matched.append(row)
                others=[r for r in classes[key] if r['label']!=row['label']]
                if others:
                    opposite.append(dict(fresh=row,archived_opposite=others))
        result.update(fresh_cases=len(fresh)//6,fresh_observations=len(fresh),matched_observations=len(matched),matched_cases=len({r['case'] for r in matched}),opposite_label_observations=len(opposite),opposite_label_cases=len({r['fresh']['case'] for r in opposite}),opposite_label_families=len({r['fresh']['family'] for r in opposite}),fresh_witnesses=opposite)
    (args.out/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('witnesses','fresh_witnesses')},indent=2))
    print('Strongest archive witness:',json.dumps(mixed[0] if mixed else None))


if __name__=='__main__':
    main()
