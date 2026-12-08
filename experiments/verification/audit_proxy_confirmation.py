"""Independent whole-case provenance/event reconstruction and fixed exact replays."""
import argparse,csv,gzip,hashlib,json,sys,math
from collections import defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
import numpy as np
import torch
from scipy.stats import binom
from experiments.pilot import causal
from experiments.pilot.architecture_sensitivity import index_plan
from experiments.pilot.triage_audit import run_trial

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def jr(p):return json.loads(p.read_text())
def gz(p):
 with gzip.open(p,'rt') as f:return json.load(f)
def csvgz(p):
 with gzip.open(p,'rt') as f:return list(csv.DictReader(f))
def boolean(s):return str(s).lower()=='true'
def main():
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(exist_ok=False);torch.set_num_threads(2);cfg=jr(ROOT/'experiments/configs/proxy_confirmation_v1.json');analysis=jr(ROOT/'analysis/proxy_confirmation_v1/summary.json');sample=defaultdict(list);records=0;eventschecked=0;planschecked=0;replays=[];familyevents={}
 for rule in ['brae','fltrust']:
  rng=np.random.default_rng(cfg['generator_seeds'][rule]);seeds=[]
  while len(seeds)<16:
   seed=int(rng.integers(1,2**31))
   if seed not in set(cfg['excluded_seeds']):seeds.append(seed)
  assert seeds==cfg['seeds'][rule]
  root=ROOT/f'experiments/results/proxy_confirmation_{rule}_v1';m=jr(root/'manifest.json');assert m['status']=='complete' and m['cases']==64
  assert sha(root/'config.json')==m['config_sha256']==analysis['config_sha256']
  for name,digest in m['source_hashes'].items():assert sha(ROOT/name)==sha(root/'source_snapshot'/name)==digest
  familyevents[rule]=[False]*16
  for row in cfg['queries'][rule]:
   path=root/row['trial_id'];result=jr(path/'result.json');assert result['status']=='complete' and result['operational_branches']==12 and result['oracle_branches']==0
   outcomes=csvgz(path/'outcomes.csv.gz');events=csvgz(path/'events.csv.gz');assert len(outcomes)==720 and len(events)==792;records+=len(outcomes);eventschecked+=len(events)
   assert len({(r['policy'],r['omitted'],r['horizon'],r['client_id']) for r in outcomes})==720
   vals=defaultdict(list);rej=defaultdict(list)
   for r in outcomes:
    value=float(r['accuracy']);assert 0<=value<=1
    vals[(r['policy'],int(r['omitted']),int(r['client_id']))].append(value)
   for policy in [rule,'all']:
    for omit in range(6):
     fork=[r for r in events if r['policy']==policy and int(r['omitted'])==omit and int(r['horizon'])==0]
     assert [int(r['client_id']) for r in fork if boolean(r['retained'])]==[i for i in range(6) if i!=omit]
     assert all(abs(float(r['aggregation_weight'])-(0. if int(r['client_id'])==omit else .2))<1e-15 for r in fork)
   for r in events:
    if r['policy']==rule and int(r['horizon'])>0:
     decision=boolean(r['actual_rejected']) if rule=='brae' else float(r['score'])==0
     rej[(int(r['omitted']),int(r['client_id']))].append(float(decision))
   for cid in range(6):
    u={p:math.fsum(math.fsum(vals[(p,j,cid)])/10 for j in range(6) if j!=cid)/5-math.fsum(vals[(p,cid,cid)])/10 for p in [rule,'all']}
    t=math.fsum(rej[(cid,cid)])/10-math.fsum(math.fsum(rej[(j,cid)])/10 for j in range(6) if j!=cid)/5
    event=u[rule]>=.02+1e-12 and t<=1e-12;familyevents[rule][row['family_index']] |= event
    sample[(rule,row['family_index'],row['cohort'],cid)]=[u[rule],t,u[rule]-u['all'],event]
   prov=gz(path/'provenance.json.gz');assert prov['byzantine_ids']==[] and sorted(prov['client_subjects'])==sorted(cfg['rules'][rule]['cohorts'][row['cohort']]);assert not set(prov['train_indices'])&set(prov['test_indices'])
   warm=gz(path/'warmup.json.gz');assert len(warm)==cfg['rules'][rule]['common']['fork_round']-1 and warm[-1]['parameters']==result['fork_hash']
   saved=torch.load(path/'fork_state.pt',map_location='cpu',weights_only=False);assert causal.parameter_digest(saved['params'])==result['fork_hash']
   ledger=jr(path/'ledger.json');assert len(ledger)==6 and sum(x['branches'] for x in ledger)==12 and [x['omitted'] for x in ledger]==list(range(6))
   plans=jr(path/'minibatch_plan_hashes.json');assert len(plans)==(cfg['rules'][rule]['common']['fork_round']+10)*6
   for key,digest in plans.items():
    rr,cid=map(int,key.split(':'));arrays=index_plan(row['seed'],rr,cid,60,2) if rule=='brae' else [np.random.default_rng(np.random.SeedSequence([row['seed'],rr,cid,26591])).choice(60,32,replace=False)]
    assert causal.digest_arrays(*arrays)==digest;planschecked+=1
  x=sum(familyevents[rule]);r=analysis['results'][rule];assert x==r['event_families'] and r['criterion_pass']==(r['one_sided_97_5_lower']>.1)
  if x:assert abs(binom.sf(x-1,16,r['one_sided_97_5_lower'])-.025)<1e-12
  row=cfg['queries'][rule][0];original=root/row['trial_id'];target=a.out/('replay_'+rule);dummy={'cohorts':{str(i):dict(mu=0.,scale=1.,eligible=False) for i in range(4)}};run_trial(cfg,rule,'calibration',row,dummy,None,target)
  for name in ['outcomes.csv.gz','events.csv.gz','paired_accuracy_difference.npy','final_hashes.json','minibatch_plan_hashes.json']:assert sha(original/name)==sha(target/name)
  assert gz(original/'provenance.json.gz')==gz(target/'provenance.json.gz') and gz(original/'warmup.json.gz')==gz(target/'warmup.json.gz');replays.append({'rule':rule,'trial':row['trial_id'],'exact':True})
 with (ROOT/'analysis/proxy_confirmation_v1/client_time_average.csv').open() as f:
  measured=list(csv.DictReader(f))
 assert len(measured)==768
 for r in measured:
  expected=sample[(r['rule'],int(r['family_index']),int(r['cohort']),int(r['client_id']))]
  for i,k in enumerate(['U','T','G']):assert abs(float(r[k])-expected[i])<1e-12
  assert boolean(r['counterexample'])==expected[3]
 result=dict(status='pass',cases=128,horizon_rows=records,event_rows=eventschecked,rng_plans=planschecked,client_seed_pairs=len(measured),exact_preselected_replays=replays,seed_generator_and_all_frozen_sources_verified=True,all_primary_events_independently_reconstructed=True,scope='Known-data seed-family recurrence only; not new-person or external independent scientific replication')
 (a.out/'summary.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
