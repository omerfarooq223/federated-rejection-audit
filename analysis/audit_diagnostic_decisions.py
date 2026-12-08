"""Recompute descriptive decision-impact counts from the checked RC5 array."""
import hashlib,json
from pathlib import Path
import numpy as np
import pandas as pd
p=Path('analysis/har_utility_external_v2/client_time_average.csv');out=Path('analysis/diagnostic_decisions_audit_v1');out.mkdir(exist_ok=False);f=pd.read_csv(p,float_precision='round_trip');assert len(f)==768
u=f.U_brae.to_numpy();v=f.U_all.to_numpy();g=u-v;t=f.T_brae.to_numpy();np.testing.assert_allclose(g,f.G,rtol=0,atol=2e-16);eps=1e-12
result=dict(status='pass',source_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),pairs=768,positive_U=int((u>eps).sum()),positive_U_G_nonpositive=int(((u>eps)&(g<=eps)).sum()),U_at_least_0_02=int((u>=.02).sum()),U_at_least_0_02_G_nonpositive=int(((u>=.02)&(g<=eps)).sum()),U_at_least_0_02_G_below_0_02=int(((u>=.02)&(g<.02)).sum()),T_positive_U_nonpositive=int(((t>eps)&(u<=eps)).sum()),U_positive_T_nonpositive=int(((u>eps)&(t<=eps)).sum()),U_at_least_0_02_T_nonpositive=int(((u>=.02)&(t<=eps)).sum()),status_of_analysis='Post-hoc descriptive interpretation; no published-study error/prevalence inference; no primary endpoint change')
assert [result[k] for k in ['positive_U','positive_U_G_nonpositive','U_at_least_0_02','U_at_least_0_02_G_nonpositive','U_at_least_0_02_G_below_0_02','T_positive_U_nonpositive','U_positive_T_nonpositive','U_at_least_0_02_T_nonpositive']]==[286,61,57,6,18,26,241,35]
review=json.loads(Path('analysis/diagnostic_attribution_review_v1/summary.json').read_text());result['earlier_review_record']=review
(out/'summary.json').write_text(json.dumps(result,indent=2));print(json.dumps({k:v for k,v in result.items() if k!='earlier_review_record'},indent=2))
