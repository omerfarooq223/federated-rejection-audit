"""Fixed clean-environment acceptance replay; no relaxed post-hoc tolerance."""
from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
import torch
from experiments.pilot.natural import FSDDSimulation
from experiments.pilot.sensitivity import run_case
out=ROOT.parent/'research_docs/evidence/clean_replay_v1/natural'
cfg=json.loads((ROOT/'experiments/configs/natural_fsdd_precision_v1.json').read_text());cfg['minority_label_fraction']=cfg['minority_label_fractions'][0]
old=ROOT/'experiments/results/natural_fsdd_precision_v1/seed1833088583_uniform_minround10'
sim=FSDDSimulation(cfg,1833088583,'uniform');new=run_case(sim,out,10)
assert new==json.loads((old/'summary.json').read_text())
for f in ['warmup_events.csv','branch_events.csv','outcomes.csv']:
    pd.testing.assert_frame_equal(pd.read_csv(old/f,float_precision='round_trip'),pd.read_csv(out/f,float_precision='round_trip'),check_exact=True)
for f in ['provenance.json','interventions.json','final_parameter_hashes.json']:assert json.loads((old/f).read_text())==json.loads((out/f).read_text())
a=torch.load(old/'fork_state.pt',weights_only=False);b=torch.load(out/'fork_state.pt',weights_only=False)
assert all(torch.equal(a['params'][k],b['params'][k]) for k in a['params']) and np.array_equal(a['staleness'],b['staleness'])
result=dict(status='pass',seed=1833088583,weight='uniform',all_event_outcome_rows_exact=True,fork_tensors_exact=True,final_hashes_exact=True,summary=new)
(out/'verification.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
