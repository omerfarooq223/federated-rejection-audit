"""Direct raw-decision audit: unchanged later membership versus measured cost."""
from pathlib import Path
import argparse,json,hashlib
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(exist_ok=False);rows=[];hashes={};summary={};rawcount=0
 for rule,folder,analysis in [('brae','har_utility_external_v1','har_utility_external_v2'),('fltrust','fltrust_transfer_external_v1','fltrust_transfer_v1')]:
  canonical=pd.read_csv(ROOT/f'analysis/{analysis}/client_time_average.csv',float_precision='round_trip');cohorts=[]
  for (seed,cohort),group in canonical.groupby(['seed','cohort']):
   path=ROOT/f'experiments/results/{folder}/seed{seed}_cohort{cohort}/outcomes.csv';f=pd.read_csv(path,float_precision='round_trip');hashes[str(path.relative_to(ROOT))]=hashlib.sha256(path.read_bytes()).hexdigest();rawcount+=len(f)
   q=f[(f.policy==rule)&(f.omitted>=0)];assert len(q)==360
   flags={int(cid):bool(x.groupby('horizon').rejected.nunique().eq(1).all()) for cid,x in q.groupby('client_id')};stable=all(flags.values());cohorts.append(stable)
   for r in group.to_dict('records'):
    part=q[q.participant==r['participant']];cid=int(part.client_id.iloc[0]);U=float(r['U_'+rule]);T=float(r['T_'+rule]);strict=U>=.02+1e-12
    if flags[cid]:assert abs(T)<1e-12
    rows.append(dict(rule=rule,seed=int(seed),cohort=int(cohort),participant=int(r['participant']),U=U,T=T,strict_cost=strict,focal_membership_identical=flags[cid],all_clients_membership_identical=stable))
  frame=pd.DataFrame(rows);g=frame[frame.rule==rule];summary[rule]=dict(cases=len(cohorts),cases_all_later_membership_identical=sum(cohorts),strict_cost_with_focal_membership_identical=int((g.strict_cost&g.focal_membership_identical).sum()),strict_cost_with_all_membership_identical=int((g.strict_cost&g.all_clients_membership_identical).sum()))
 pd.DataFrame(rows).to_csv(a.out/'all_client_cases.csv',index=False);result=dict(status='pass',raw_outcome_rows_checked=rawcount,results=summary,input_hashes=hashes,scope='Post-hoc direct native binary-decision audit; comparisons concern horizons1–10 across six single-omission arms. Fork membership intentionally differs. Identical later membership does not mean identical uploaded parameters, gradients or FLTrust soft weights. No natural mediation or new population claim.')
 (a.out/'summary.json').write_text(json.dumps(result,indent=2));print(json.dumps({k:v for k,v in result.items() if k!='input_hashes'},indent=2))
if __name__=='__main__':main()
