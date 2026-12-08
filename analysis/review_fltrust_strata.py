"""Post-hoc descriptive check: counterexamples and realized zero-support cases.

Stratification is outcome-dependent and cannot identify a causal group effect.
No primary sample or interval is changed.
"""
import hashlib,json
from pathlib import Path
import pandas as pd
p=Path('analysis/fltrust_transfer_v1/client_time_average.csv');a=pd.read_csv(p,float_precision='round_trip');q=Path('analysis/fltrust_zero_support_v1/cases.csv');z=pd.read_csv(q);z['native_zero_support']=(z.warmup_native_round_records+z.continuation_native_round_records)>0;f=a.merge(z[['seed','cohort','native_zero_support']],on=['seed','cohort'],validate='many_to_one');rows=[]
for flag,g in f.groupby('native_zero_support'):
 eps=1e-12;rows.append(dict(any_native_zero_support=bool(flag),cases=len(g)//6,pairs=len(g),T_positive_U_nonpositive=int(((g.T_fltrust>eps)&(g.U_fltrust<=eps)).sum()),U_at_least_0_02_T_nonpositive=int(((g.U_fltrust>=.02)&(g.T_fltrust<=eps)).sum()),U_positive_G_nonpositive=int(((g.U_fltrust>eps)&(g.G<=eps)).sum())))
out=Path('analysis/fltrust_zero_support_v1/stratified_review.json');assert not out.exists();result=dict(status='complete',scope='Post-hoc descriptive strata on realized zero support, not causal groups or a new exclusion/primary analysis',source_hashes={str(x):hashlib.sha256(x.read_bytes()).hexdigest() for x in [p,q]},strata=rows);out.write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
