"""Complete the registered fixed study, then analyze and audit; never extend it."""
import json,subprocess,sys,time
from pathlib import Path
roots=[Path(f'experiments/results/{d}_balanced_confirmation_v1') for d in ['fsdd','wisdm']]
while True:
    states=[json.loads((r/'manifest.json').read_text())['status'] for r in roots]
    if 'failed' in states:raise RuntimeError('A registered run failed; retained outputs require inspection')
    if all(s=='complete' for s in states):break
    time.sleep(15)
subprocess.run([sys.executable,'-m','analysis.bernstein_confirmation','--out','analysis/balanced_confirmation_v1'],check=True)
subprocess.run([sys.executable,'experiments/verification/audit_confirmation_pair.py'],check=True)
print('Registered confirmation and complete artifact audits finished.',flush=True)
