"""Cost distributions and matched audit-prioritization decisions from fixed panels."""
from pathlib import Path
import argparse,json,hashlib
import numpy as np
import pandas as pd
from scipy.stats import beta
ROOT=Path(__file__).resolve().parents[1]

def describe(frame, name):
    rows=[]
    for margin in [.005,.01,.02,.05]:
        for tolerance in [0.,.005,.01]:
            cost=frame.U.ge(margin+1e-12)
            flagged=frame['T'].gt(tolerance+1e-12)
            missed=cost & ~flagged
            values=frame.loc[missed,'U']
            rows.append(dict(panel=name,margin=margin,rejection_tolerance=tolerance,observations=len(frame),costs=int(cost.sum()),flagged=int(flagged.sum()),captured_costs=int((cost & flagged).sum()),missed_costs=int(missed.sum()),miss_fraction=float(missed.sum()/cost.sum()) if cost.any() else None,missed_median=float(values.median()) if len(values) else None,missed_min=float(values.min()) if len(values) else None,missed_max=float(values.max()) if len(values) else None,matched_random_expected_captured=float(flagged.sum()*cost.sum()/len(frame))))
    return rows

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);args=p.parse_args();args.out.mkdir(exist_ok=False)
    original=pd.read_csv(ROOT/'analysis/proxy_confirmation_v1/client_time_average.csv',float_precision='round_trip')
    allrows=[];records=[];summary={};inputs={}
    for rule,frame in original.groupby('rule'):
        allrows.extend(describe(frame,'har_'+rule))
    for domain in ['fsdd','wisdm']:
        root=ROOT/f'experiments/results/proxy_external_{domain}_v1';manifest=json.loads((root/'manifest.json').read_text());assert manifest['status']=='complete' and manifest['cases']==16;cfg=manifest['config']
        observations=[];families=[]
        for family_index,seed in enumerate(cfg['seeds']):
            path=root/f'seed{seed}';f=pd.read_csv(path/'outcomes.csv',float_precision='round_trip');assert len(f)==360
            inputs[str((path/'outcomes.csv').relative_to(ROOT))]=hashlib.sha256((path/'outcomes.csv').read_bytes()).hexdigest()
            family_event=False;prov=json.loads((path/'provenance.json').read_text())
            identities=prov['client_speakers'] if domain=='fsdd' else prov['client_subjects']
            for cid in range(6):
                means=f[f.client_id==cid].groupby('arm')[['client_accuracy','rejected']].mean().reindex([f'omit{i}' for i in range(6)])
                U=float(means.client_accuracy.drop(f'omit{cid}').mean()-means.loc[f'omit{cid}','client_accuracy'])
                T=float(means.loc[f'omit{cid}','rejected']-means.rejected.drop(f'omit{cid}').mean())
                event=U>=.02+1e-12 and T<=1e-12;family_event|=event
                observations.append(dict(panel=domain,seed=seed,family_index=family_index,client_id=cid,participant=identities[cid],U=U,T=T,own_omission_accuracy=float(means.loc[f'omit{cid}','client_accuracy']),event=event))
            families.append(dict(panel=domain,seed=seed,family_index=family_index,event=family_event))
        frame=pd.DataFrame(observations);allrows.extend(describe(frame,domain));records.extend(observations)
        x=sum(v['event'] for v in families);lower=float(beta.ppf(.025,x,17-x)) if x else 0.
        summary[domain]=dict(cases=16,participants=int(frame.participant.nunique()),family_events=x,family_lower_97_5=lower,mean_own_omission_accuracy=float(frame.own_omission_accuracy.mean()),scope='Fresh external protocol replication, one6-client cohort/seed, conditional known data; no added pass criterion')
        pd.DataFrame(families).to_csv(args.out/(domain+'_family_events.csv'),index=False)
    table=pd.DataFrame(allrows);table.to_csv(args.out/'cost_sensitivity.csv',index=False);pd.DataFrame(records).to_csv(args.out/'external_client_contrasts.csv',index=False)
    primary=table[(table.margin==.02)&(table.rejection_tolerance==0)].to_dict('records')
    result=dict(status='complete',primary=primary,external=summary,input_sha256=inputs,interpretation='Finite-panel descriptive sensitivity. Audit-prioritization rule flags T>tolerance, expected random capture uses the same number of flags without outcomes. No new deployable defense or population misclassification rate. Historical fresh recurrence remains separate.')
    (args.out/'summary.json').write_text(json.dumps(result,indent=2));print(json.dumps({k:v for k,v in result.items() if k!='input_sha256'},indent=2))
if __name__=='__main__':main()
