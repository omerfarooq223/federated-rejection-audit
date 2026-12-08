import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
import pandas as pd
import torch
from experiments.pilot.instrumented import run_federated
kwargs=json.loads((ROOT/'experiments/configs/baseline_cpu.json').read_text());trace=[]
history,state=run_federated(**kwargs,trace=trace,return_state=True)
out=ROOT/'experiments/results/logged_reference';out.mkdir(exist_ok=False)
pd.DataFrame(trace).to_csv(out/'client_events.csv',index=False);history.to_csv(out/'round_history.csv',index=False)
reference=torch.load(ROOT.parent/'research_docs/evidence/baseline/brae_seed42/global_params.pt',weights_only=True,map_location='cpu')
equal=all(torch.equal(reference[k],state['global_params'][k]) for k in reference)
(out/'invariance.json').write_text(json.dumps({'baseline_sha':'98a86d7a392b0fe6a68f9818c2ae0a37c4a3b563','bitwise_equal_to_wp0':equal,'event_rows':len(trace),'configuration':kwargs},indent=2))
print('Final tensors bitwise equal to preserved WP0:',equal,'; events:',len(trace))
assert equal
