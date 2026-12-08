"""Check the preregistered operational.02 description; no harm/prevalence claim."""
import argparse,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
import torch
from experiments.pilot import har_utility as h
from experiments.verification.audit_digit_cases import read
parser=argparse.ArgumentParser();parser.add_argument('--out',type=Path,default=ROOT/'analysis/har_practical_utility_audit_v1');args=parser.parse_args();out=args.out;out.mkdir(exist_ok=False);torch.set_num_threads(4)
f=read(ROOT/'analysis/har_utility_external_v2/client_time_average.csv');source=ROOT/'experiments/results/har_utility_external_v1';m=json.loads((source/'manifest.json').read_text());cfg=m['config'];assert '.02' in cfg['practical_reference']
strong=f.U_brae>=.02;positive=f.T_brae>1e-12
cross=pd.crosstab(np.where(f.T_brae>1e-12,'positive',np.where(f.T_brae< -1e-12,'negative','zero')),np.where(f.U_brae>=.02,'at_least_plus_0_02',np.where(f.U_brae<=-.02,'at_most_minus_0_02','within_0_02')));cross.to_csv(out/'operational_cross.csv')
r=f[strong&~positive].sort_values(['seed','cohort','participant']).iloc[0];seed=int(r.seed);cohort=int(r.cohort);original=source/f'seed{seed}_cohort{cohort}';dest=out/'first_operational_counterexample_replay';h.run_case(cfg['common'],seed,cfg['cohorts'][cohort],dest)
for name in ['events.csv','outcomes.csv','client_summary.csv']:pd.testing.assert_frame_equal(read(original/name),read(dest/name),check_exact=True)
assert json.loads((original/'final_hashes.json').read_text())==json.loads((dest/'final_hashes.json').read_text())
p=read(ROOT/'analysis/har_utility_external_v2/participant_summary.csv');families=read(ROOT/'analysis/har_utility_external_v2/seed_families.csv');cost=families.full_accuracy_all-families.full_accuracy_brae
result=dict(status='pass',operational_reference=.02,reference_status='Fixed descriptive accuracy reference,not a validated harm/equivalence margin',client_seed_pairs=768,at_least_0_02_pairs=int(strong.sum()),at_least_0_02_without_positive_rejection=int((strong&~positive).sum()),at_least_0_02_with_positive_rejection=int((strong&positive).sum()),individual_mean_full_accuracy_brae_min=float(p.full_accuracy_brae.min()),individual_mean_full_accuracy_brae_max=float(p.full_accuracy_brae.max()),full_reference_mean_continuation_filter_accuracy_cost=float(cost.mean()),full_reference_seed_cost_positive=int((cost>1e-12).sum()),full_reference_seed_cost_zero=int((abs(cost)<=1e-12).sum()),full_reference_seed_cost_negative=int((cost<-1e-12).sum()),focal_subjects=p.loc[p.focal_cases>0,'participant'].astype(int).tolist(),witness=dict(seed=seed,cohort=cohort,participant=int(r.participant),T_brae=float(r.T_brae),U_brae=float(r.U_brae),G=float(r.G),full_replay_exact=True,selection='Smallest(seed,cohort,participant) with U>=.02,T<=0;post-analysis existence illustration,not another hypothesis test'),analysis_input_sha256=hashlib.sha256((ROOT/'analysis/har_utility_external_v2/client_time_average.csv').read_bytes()).hexdigest(),interpretation='Finite evaluated counterexamples to a rejection-sensitivity proxy; no universal minority-exclusion,demographic harm or prevalence claim')
(out/'summary.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
