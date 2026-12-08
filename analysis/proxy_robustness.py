"""Exploratory robustness of rejection as a proxy, on existing fixed panels."""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
INPUTS={'brae':'analysis/har_utility_external_v2/client_time_average.csv','fltrust':'analysis/fltrust_transfer_v1/client_time_average.csv'}
def main():
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(exist_ok=False);records=[];details=[];summaries={}
 for rule,name in INPUTS.items():
  mean=pd.read_csv(ROOT/name,float_precision='round_trip');t='T_'+rule;u='U_'+rule;acc='full_accuracy_'+rule
  assert len(mean)==(768 if rule=='brae' else 384)
  for margin in [.005,.01,.02,.05]:
   for epsilon in [0.,.005,.01]:
    for quality in [None,.6,.8]:
     sub=mean if quality is None else mean[mean[acc]>=quality]
     cost=sub[u]>=margin;miss=cost & (sub[t]<=epsilon+1e-12)
     strict_cost=sub[u]>=margin+1e-12;strict_miss=strict_cost & (sub[t]<=epsilon+1e-12)
     # No inference across dependent people/rounds. Seed summaries explicitly retain all families.
     allseeds=mean.seed.unique();family=sub.assign(miss=miss).groupby('seed')['miss'].agg(['sum','size']).reindex(allseeds,fill_value=0)
     row=dict(rule=rule,accuracy_margin=margin,rejection_tolerance=epsilon,quality_reference='all' if quality is None else quality,pairs=len(sub),cost_pairs=int(cost.sum()),proxy_misses=int(miss.sum()),margin_boundary_pairs=int((abs(sub[u]-margin)<=1e-12).sum()),strict_margin_proxy_misses=int(strict_miss.sum()),distinct_people_with_miss=int(sub.loc[miss,'participant'].nunique()),seed_families_with_miss=int((family['sum']>0).sum()),total_seed_families=len(allseeds),seed_mean_miss_fraction=float((family['sum']/family['size'].replace(0,np.nan)).mean()),scope='Post-hoc strata/sensitivity on fixed panel; no population CI or selected hypothesis test')
     records.append(row)
     if margin==.02 and epsilon==0 and quality is None:
      summaries[rule]=row
      details.extend(sub.loc[miss].assign(rule=rule).rename(columns={t:'T',u:'U',acc:'reference_accuracy'}).to_dict('records'))
  mean.to_csv(a.out/(rule+'_time_means.csv'),index=False)
 pd.DataFrame(records).to_csv(a.out/'margin_sensitivity.csv',index=False);pd.DataFrame(details).to_csv(a.out/'all_primary_counterexamples.csv',index=False)
 result=dict(status='complete',primary_description=summaries,input_sha256={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in INPUTS.values()},interpretation='Canonical archived means read with round-trip float parsing; threshold boundary counts separately retained. Retrospective robustness analysis, not fresh confirmation; changing epsilon is an analysis tolerance, never a BRAE/FLTrust threshold change. Quality strata do not exclude cases from main analysis. Positive U has no validated application-harm meaning.')
 (a.out/'summary.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
