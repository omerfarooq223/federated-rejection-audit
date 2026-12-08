"""Exploratory paired controls; not a replacement primary endpoint."""
import json
from pathlib import Path
import pandas as pd
from analysis.confirmation_stats import contrast_interval
f=pd.read_csv('analysis/fsdd_availability_confirmation_v1/endpoint_pairs.csv').pivot(index='seed',columns='arm',values='delta')
x=contrast_interval(f.swap_random-f.random_exclude);y=contrast_interval(f.include-f.random_exclude)
r=dict(status='Exploratory paired policy comparisons; not primary criterion or evidence of subgroup specificity',swap_random_minus_random_omission=x,inclusion_minus_random_omission=y)
p=Path('analysis/fsdd_availability_confirmation_v1/exploratory_policy_contrasts.json')
if p.exists():assert json.loads(p.read_text())==r
else:p.write_text(json.dumps(r,indent=2))
print(json.dumps(r,indent=2))
