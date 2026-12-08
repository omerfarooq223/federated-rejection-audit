"""Run full registered-study audits after both fixed batches finish."""
import json,subprocess,sys
from pathlib import Path
for d in ['fsdd','wisdm']:
    root=Path(f'experiments/results/{d}_balanced_confirmation_v1');m=json.loads((root/'manifest.json').read_text());assert m['status']=='complete' and m['cases']==512
    audit=Path(f'analysis/{d}_balanced_confirmation_audit_v1/summary.json')
    if audit.exists():
        checked=json.loads(audit.read_text());assert checked['status']=='pass' and checked['cases']==512 and checked['config_sha256']==m['config_sha256'];continue
    subprocess.run([sys.executable,'experiments/verification/audit_omission.py','--batch',str(root),'--out',f'analysis/{d}_balanced_confirmation_audit_v1'],check=True)
