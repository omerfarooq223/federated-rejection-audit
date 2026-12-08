"""Partial pooling of historical residual scales; no fresh outcomes in numeric fit."""
import hashlib,json
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[1];out=R/'analysis/pooled_predictive_profile_v2';out.mkdir(exist_ok=False);(out/'source.py').write_text(Path(__file__).read_text());source=R/'analysis/predictive_audit_development_v1/models.json';models=json.loads(source.read_text())
for domain,profile in models.items():
    local=dict(profile['scales']);pool={str(k):float(np.sqrt(np.mean([local[f'{c}:{k}']**2 for c in range(4)]))) for k in [2,3,4,5]};profile['unpooled_scales']=local;profile['pooled_RMS']=pool;profile['scales']={f'{c}:{k}':max(local[f'{c}:{k}'],pool[str(k)]) for c in range(4) for k in [2,3,4,5]};profile['scope']='Numerically fitted only from the historical128/64 cases; RMS pooling motivated by prototype calibration failure. Fresh v2 calibration/evaluation required; no v1 sample reuse.'
(out/'models.json').write_text(json.dumps(models,indent=2));(out/'provenance.json').write_text(json.dumps(dict(source_profile=str(source.relative_to(R)),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),formula='scale_c,k=max(local_RMS_c,k,sqrt(mean_c local_RMS_c,k^2))',point_predictor_unchanged=True,no_fresh_outcome_in_numeric_profile=True),indent=2));print({d:m['pooled_RMS'] for d,m in models.items()})
