"""Frozen prospective event endpoint, all cases and dependence-aware inference."""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
import pandas as pd
from scipy.stats import beta
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(exist_ok=False);cfg=json.loads((ROOT/'experiments/configs/proxy_confirmation_v1.json').read_text());clientrows=[];familyrows=[];casehashes={};results={}
 for rule in ['brae','fltrust']:
  root=ROOT/f'experiments/results/proxy_confirmation_{rule}_v1';manifest=json.loads((root/'manifest.json').read_text());assert manifest['status']=='complete' and manifest['cases']==64
  for row in cfg['queries'][rule]:
   path=root/row['trial_id'];f=pd.read_csv(path/'outcomes.csv.gz',float_precision='round_trip');e=pd.read_csv(path/'events.csv.gz',float_precision='round_trip');assert len(f)==720 and len(e)==792
   casehashes[str(path.relative_to(ROOT))]={n:hashlib.sha256((path/n).read_bytes()).hexdigest() for n in ['outcomes.csv.gz','events.csv.gz','result.json']}
   # Accuracy is after aggregation; filtering event is before that aggregation.
   rejection=e[(e.policy==rule)&(e.horizon>0)].copy();rejection['rejected']=rejection.actual_rejected if rule=='brae' else rejection.score.eq(0)
   for cid in range(6):
    bypolicy={}
    for policy in [rule,'all']:
     values=f[(f.policy==policy)&(f.client_id==cid)].groupby('omitted').accuracy.mean().reindex(range(6));bypolicy[policy]=float(values.drop(cid).mean()-values.loc[cid])
    decisions=rejection[rejection.client_id==cid].groupby('omitted').rejected.mean().reindex(range(6));T=float(decisions.loc[cid]-decisions.drop(cid).mean());U=bypolicy[rule]
    clientrows.append(dict(rule=rule,**{k:row[k] for k in ['family_index','seed','cohort','trial_id']},client_id=cid,participant=int(f[f.client_id==cid].participant.iloc[0]),U=U,T=T,G=U-bypolicy['all'],counterexample=bool(U>=cfg['primary_margin']+cfg['strict_padding'] and T<=cfg['strict_padding'])))
  frame=pd.DataFrame(clientrows);g=frame[frame.rule==rule]
  for family,seed in enumerate(cfg['seeds'][rule]):
   h=g[g.family_index==family];assert len(h)==24
   familyrows.append(dict(rule=rule,family_index=family,seed=seed,counterexamples=int(h.counterexample.sum()),event=bool(h.counterexample.any()),max_cost_without_positive_rejection=float(h.loc[h['T']<=cfg['strict_padding'],'U'].max()) if (h['T']<=cfg['strict_padding']).any() else None))
  family=pd.DataFrame(familyrows);x=int(family[family.rule==rule].event.sum());n=16;lower=float(beta.ppf(.025,x,n-x+1)) if x else 0.
  results[rule]=dict(families=n,cases=len(cfg['queries'][rule]),event_families=x,proportion=x/n,one_sided_97_5_lower=lower,recurrence_target=.1,criterion_pass=lower>.1,counterexample_pairs=int(g.counterexample.sum()),client_seed_pairs=len(g),distinct_people_with_counterexample=int(g.loc[g.counterexample,'participant'].nunique()),mean_U=float(g.U.mean()),mean_G=float(g.G.mean()),scope='Seed-family event conditional on known24people, fixed four cohorts and protocol; not population harm or unseen-person validation')
 pd.DataFrame(clientrows).to_csv(a.out/'client_time_average.csv',index=False);pd.DataFrame(familyrows).to_csv(a.out/'seed_family_events.csv',index=False)
 result=dict(status='complete',results=results,both_frozen_recurrence_criteria_pass=all(r['criterion_pass'] for r in results.values()),joint_lower_bound_coverage=.95,case_input_hashes=casehashes,config_sha256=hashlib.sha256((ROOT/'experiments/configs/proxy_confirmation_v1.json').read_bytes()).hexdigest(),no_pooling_with_old_data=True,no_new_people=True)
 (a.out/'summary.json').write_text(json.dumps(result,indent=2));print(json.dumps({k:v for k,v in result.items() if k!='case_input_hashes'},indent=2))
if __name__=='__main__':main()
