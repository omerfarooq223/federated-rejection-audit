"""Fixed exploratory architecture summaries; deliberately no inferential pass test."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
import pandas as pd

def main():
    p=argparse.ArgumentParser();p.add_argument('--batch',type=Path,required=True);p.add_argument('--out',type=Path,required=True);args=p.parse_args();args.out.mkdir(exist_ok=False)
    m=json.loads((args.batch/'manifest.json').read_text());assert m['status']=='complete';cfg=m['config'];f=pd.read_csv(args.batch/'summary.csv',float_precision='round_trip');assert len(f)==144
    rows=[];paired=[]
    for v in cfg['variants']:
        group=f[f.variant==v['name']].set_index('seed').loc[cfg['seeds']];ref=f[f.variant==v['dataset']+'_mlp96_n60'].set_index('seed').loc[cfg['seeds']]
        z=group.Z.to_numpy();delta=z-ref.Z.to_numpy();acc=[];omit_acc=[]
        for seed in cfg['seeds']:
            q=pd.read_csv(args.batch/f"{v['name']}_seed{seed}"/'outcomes.csv');q=q[(q.horizon==30)&(q.client_id==0)].set_index('arm')
            acc.append(float(q.client_accuracy.mean()));omit_acc.append(float(q.loc['omit0','client_accuracy']-q.loc[[f'omit{i}' for i in range(1,6)],'client_accuracy'].mean()))
        rows.append(dict(variant=v['name'],dataset=v['dataset'],n=len(z),mean_Z=float(z.mean()),positive=int((z>1e-12).sum()),zero=int((np.abs(z)<=1e-12).sum()),negative=int((z<-1e-12).sum()),min_Z=float(z.min()),max_Z=float(z.max()),mean_paired_delta_Z=float(delta.mean()),delta_positive=int((delta>1e-12).sum()),delta_zero=int((np.abs(delta)<=1e-12).sum()),delta_negative=int((delta<-1e-12).sum()),min_delta=float(delta.min()),max_delta=float(delta.max()),mean_focal_test_accuracy=float(np.mean(acc)),posthoc_focal_own_omission_accuracy_contrast=float(np.mean(omit_acc))))
        paired.extend(dict(variant=v['name'],seed=seed,Z=float(z[j]),reference_Z=float(ref.Z.iloc[j]),delta=float(delta[j])) for j,seed in enumerate(cfg['seeds']))
    table=pd.DataFrame(rows);table.to_csv(args.out/'variants.csv',index=False);pd.DataFrame(paired).to_csv(args.out/'paired_seed_differences.csv',index=False)
    result=dict(status='complete',cases=144,seed_families=16,scope='Exploratory conditional architecture/local-budget sensitivity on existing fixed people; no new confirmation; no population confidence claim',config_sha256=m['config_sha256'],variants=rows,utility_status='Post-hoc descriptive own-omission accuracy contrasts; not a registered endpoint and not used for a pass claim',summary_source_sha256=hashlib.sha256((args.batch/'summary.csv').read_bytes()).hexdigest())
    (args.out/'summary.json').write_text(json.dumps(result,indent=2));print(table.to_string(index=False))
if __name__=='__main__':main()
