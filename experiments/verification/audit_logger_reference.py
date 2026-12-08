"""Check current passive logger against the saved 20-round canonical trace."""
import argparse,json,hashlib,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
import pandas as pd
import torch
from experiments.pilot.instrumented import run_federated

p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);args=p.parse_args();args.out.mkdir(parents=True,exist_ok=False)
cfg=json.loads((ROOT/'experiments/configs/baseline_cpu.json').read_text());trace=[]
history,state=run_federated(**cfg,trace=trace,return_state=True)
history.to_csv(args.out/'round_history.csv',index=False);pd.DataFrame(trace).to_csv(args.out/'client_events.csv',index=False)
reference=torch.load(ROOT.parent/'research_docs/evidence/baseline/brae_seed42/global_params.pt',map_location='cpu',weights_only=True)
assert all(torch.equal(reference[k],state['global_params'][k]) for k in reference)
for name in ['round_history.csv','client_events.csv']:
 a=pd.read_csv(ROOT/'experiments/results/logged_reference'/name,float_precision='round_trip');b=pd.read_csv(args.out/name,float_precision='round_trip')
 if 'elapsed_sec' in a:a=a.drop(columns='elapsed_sec');b=b.drop(columns='elapsed_sec')
 pd.testing.assert_frame_equal(a,b,check_exact=True)
result=dict(status='pass',canonical_final_parameters_bitwise=True,all_200_client_rows_exact=True,all_20_history_rows_exact_excluding_timing=True,logger_sha256=hashlib.sha256((ROOT/'experiments/pilot/instrumented.py').read_bytes()).hexdigest())
(args.out/'summary.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
